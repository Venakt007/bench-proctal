from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import os
import json
from datetime import datetime
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
from werkzeug.utils import secure_filename
import uuid
from dotenv import load_dotenv
from functools import lru_cache
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import shutil
import time

# Load environment variables
load_dotenv()

app = Flask(__name__)
CORS(app)

# Configuration from environment variables
DATA_FILE = os.getenv('DATA_FILE_PATH', 'D:\\bench-portal-data\\candidates.json')
UPLOAD_FOLDER = os.getenv('UPLOAD_FOLDER_PATH', 'D:\\bench-portal-data\\uploads')
ALLOWED_EXTENSIONS = {'pdf', 'doc', 'docx', 'txt'}
DEFAULT_PAGE_SIZE = int(os.getenv('DEFAULT_PAGE_SIZE', 20))
MAX_PAGE_SIZE = int(os.getenv('MAX_PAGE_SIZE', 100))
BATCH_UPLOAD_MAX_FILES = int(os.getenv('BATCH_UPLOAD_MAX_FILES', 100))
BATCH_PROCESSING_CHUNK_SIZE = int(os.getenv('BATCH_PROCESSING_CHUNK_SIZE', 50))
TOP_MATCHES_LIMIT = int(os.getenv('TOP_MATCHES_LIMIT', 50))
MATCH_SCORE_THRESHOLD = float(os.getenv('MATCH_SCORE_THRESHOLD', 0.0))

# OneDrive Watch Configuration
ONEDRIVE_WATCH_ENABLED = os.getenv('ONEDRIVE_WATCH_ENABLED', 'False').lower() == 'true'
ONEDRIVE_WATCH_FOLDER = os.getenv('ONEDRIVE_WATCH_FOLDER', '')
ONEDRIVE_PROCESSED_FOLDER = os.getenv('ONEDRIVE_PROCESSED_FOLDER', '')

# Create data directory and upload folder if they don't exist
data_dir = os.path.dirname(DATA_FILE)
if data_dir and not os.path.exists(data_dir):
    os.makedirs(data_dir, exist_ok=True)
    print(f"Created data directory: {data_dir}")

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    print(f"Created upload folder: {UPLOAD_FOLDER}")

# Initialize data store
if not os.path.exists(DATA_FILE):
    with open(DATA_FILE, 'w') as f:
        json.dump([], f)
    print(f"Initialized database at: {DATA_FILE}")

# Thread lock for file operations
file_lock = threading.Lock()

# Create OneDrive folders if enabled
if ONEDRIVE_WATCH_ENABLED:
    if ONEDRIVE_WATCH_FOLDER and not os.path.exists(ONEDRIVE_WATCH_FOLDER):
        os.makedirs(ONEDRIVE_WATCH_FOLDER, exist_ok=True)
        print(f"Created OneDrive watch folder: {ONEDRIVE_WATCH_FOLDER}")
    if ONEDRIVE_PROCESSED_FOLDER and not os.path.exists(ONEDRIVE_PROCESSED_FOLDER):
        os.makedirs(ONEDRIVE_PROCESSED_FOLDER, exist_ok=True)
        print(f"Created OneDrive processed folder: {ONEDRIVE_PROCESSED_FOLDER}")


def load_candidates():
    """Load candidates from JSON file with thread safety"""
    try:
        with file_lock:
            with open(DATA_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
    except Exception as e:
        print(f"Error loading candidates: {e}")
        return []


def save_candidates(candidates):
    """Save candidates to JSON file with thread safety"""
    try:
        with file_lock:
            with open(DATA_FILE, 'w', encoding='utf-8') as f:
                json.dump(candidates, f, indent=2)
    except Exception as e:
        print(f"Error saving candidates: {e}")
        raise


def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def clean_text(text):
    """Clean and normalize extracted text"""
    # Remove extra whitespace
    text = ' '.join(text.split())
    # Remove special characters but keep important ones
    text = re.sub(r'[^a-zA-Z0-9\s\.,;:\-\+\#\/\(\)@]', ' ', text)
    return text


def extract_text_from_file(filepath):
    """Extract text from uploaded file with improved cleaning"""
    filename = filepath.lower()
    text = ''
    
    if filename.endswith('.txt'):
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            text = f.read()
    
    elif filename.endswith('.pdf'):
        try:
            import PyPDF2
            with open(filepath, 'rb') as f:
                pdf_reader = PyPDF2.PdfReader(f)
                for page in pdf_reader.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + '\n'
        except ImportError:
            return "PDF parsing not available. Install PyPDF2."
        except Exception as e:
            return f"Error reading PDF: {str(e)}"
    
    elif filename.endswith('.docx'):
        try:
            import docx
            doc = docx.Document(filepath)
            # Extract from paragraphs
            text = '\n'.join([paragraph.text for paragraph in doc.paragraphs])
            # Also extract from tables
            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        text += ' ' + cell.text
        except ImportError:
            return "DOCX parsing not available. Install python-docx."
        except Exception as e:
            return f"Error reading DOCX: {str(e)}"
    else:
        return "Unsupported file format"
    
    # Clean the extracted text
    return clean_text(text) if text else "No text extracted"


def get_comprehensive_skills_list():
    """Comprehensive list of technical skills with variations"""
    return [
        # Programming Languages
        'Python', 'Java', 'JavaScript', 'TypeScript', 'C++', 'C#', 'C', 'PHP', 'Ruby', 'Go', 'Golang',
        'Rust', 'Kotlin', 'Swift', 'Scala', 'R', 'Perl', 'Dart', 'Objective-C', 'Shell', 'Bash',
        'PowerShell', 'VBA', 'MATLAB', 'Groovy', 'Elixir', 'Haskell', 'Lua', 'Assembly',
        
        # Web Frontend
        'React', 'ReactJS', 'React.js', 'Angular', 'AngularJS', 'Vue', 'Vue.js', 'VueJS',
        'Next.js', 'NextJS', 'Nuxt.js', 'Svelte', 'Ember', 'Backbone', 'jQuery', 'Bootstrap',
        'Tailwind', 'TailwindCSS', 'Material-UI', 'MUI', 'Ant Design', 'Chakra UI',
        'HTML', 'HTML5', 'CSS', 'CSS3', 'SASS', 'SCSS', 'LESS', 'Webpack', 'Vite', 'Parcel',
        'Redux', 'MobX', 'Zustand', 'Recoil', 'Context API',
        
        # Backend
        'Node.js', 'NodeJS', 'Express', 'Express.js', 'NestJS', 'Nest.js', 'Fastify',
        'Django', 'Flask', 'FastAPI', 'Spring', 'Spring Boot', 'Hibernate', 'JPA',
        'Laravel', 'Symfony', 'CodeIgniter', 'Rails', 'Ruby on Rails', 'Sinatra',
        'ASP.NET', '.NET', '.NET Core', 'Entity Framework', 'Gin', 'Echo', 'Fiber',
        
        # Databases
        'SQL', 'MySQL', 'PostgreSQL', 'Oracle', 'SQL Server', 'SQLite', 'MariaDB',
        'MongoDB', 'Cassandra', 'Redis', 'Elasticsearch', 'DynamoDB', 'CouchDB',
        'Neo4j', 'Firebase', 'Firestore', 'Supabase', 'PlanetScale',
        
        # Cloud & DevOps
        'AWS', 'Amazon Web Services', 'EC2', 'S3', 'Lambda', 'RDS', 'CloudFront', 'ECS', 'EKS',
        'Azure', 'Microsoft Azure', 'GCP', 'Google Cloud', 'Heroku', 'DigitalOcean', 'Linode',
        'Docker', 'Kubernetes', 'K8s', 'Jenkins', 'GitLab CI', 'GitHub Actions', 'CircleCI',
        'Travis CI', 'Terraform', 'Ansible', 'Chef', 'Puppet', 'CloudFormation',
        'CI/CD', 'DevOps', 'Nginx', 'Apache', 'Linux', 'Ubuntu', 'CentOS', 'Debian',
        
        # Mobile
        'React Native', 'Flutter', 'Android', 'iOS', 'Xamarin', 'Ionic', 'Cordova',
        'Swift UI', 'Jetpack Compose', 'Kotlin Multiplatform',
        
        # Data Science & ML
        'Machine Learning', 'ML', 'Deep Learning', 'AI', 'Artificial Intelligence',
        'TensorFlow', 'PyTorch', 'Keras', 'Scikit-learn', 'Pandas', 'NumPy', 'SciPy',
        'Matplotlib', 'Seaborn', 'Plotly', 'Jupyter', 'NLP', 'Computer Vision', 'OpenCV',
        'NLTK', 'spaCy', 'Transformers', 'BERT', 'GPT', 'LLM', 'Data Science', 'Big Data',
        'Hadoop', 'Spark', 'PySpark', 'Kafka', 'Airflow', 'MLflow',
        
        # API & Architecture
        'REST', 'REST API', 'RESTful', 'GraphQL', 'gRPC', 'WebSocket', 'Microservices',
        'SOA', 'Event-Driven', 'Serverless', 'API Gateway', 'OAuth', 'JWT', 'SOAP',
        
        # Testing
        'Jest', 'Mocha', 'Chai', 'Jasmine', 'Cypress', 'Selenium', 'Playwright', 'Puppeteer',
        'JUnit', 'TestNG', 'PyTest', 'unittest', 'RSpec', 'PHPUnit', 'Postman', 'Insomnia',
        
        # Version Control & Tools
        'Git', 'GitHub', 'GitLab', 'Bitbucket', 'SVN', 'Mercurial', 'Jira', 'Confluence',
        'Trello', 'Asana', 'Slack', 'VS Code', 'IntelliJ', 'Eclipse', 'PyCharm',
        
        # Methodologies
        'Agile', 'Scrum', 'Kanban', 'Waterfall', 'TDD', 'BDD', 'DDD', 'SOLID',
        'Design Patterns', 'OOP', 'Functional Programming', 'Responsive Design',
        
        # Other
        'RabbitMQ', 'ActiveMQ', 'Celery', 'Memcached', 'Varnish', 'HAProxy',
        'Prometheus', 'Grafana', 'ELK Stack', 'Splunk', 'New Relic', 'Datadog',
        'Blockchain', 'Web3', 'Solidity', 'Ethereum', 'Smart Contracts',
        'Unity', 'Unreal Engine', 'Game Development', 'AR', 'VR',
        'SAP', 'Salesforce', 'ServiceNow', 'Power BI', 'Tableau', 'Looker'
    ]


def extract_email_advanced(text):
    """Ultra-advanced email extraction with comprehensive patterns"""
    # Clean text first - remove extra spaces
    text = ' '.join(text.split())
    
    # Multiple email patterns for better detection
    patterns = [
        # Standard email
        r'[a-zA-Z0-9][a-zA-Z0-9._%+-]*@[a-zA-Z0-9][a-zA-Z0-9.-]*\.[a-zA-Z]{2,}',
        # With spaces around @
        r'[a-zA-Z0-9._%+-]+\s*@\s*[a-zA-Z0-9.-]+\s*\.\s*[a-zA-Z]{2,}',
        # Obfuscated with [at] or (at)
        r'[a-zA-Z0-9._%+-]+\s*[\[\(]?at[\]\)]?\s*[a-zA-Z0-9.-]+\s*\.\s*[a-zA-Z]{2,}',
        # With label
        r'(?:Email|E-mail|Mail|Contact)\s*[:\-]?\s*([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})',
        # In parentheses or brackets
        r'[\(\[]\s*([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})\s*[\)\]]',
        # After pipe or dash
        r'[\|\-]\s*([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})',
        # Anywhere in text (broad match)
        r'\b([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})\b',
    ]
    
    found_emails = []
    
    for pattern in patterns:
        matches = re.findall(pattern, text, re.IGNORECASE)
        for match in matches:
            # Handle tuple results from groups
            email = match if isinstance(match, str) else match[0] if match else ''
            if email:
                # Clean the email
                email = email.strip().lower()
                email = email.replace('[at]', '@').replace('(at)', '@')
                email = email.replace(' at ', '@').replace(' ', '')
                
                # Validate email format
                if '@' in email and '.' in email:
                    parts = email.split('@')
                    if len(parts) == 2 and '.' in parts[1]:
                        # Check for valid domain
                        domain_parts = parts[1].split('.')
                        if all(part for part in domain_parts):  # No empty parts
                            found_emails.append(email)
    
    # Return first valid email, prefer common domains
    if found_emails:
        # Prioritize common email providers
        common_domains = ['gmail', 'yahoo', 'outlook', 'hotmail', 'live', 'icloud', 'proton']
        for email in found_emails:
            for domain in common_domains:
                if domain in email:
                    return email
        # Return first found email
        return found_emails[0]
    
    return ''


def extract_phone_advanced(text):
    """Ultra-advanced phone extraction with comprehensive patterns"""
    # Clean text
    text = ' '.join(text.split())
    
    patterns = [
        # With label
        r'(?:Phone|Mobile|Tel|Contact|Cell|Call)\s*[:\-]?\s*([\+\d][\d\s\-\.\(\)]+)',
        # International format
        r'\+\d{1,4}[\s\-\.]?\(?\d{1,4}\)?[\s\-\.]?\d{1,4}[\s\-\.]?\d{1,9}',
        # US format with parentheses
        r'\(?\d{3}\)?[\s\-\.]?\d{3}[\s\-\.]?\d{4}',
        # General format
        r'\d{3}[\s\-\.]\d{3}[\s\-\.]\d{4}',
        # 10+ digits with separators
        r'\d{2,4}[\s\-\.]\d{2,4}[\s\-\.]\d{2,4}[\s\-\.]?\d{0,4}',
        # In parentheses or brackets
        r'[\(\[]\s*([\+\d][\d\s\-\.\(\)]+)\s*[\)\]]',
    ]
    
    found_phones = []
    
    for pattern in patterns:
        matches = re.findall(pattern, text, re.IGNORECASE)
        for match in matches:
            phone = match if isinstance(match, str) else match[0] if match else ''
            if phone:
                phone = phone.strip()
                # Count digits
                digits = re.sub(r'\D', '', phone)
                # Valid if 10-15 digits
                if 10 <= len(digits) <= 15:
                    found_phones.append(phone)
    
    # Return first valid phone
    return found_phones[0] if found_phones else ''


def extract_education(text):
    """Extract education details"""
    education = []
    text_lower = text.lower()
    
    # Degrees
    degrees = [
        'phd', 'ph.d', 'doctorate', 'post doctoral',
        'master', 'mba', 'ms', 'm.s', 'm.tech', 'mca', 'm.sc',
        'bachelor', 'b.tech', 'b.e', 'bca', 'b.sc', 'bba', 'ba', 'bs',
        'diploma', 'associate'
    ]
    
    for degree in degrees:
        if degree in text_lower:
            education.append(degree.upper())
    
    # Universities/Colleges
    uni_patterns = [
        r'(university|college|institute|school)\s+of\s+[\w\s]+',
        r'[\w\s]+\s+(university|college|institute)',
    ]
    
    for pattern in uni_patterns:
        matches = re.findall(pattern, text, re.IGNORECASE)
        education.extend([m if isinstance(m, str) else m[0] for m in matches[:2]])
    
    return list(set(education))[:5]  # Return top 5 unique


def extract_certifications(text):
    """Extract certifications"""
    certifications = []
    text_lower = text.lower()
    
    # Common certifications
    certs = [
        'AWS Certified', 'Azure Certified', 'GCP Certified',
        'PMP', 'PRINCE2', 'Scrum Master', 'CSM', 'PSM',
        'CISSP', 'CEH', 'CompTIA', 'CCNA', 'CCNP',
        'Oracle Certified', 'Microsoft Certified', 'Salesforce Certified',
        'CKA', 'CKAD', 'Kubernetes Certified',
        'Machine Learning Certificate', 'Data Science Certificate',
        'Six Sigma', 'ITIL', 'ISO'
    ]
    
    for cert in certs:
        if cert.lower() in text_lower:
            certifications.append(cert)
    
    # Pattern for "Certified in X"
    cert_pattern = r'certified\s+(?:in\s+)?([\w\s]+)'
    matches = re.findall(cert_pattern, text_lower)
    certifications.extend([m.strip().title() for m in matches[:3]])
    
    return list(set(certifications))[:10]


def extract_projects(text):
    """Extract project information"""
    projects = []
    text_lower = text.lower()
    
    # Look for project sections
    project_keywords = ['projects', 'project work', 'key projects', 'major projects']
    
    for keyword in project_keywords:
        if keyword in text_lower:
            start_idx = text_lower.find(keyword)
            # Extract next 500 characters
            section = text[start_idx:start_idx + 500]
            projects.append(section)
            break
    
    return projects


def extract_languages(text):
    """Extract spoken languages"""
    languages = []
    text_lower = text.lower()
    
    common_languages = [
        'English', 'Hindi', 'Spanish', 'French', 'German', 'Chinese', 'Mandarin',
        'Japanese', 'Korean', 'Arabic', 'Portuguese', 'Russian', 'Italian',
        'Telugu', 'Tamil', 'Kannada', 'Malayalam', 'Bengali', 'Marathi', 'Gujarati'
    ]
    
    for lang in common_languages:
        if lang.lower() in text_lower:
            languages.append(lang)
    
    return list(set(languages))[:5]


def extract_candidate_name(text):
    """SUPER SIMPLE name extraction - just look at first 3 lines"""
    lines = [line.strip() for line in text.split('\n') if line.strip()]
    
    if not lines:
        return 'Unknown Candidate'
    
    # Words that absolutely cannot be in a name
    bad_words = ['resume', 'cv', 'curriculum', 'experience', 'skills', 'from', 'with', 
                 'and', 'well', 'aws', 'azure', 'website', 'engineer', 'developer', 'as']
    
    # Check first 3 lines only
    for line in lines[:3]:
        # If line contains email/phone, try to extract just the name part before it
        if '@' in line or 'http' in line.lower() or re.search(r'\d{10}', line):
            # Try to extract text before "Email:", "@", "Phone:", etc.
            name_part = re.split(r'(?:Email|Phone|Tel|Mobile|@|http|\d{10})', line, flags=re.IGNORECASE)[0].strip()
            if name_part and 5 <= len(name_part) <= 60:
                line = name_part
            else:
                continue
        
        # Skip if too short or too long
        if len(line) < 5 or len(line) > 60:
            continue
        
        # Skip if contains bad words
        line_lower = line.lower()
        if any(bad_word in line_lower for bad_word in bad_words):
            continue
        
        # Split into words
        words = line.split()
        
        # Must be 2-4 words for a name
        if not (2 <= len(words) <= 4):
            continue
        
        # Check each word
        valid_words = []
        for word in words:
            # Clean the word
            clean = word.strip('.,;:!?-|"\'/\\')
            
            # Skip empty
            if not clean:
                continue
            
            # Must start with capital letter
            if not clean[0].isupper():
                continue
            
            # No digits allowed
            if any(c.isdigit() for c in clean):
                continue
            
            # Single letters are OK (like "K" for middle initial)
            if len(clean) == 1:
                if clean.isalpha():
                    valid_words.append(clean)
                continue
            
            # For multi-character words, must be mostly letters
            if sum(c.isalpha() for c in clean) < len(clean) * 0.7:
                continue
            
            valid_words.append(clean)
        
        # If we got 2-4 valid words, that's the name!
        if 2 <= len(valid_words) <= 4:
            return ' '.join(valid_words).title()
    
    # Fallback: try to get from email
    email_match = re.search(r'[\w\.-]+@[\w\.-]+', text)
    if email_match:
        email = email_match.group(0)
        username = email.split('@')[0]
        parts = re.split(r'[._-]', username)
        clean_parts = [p for p in parts if p.isalpha() and len(p) >= 2]
        if len(clean_parts) >= 2:
            return ' '.join(clean_parts[:3]).title()
    
    return 'Unknown Candidate'


def parse_resume(text):
    """Advanced resume parsing with comprehensive data extraction"""
    candidate = {
        'id': str(uuid.uuid4()),
        'name': '',
        'email': '',
        'phone': '',
        'skills': [],
        'years_experience': 0,
        'availability': 'Available',
        'work_experience': [],
        'education': [],
        'certifications': [],
        'projects': [],
        'languages': [],
        'resume_text': text[:2000]  # Store first 2000 chars for better matching
    }
    
    # Extract email with advanced detection
    candidate['email'] = extract_email_advanced(text)
    
    # Extract phone with advanced detection
    candidate['phone'] = extract_phone_advanced(text)
    
    # Extract name - improved logic with multiple strategies
    candidate['name'] = extract_candidate_name(text)
    
    # Extract skills with comprehensive list
    comprehensive_skills = get_comprehensive_skills_list()
    text_lower = text.lower()
    found_skills = set()
    
    for skill in comprehensive_skills:
        # Use word boundaries for better matching
        pattern = r'\b' + re.escape(skill.lower()) + r'\b'
        if re.search(pattern, text_lower):
            found_skills.add(skill)
    
    candidate['skills'] = list(found_skills)
    
    # Estimate experience - improved patterns
    experience_patterns = [
        r'(\d+)\+?\s*(?:years?|yrs?)\s*(?:of)?\s*(?:experience|exp)',
        r'experience\s*:?\s*(\d+)\+?\s*(?:years?|yrs?)',
        r'(\d+)\+?\s*(?:years?|yrs?)'
    ]
    
    max_exp = 0
    for pattern in experience_patterns:
        matches = re.findall(pattern, text_lower)
        if matches:
            max_exp = max(max_exp, max([int(exp) for exp in matches]))
    
    candidate['years_experience'] = max_exp
    
    # Extract work experience sections - enhanced
    work_exp_keywords = ['experience', 'employment', 'work history', 'professional experience', 'career history']
    for keyword in work_exp_keywords:
        if keyword in text_lower:
            start_idx = text_lower.find(keyword)
            # Extract larger section for better context
            section = text[start_idx:start_idx + 1000]
            # Clean and split into individual experiences
            lines = [line.strip() for line in section.split('\n') if line.strip() and len(line.strip()) > 20]
            candidate['work_experience'].extend(lines[:5])  # Take first 5 meaningful lines
            break
    
    # Extract additional information
    candidate['education'] = extract_education(text)
    candidate['certifications'] = extract_certifications(text)
    candidate['projects'] = extract_projects(text)
    candidate['languages'] = extract_languages(text)
    
    # Calculate a completeness score
    completeness = 0
    if candidate['name']: completeness += 10
    if candidate['email']: completeness += 15
    if candidate['phone']: completeness += 10
    if candidate['skills']: completeness += 20
    if candidate['years_experience'] > 0: completeness += 15
    if candidate['work_experience']: completeness += 15
    if candidate['education']: completeness += 10
    if candidate['certifications']: completeness += 5
    
    candidate['profile_completeness'] = completeness
    
    return candidate


def extract_skills_from_description(description):
    """
    Extract technical skills from job description using comprehensive list
    """
    comprehensive_skills = get_comprehensive_skills_list()
    description_lower = description.lower()
    found_skills = set()
    
    for skill in comprehensive_skills:
        # Use word boundaries for accurate matching
        pattern = r'\b' + re.escape(skill.lower()) + r'\b'
        if re.search(pattern, description_lower):
            found_skills.add(skill)
    
    return list(found_skills)


def ai_match_candidates(project_requirements, candidates):
    """
    Enhanced AI-powered matching with better accuracy
    Uses multiple factors: TF-IDF similarity, skill matching, experience, and text overlap
    """
    if not candidates:
        return []
    
    # Get job description
    description = project_requirements.get('description', '')
    
    # Extract skills from description
    extracted_skills = extract_skills_from_description(description)
    
    # Prepare enhanced requirement text (repeat skills for emphasis)
    requirement_text = f"{description} {' '.join(extracted_skills * 3)}"
    
    candidate_texts = []
    for candidate in candidates:
        # Build comprehensive candidate text with all extracted data
        skills_text = ' '.join(candidate.get('skills', [])) * 3  # Emphasize skills more
        exp_text = ' '.join([exp.get('description', '') for exp in candidate.get('work_experience', [])])
        resume_text = candidate.get('resume_text', '')
        education_text = ' '.join(candidate.get('education', []))
        cert_text = ' '.join(candidate.get('certifications', []))
        project_text = ' '.join(candidate.get('projects', []))
        
        # Combine all text with emphasis on important parts
        candidate_text = f"{skills_text} {skills_text} {exp_text} {resume_text} {education_text} {cert_text} {project_text}"
        candidate_texts.append(candidate_text)
    
    # Create TF-IDF vectors with better parameters
    try:
        vectorizer = TfidfVectorizer(
            stop_words='english',
            max_features=200,  # Increased from 100
            ngram_range=(1, 2),  # Include bigrams for better context
            min_df=1,
            max_df=0.95
        )
        all_texts = [requirement_text] + candidate_texts
        tfidf_matrix = vectorizer.fit_transform(all_texts)
        
        # Calculate cosine similarity
        requirement_vector = tfidf_matrix[0:1]
        candidate_vectors = tfidf_matrix[1:]
        similarities = cosine_similarity(requirement_vector, candidate_vectors)[0]
        
        # Add similarity scores to candidates
        ranked_candidates = []
        for idx, candidate in enumerate(candidates):
            candidate_copy = candidate.copy()
            
            # Base TF-IDF score (40% weight)
            tfidf_score = float(similarities[idx]) * 100
            
            # Skill matching score (50% weight)
            skill_score = 0
            if extracted_skills:
                required_skills = set([s.lower() for s in extracted_skills])
                candidate_skills = set([s.lower() for s in candidate.get('skills', [])])
                skill_match_count = len(required_skills.intersection(candidate_skills))
                
                if len(required_skills) > 0:
                    skill_score = (skill_match_count / len(required_skills)) * 100
                
                # Bonus for having more skills than required
                if skill_match_count > 0:
                    skill_score += min(10, len(candidate_skills) - len(required_skills))
            
            # Experience score (10% weight)
            exp_score = min(100, candidate.get('years_experience', 0) * 10)
            
            # Calculate weighted final score
            final_score = (tfidf_score * 0.4) + (skill_score * 0.5) + (exp_score * 0.1)
            
            # Bonus for education (up to +5%)
            if candidate.get('education'):
                education_bonus = min(5, len(candidate.get('education', [])) * 2)
                final_score += education_bonus
            
            # Bonus for certifications (up to +5%)
            if candidate.get('certifications'):
                cert_bonus = min(5, len(candidate.get('certifications', [])) * 1.5)
                final_score += cert_bonus
            
            # Bonus for projects (up to +3%)
            if candidate.get('projects'):
                final_score += 3
            
            # Bonus for profile completeness (up to +5%)
            completeness = candidate.get('profile_completeness', 0)
            if completeness >= 80:
                final_score += 5
            elif completeness >= 60:
                final_score += 3
            
            # Boost for availability
            if candidate.get('availability') == 'Available':
                final_score *= 1.15  # 15% boost
            
            # Cap at 100
            candidate_copy['match_score'] = min(100, final_score)
            
            # Add debug info
            candidate_copy['match_details'] = {
                'tfidf_score': round(tfidf_score, 2),
                'skill_score': round(skill_score, 2),
                'exp_score': round(exp_score, 2),
                'matched_skills': list(set([s.lower() for s in extracted_skills]).intersection(set([s.lower() for s in candidate.get('skills', [])]))),
                'total_skills': len(candidate.get('skills', []))
            }
            
            ranked_candidates.append(candidate_copy)
        
        # Sort by match score
        ranked_candidates.sort(key=lambda x: x['match_score'], reverse=True)
        
        return ranked_candidates
    
    except Exception as e:
        print(f"Error in AI matching: {e}")
        import traceback
        traceback.print_exc()
        return candidates


@app.route('/api/candidates', methods=['GET'])
def get_candidates():
    """Get all candidates with optional filtering and pagination"""
    candidates = load_candidates()
    
    # Apply filters
    skills = request.args.get('skills', '').lower()
    min_experience = request.args.get('min_experience', type=int)
    availability = request.args.get('availability')
    search_query = request.args.get('search', '').lower()
    
    # Pagination parameters
    page = request.args.get('page', 1, type=int)
    page_size = min(request.args.get('page_size', DEFAULT_PAGE_SIZE, type=int), MAX_PAGE_SIZE)
    
    filtered_candidates = candidates
    
    # Search filter
    if search_query:
        filtered_candidates = [
            c for c in filtered_candidates
            if search_query in c.get('name', '').lower() or 
               search_query in c.get('email', '').lower() or
               any(search_query in skill.lower() for skill in c.get('skills', []))
        ]
    
    # Skills filter
    if skills:
        skill_list = [s.strip() for s in skills.split(',')]
        filtered_candidates = [
            c for c in filtered_candidates
            if any(skill in [s.lower() for s in c.get('skills', [])] for skill in skill_list)
        ]
    
    # Experience filter
    if min_experience is not None:
        filtered_candidates = [
            c for c in filtered_candidates
            if c.get('years_experience', 0) >= min_experience
        ]
    
    # Availability filter
    if availability:
        filtered_candidates = [
            c for c in filtered_candidates
            if c.get('availability', '').lower() == availability.lower()
        ]
    
    # Calculate pagination
    total_count = len(filtered_candidates)
    total_pages = (total_count + page_size - 1) // page_size
    start_idx = (page - 1) * page_size
    end_idx = start_idx + page_size
    
    paginated_candidates = filtered_candidates[start_idx:end_idx]
    
    return jsonify({
        'candidates': paginated_candidates,
        'pagination': {
            'page': page,
            'page_size': page_size,
            'total_count': total_count,
            'total_pages': total_pages,
            'has_next': page < total_pages,
            'has_prev': page > 1
        }
    }), 200


@app.route('/api/candidates/<candidate_id>', methods=['GET'])
def get_candidate(candidate_id):
    """Get single candidate by ID"""
    candidates = load_candidates()
    candidate = next((c for c in candidates if c['id'] == candidate_id), None)
    
    if not candidate:
        return jsonify({'error': 'Candidate not found'}), 404
    
    return jsonify(candidate), 200


@app.route('/api/candidates', methods=['POST'])
def create_candidate():
    """Create a new candidate manually"""
    try:
        data = request.json
        
        if not data.get('name') or not data.get('skills'):
            return jsonify({'error': 'Name and skills are required'}), 400
        
        candidates = load_candidates()
        
        new_candidate = {
            'id': str(uuid.uuid4()),
            'name': data.get('name', ''),
            'email': data.get('email', ''),
            'phone': data.get('phone', ''),
            'skills': data.get('skills', []),
            'years_experience': data.get('years_experience', 0),
            'availability': data.get('availability', 'Available'),
            'work_experience': data.get('work_experience', [])
        }
        
        candidates.append(new_candidate)
        save_candidates(candidates)
        
        return jsonify({
            'message': 'Candidate added successfully',
            'candidate': new_candidate
        }), 201
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/candidates/<candidate_id>', methods=['PUT'])
def update_candidate(candidate_id):
    """Update candidate information"""
    candidates = load_candidates()
    candidate_idx = next((i for i, c in enumerate(candidates) if c['id'] == candidate_id), None)
    
    if candidate_idx is None:
        return jsonify({'error': 'Candidate not found'}), 404
    
    data = request.json
    candidates[candidate_idx].update(data)
    save_candidates(candidates)
    
    return jsonify(candidates[candidate_idx]), 200


@app.route('/api/upload-resume', methods=['POST'])
def upload_resume():
    """Upload and parse resume file"""
    try:
        if 'resume' not in request.files:
            return jsonify({'error': 'No file uploaded'}), 400
        
        file = request.files['resume']
        
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': 'Invalid file type. Allowed types: PDF, DOC, DOCX, TXT'}), 400
        
        # Save file
        filename = secure_filename(file.filename)
        filepath = os.path.join(UPLOAD_FOLDER, f"{uuid.uuid4()}_{filename}")
        file.save(filepath)
        
        # Extract text from file
        text = extract_text_from_file(filepath)
        
        # Parse resume
        candidate = parse_resume(text)
        
        # Add to candidates
        candidates = load_candidates()
        candidates.append(candidate)
        save_candidates(candidates)
        
        return jsonify({
            'message': f'Resume uploaded successfully. Extracted candidate: {candidate["name"] or "Unknown"}',
            'candidate': candidate
        }), 201
    
    except Exception as e:
        return jsonify({'error': f'Error processing resume: {str(e)}'}), 500


@app.route('/api/match-candidates', methods=['POST'])
def match_candidates():
    """AI-powered candidate matching for project requirements - returns top matches only"""
    try:
        project_requirements = request.json
        candidates = load_candidates()
        
        # Get limit from request or use default
        limit = request.json.get('limit', TOP_MATCHES_LIMIT)
        limit = min(limit, 100)  # Cap at 100
        
        # Get matched candidates
        matched_candidates = ai_match_candidates(project_requirements, candidates)
        
        # Filter by minimum score threshold and return top matches
        top_matches = [
            c for c in matched_candidates 
            if c.get('match_score', 0) >= MATCH_SCORE_THRESHOLD
        ][:limit]
        
        return jsonify({
            'matches': top_matches,
            'total_scanned': len(candidates),
            'matches_found': len(top_matches),
            'threshold': MATCH_SCORE_THRESHOLD
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/careers/apply', methods=['POST'])
def career_application():
    """Handle career applications from the website"""
    print(f"=== CAREERS APPLY ENDPOINT HIT ===")
    print(f"Content-Type: {request.content_type}")
    print(f"Method: {request.method}")
    try:
        # Handle form data (multipart/form-data)
        if request.content_type.startswith('multipart/form-data'):
            form_data = request.form
            file = request.files.get('resume')
            
            # Debug: Print received form data
            print("=== FORM DATA RECEIVED ===")
            for key, value in form_data.items():
                print(f"{key}: {value}")
            print("=== END FORM DATA ===")
            
            # Validate required fields
            required_fields = ['firstName', 'lastName', 'email', 'phone', 'position', 'experience', 'primarySkills', 'technology', 'location']
            missing_fields = []
            for field in required_fields:
                if not form_data.get(field):
                    missing_fields.append(field)
            
            if missing_fields:
                print(f"Missing required fields: {missing_fields}")
                return jsonify({'error': f'Missing required fields: {", ".join(missing_fields)}'}), 400
            
            # Create candidate data
            candidate_data = {
                'id': str(uuid.uuid4()),
                'name': f"{form_data['firstName']} {form_data['lastName']}",
                'email': form_data['email'],
                'phone': form_data['phone'],
                'linkedin': form_data.get('linkedin', ''),
                'position': form_data['position'],
                'experience': form_data['experience'],
                'technology': form_data['technology'],
                'location': form_data['location'],
                'primarySkills': [skill.strip() for skill in form_data['primarySkills'].split(',') if skill.strip()],
                'secondarySkills': [skill.strip() for skill in form_data.get('secondarySkills', '').split(',') if skill.strip()],
                'skills': [skill.strip() for skill in (form_data['primarySkills'] + ',' + form_data.get('secondarySkills', '')).split(',') if skill.strip()],
                'consent': form_data.get('consent', 'false').lower() == 'true',
                'submissionDate': datetime.now().isoformat(),
                'source': 'Website Application'
            }
            
            # Handle resume file if provided
            if file and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                file_id = str(uuid.uuid4())
                filepath = os.path.join(UPLOAD_FOLDER, f"{file_id}_{filename}")
                file.save(filepath)
                
                # Extract text and parse resume
                text = extract_text_from_file(filepath)
                parsed_data = parse_resume(text)
                
                # Merge parsed data with form data
                candidate_data.update({
                    'parsed_resume': parsed_data,
                    'resume_file': filename,
                    'resume_path': filepath
                })
            
            # Handle ID proof file if provided
            id_proof_file = request.files.get('idProof')
            if id_proof_file and id_proof_file.filename:
                # Allow image files for ID proof
                allowed_id_extensions = {'pdf', 'jpg', 'jpeg', 'png'}
                if '.' in id_proof_file.filename and id_proof_file.filename.rsplit('.', 1)[1].lower() in allowed_id_extensions:
                    id_filename = secure_filename(id_proof_file.filename)
                    id_file_id = str(uuid.uuid4())
                    id_filepath = os.path.join(UPLOAD_FOLDER, f"id_{id_file_id}_{id_filename}")
                    id_proof_file.save(id_filepath)
                    
                    candidate_data.update({
                        'id_proof_file': id_filename,
                        'id_proof_path': id_filepath
                    })
            
            # Save to candidates database
            candidates = load_candidates()
            candidates.append(candidate_data)
            save_candidates(candidates)
            
            return jsonify({
                'message': 'Application submitted successfully!',
                'candidate_id': candidate_data['id']
            }), 201
        
        else:
            return jsonify({'error': 'Invalid content type. Expected multipart/form-data'}), 400
    
    except Exception as e:
        print(f"Error processing career application: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': 'Internal server error'}), 500


@app.route('/api/batch-upload-resumes', methods=['POST'])
def batch_upload_resumes():
    """Batch upload and process multiple resumes at once"""
    try:
        if 'resumes' not in request.files:
            return jsonify({'error': 'No files uploaded'}), 400
        
        files = request.files.getlist('resumes')
        
        if len(files) == 0:
            return jsonify({'error': 'No files selected'}), 400
        
        if len(files) > BATCH_UPLOAD_MAX_FILES:
            return jsonify({
                'error': f'Too many files. Maximum {BATCH_UPLOAD_MAX_FILES} files allowed per batch'
            }), 400
        
        # Process files in parallel
        results = {
            'successful': [],
            'failed': [],
            'total': len(files)
        }
        
        def process_single_resume(file):
            try:
                if file.filename == '':
                    return {'status': 'failed', 'filename': 'empty', 'error': 'Empty filename'}
                
                if not allowed_file(file.filename):
                    return {
                        'status': 'failed',
                        'filename': file.filename,
                        'error': 'Invalid file type'
                    }
                
                # Save file
                filename = secure_filename(file.filename)
                filepath = os.path.join(UPLOAD_FOLDER, f"{uuid.uuid4()}_{filename}")
                file.save(filepath)
                
                # Extract text
                text = extract_text_from_file(filepath)
                
                # Parse resume
                candidate = parse_resume(text)
                
                return {
                    'status': 'success',
                    'filename': file.filename,
                    'candidate': candidate
                }
            
            except Exception as e:
                return {
                    'status': 'failed',
                    'filename': file.filename if file.filename else 'unknown',
                    'error': str(e)
                }
        
        # Process files in parallel using ThreadPoolExecutor
        with ThreadPoolExecutor(max_workers=10) as executor:
            future_to_file = {executor.submit(process_single_resume, file): file for file in files}
            
            for future in as_completed(future_to_file):
                result = future.result()
                
                if result['status'] == 'success':
                    results['successful'].append(result)
                else:
                    results['failed'].append(result)
        
        # Add all successful candidates to database in one batch
        if results['successful']:
            candidates = load_candidates()
            new_candidates = [r['candidate'] for r in results['successful']]
            candidates.extend(new_candidates)
            save_candidates(candidates)
        
        return jsonify({
            'message': f'Processed {results["total"]} resumes',
            'successful_count': len(results['successful']),
            'failed_count': len(results['failed']),
            'successful': results['successful'],
            'failed': results['failed']
        }), 201
    
    except Exception as e:
        return jsonify({'error': f'Error processing batch upload: {str(e)}'}), 500


@app.route('/api/candidates/<candidate_id>', methods=['DELETE'])
def delete_candidate(candidate_id):
    """Delete a candidate and associated resume files"""
    candidates = load_candidates()
    candidate_idx = next((i for i, c in enumerate(candidates) if c['id'] == candidate_id), None)
    
    if candidate_idx is None:
        return jsonify({'error': 'Candidate not found'}), 404
    
    deleted_candidate = candidates.pop(candidate_idx)
    save_candidates(candidates)
    
    # Try to delete associated resume files (if any)
    try:
        for filename in os.listdir(UPLOAD_FOLDER):
            if candidate_id in filename:
                file_path = os.path.join(UPLOAD_FOLDER, filename)
                os.remove(file_path)
    except Exception as e:
        print(f"Could not delete resume file: {e}")
    
    return jsonify({
        'message': 'Candidate deleted successfully',
        'candidate': deleted_candidate
    }), 200


@app.route('/api/debug/routes', methods=['GET'])
def list_routes():
    """List all registered routes for debugging"""
    routes = []
    for rule in app.url_map.iter_rules():
        routes.append({
            'endpoint': rule.endpoint,
            'methods': list(rule.methods),
            'path': str(rule)
        })
    return jsonify(routes)

@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Get dashboard statistics"""
    candidates = load_candidates()
    
    total_candidates = len(candidates)
    available_candidates = len([c for c in candidates if c.get('availability') == 'Available'])
    
    # Get skill distribution
    all_skills = {}
    for candidate in candidates:
        for skill in candidate.get('skills', []):
            all_skills[skill] = all_skills.get(skill, 0) + 1
    
    # Top skills
    top_skills = sorted(all_skills.items(), key=lambda x: x[1], reverse=True)[:10]
    
    return jsonify({
        'total_candidates': total_candidates,
        'available_candidates': available_candidates,
        'busy_candidates': total_candidates - available_candidates,
        'top_skills': [{'skill': s[0], 'count': s[1]} for s in top_skills]
    }), 200


@app.route('/api/test-resume')
def test_resume():
    """Simple test endpoint"""
    return jsonify({'message': 'Resume endpoint is working!'}), 200


@app.route('/api/view-resume', methods=['GET'])
def view_resume_by_query():
    """View or download candidate's resume file using query parameter"""
    candidate_id = request.args.get('id')
    
    if not candidate_id:
        return jsonify({'error': 'Missing candidate ID'}), 400
    
    print(f"[RESUME] Request for candidate_id: {candidate_id}")
    
    try:
        candidates = load_candidates()
        print(f"[RESUME] Loaded {len(candidates)} candidates")
        candidate = next((c for c in candidates if c['id'] == candidate_id), None)
        print(f"[RESUME] Found candidate: {candidate.get('name') if candidate else 'NOT FOUND'}")
        
        if not candidate:
            return jsonify({'error': 'Candidate not found'}), 404
        
        # Get resume file name
        resume_file = candidate.get('resume_file')
        if not resume_file:
            return jsonify({'error': 'No resume file found for this candidate'}), 404
        
        print(f"[RESUME] Resume file: {resume_file}")
        
        # Construct file path
        file_path = os.path.join(UPLOAD_FOLDER, resume_file)
        print(f"[RESUME] File path: {file_path}")
        print(f"[RESUME] File exists: {os.path.exists(file_path)}")
        
        if not os.path.exists(file_path):
            return jsonify({'error': f'Resume file not found on server: {file_path}'}), 404
        
        # Return file for download/viewing
        return send_file(
            file_path,
            as_attachment=False,  # Display in browser if possible
            download_name=f"{candidate.get('name', 'resume').replace(' ', '_')}_resume{os.path.splitext(resume_file)[1]}"
        )
    except Exception as e:
        print(f"[RESUME] Error: {str(e)}")
        return jsonify({'error': f'Error serving resume: {str(e)}'}), 500


@app.route('/api/download-resume/<candidate_id>', methods=['GET'])
def download_resume(candidate_id):
    """Download candidate's resume file"""
    if not candidate_id:
        return jsonify({'error': 'Missing candidate ID'}), 400
    
    print(f"[DOWNLOAD] Request for candidate_id: {candidate_id}")
    
    try:
        candidates = load_candidates()
        candidate = next((c for c in candidates if c['id'] == candidate_id), None)
        
        if not candidate:
            return jsonify({'error': 'Candidate not found'}), 404
        
        # Try to get resume file from different possible fields
        resume_file = candidate.get('resume_file') or candidate.get('resume_path')
        
        if not resume_file:
            return jsonify({'error': 'No resume file found for this candidate'}), 404
        
        # If resume_path is full path, extract just the filename
        if os.path.isabs(resume_file):
            resume_file = os.path.basename(resume_file)
        
        # Construct file path
        file_path = os.path.join(UPLOAD_FOLDER, resume_file)
        print(f"[DOWNLOAD] File path: {file_path}")
        print(f"[DOWNLOAD] File exists: {os.path.exists(file_path)}")
        
        if not os.path.exists(file_path):
            # Try alternative: check if resume_path is stored as full path
            alt_path = candidate.get('resume_path')
            if alt_path and os.path.exists(alt_path):
                file_path = alt_path
            else:
                return jsonify({'error': 'Resume file not found on server'}), 404
        
        # Get file extension
        file_ext = os.path.splitext(file_path)[1]
        candidate_name = candidate.get('name', 'candidate').replace(' ', '_')
        download_name = f"{candidate_name}_resume{file_ext}"
        
        # Return file for download
        return send_file(
            file_path,
            as_attachment=True,
            download_name=download_name
        )
    except Exception as e:
        print(f"[DOWNLOAD] Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': f'Error downloading resume: {str(e)}'}), 500


# Google Sheets Integration Endpoints
@app.route('/api/google-sheets/status', methods=['GET'])
def google_sheets_status():
    """Check Google Sheets service status"""
    try:
        from google_sheets_service import google_sheets_service
        
        if google_sheets_service.service is None:
            return jsonify({
                'status': 'error',
                'message': 'Google Sheets service not initialized',
                'service_account_email': google_sheets_service.get_service_account_email()
            }), 503
        
        return jsonify({
            'status': 'ready',
            'message': 'Google Sheets service is ready',
            'service_account_email': google_sheets_service.get_service_account_email()
        }), 200
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Error checking service status: {str(e)}'
        }), 500


@app.route('/api/google-sheets/test-connection', methods=['POST'])
def test_google_sheets_connection():
    """Test connection to a specific Google Sheets spreadsheet"""
    try:
        from google_sheets_service import google_sheets_service
        
        data = request.get_json()
        spreadsheet_id = data.get('spreadsheet_id')
        
        if not spreadsheet_id:
            return jsonify({'error': 'Spreadsheet ID is required'}), 400
        
        success, message = google_sheets_service.test_connection(spreadsheet_id)
        
        if success:
            return jsonify({
                'status': 'success',
                'message': message
            }), 200
        else:
            return jsonify({
                'status': 'error',
                'message': message
            }), 400
            
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Error testing connection: {str(e)}'
        }), 500


@app.route('/api/google-sheets/responses', methods=['POST'])
def get_google_form_responses():
    """Get all responses from Google Form (via Google Sheets)"""
    try:
        from google_sheets_service import google_sheets_service
        
        data = request.get_json()
        spreadsheet_id = data.get('spreadsheet_id')
        sheet_name = data.get('sheet_name', 'Form Responses 1')
        
        if not spreadsheet_id:
            return jsonify({'error': 'Spreadsheet ID is required'}), 400
        
        responses, message = google_sheets_service.get_form_responses(spreadsheet_id, sheet_name)
        
        if responses is None:
            return jsonify({
                'status': 'error',
                'message': message
            }), 400
        
        return jsonify({
            'status': 'success',
            'message': message,
            'responses': responses,
            'count': len(responses)
        }), 200
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Error retrieving responses: {str(e)}'
        }), 500


@app.route('/api/google-sheets/statistics', methods=['POST'])
def get_google_form_statistics():
    """Get statistics about Google Form responses"""
    try:
        from google_sheets_service import google_sheets_service
        
        data = request.get_json()
        spreadsheet_id = data.get('spreadsheet_id')
        sheet_name = data.get('sheet_name', 'Form Responses 1')
        
        if not spreadsheet_id:
            return jsonify({'error': 'Spreadsheet ID is required'}), 400
        
        stats, message = google_sheets_service.get_form_statistics(spreadsheet_id, sheet_name)
        
        if stats is None:
            return jsonify({
                'status': 'error',
                'message': message
            }), 400
        
        return jsonify({
            'status': 'success',
            'message': message,
            'statistics': stats
        }), 200
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Error retrieving statistics: {str(e)}'
        }), 500


@app.route('/api/google-sheets/info', methods=['POST'])
def get_spreadsheet_info():
    """Get information about the spreadsheet structure"""
    try:
        from google_sheets_service import google_sheets_service
        
        data = request.get_json()
        spreadsheet_id = data.get('spreadsheet_id')
        
        if not spreadsheet_id:
            return jsonify({'error': 'Spreadsheet ID is required'}), 400
        
        info, message = google_sheets_service.get_spreadsheet_info(spreadsheet_id)
        
        if info is None:
            return jsonify({
                'status': 'error',
                'message': message
            }), 400
        
        return jsonify({
            'status': 'success',
            'message': message,
            'info': info
        }), 200
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Error retrieving spreadsheet info: {str(e)}'
        }), 500


@app.route('/api/google-sheets/sync-to-candidates', methods=['POST'])
def sync_google_forms_to_candidates():
    """Convert Google Forms responses directly to candidate profiles"""
    try:
        from google_sheets_service import google_sheets_service
        
        data = request.get_json()
        spreadsheet_id = data.get('spreadsheet_id')
        sheet_name = data.get('sheet_name', 'Form Responses 1')
        
        if not spreadsheet_id:
            return jsonify({'error': 'Spreadsheet ID is required'}), 400
        
        # Get form responses
        responses, message = google_sheets_service.get_form_responses(spreadsheet_id, sheet_name)
        
        if responses is None:
            return jsonify({
                'status': 'error',
                'message': message
            }), 400
        
        if not responses:
            return jsonify({
                'status': 'success',
                'message': 'No responses found to sync',
                'candidates_added': 0,
                'candidates_updated': 0
            }), 200
        
        # Load existing candidates
        candidates = load_candidates()
        candidates_added = 0
        candidates_updated = 0
        
        for response in responses:
            # Map form fields to candidate fields
            candidate_data = map_form_response_to_candidate(response)
            
            if not candidate_data.get('email'):
                continue  # Skip responses without email
            
            # Check if candidate already exists (by email)
            existing_candidate = next((c for c in candidates if c.get('email') == candidate_data['email']), None)
            
            if existing_candidate:
                # Update existing candidate
                existing_candidate.update(candidate_data)
                candidates_updated += 1
            else:
                # Add new candidate
                candidate_data['id'] = str(uuid.uuid4())
                candidate_data['created_at'] = datetime.now().isoformat()
                candidates.append(candidate_data)
                candidates_added += 1
        
        # Save updated candidates
        save_candidates(candidates)
        
        return jsonify({
            'status': 'success',
            'message': f'Successfully synced {len(responses)} form responses',
            'candidates_added': candidates_added,
            'candidates_updated': candidates_updated,
            'total_responses': len(responses)
        }), 200
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Error syncing form responses: {str(e)}'
        }), 500


def map_form_response_to_candidate(response):
    """Map Google Forms response fields to candidate data structure"""
    candidate = {
        'name': '',
        'email': '',
        'phone': '',
        'skills': [],
        'years_experience': 0,
        'availability': 'Available',
        'location': '',
        'position_interest': '',
        'resume_url': '',
        'platform': 'Google Forms',
        'updated_at': datetime.now().isoformat()
    }
    
    # Common field mappings (case-insensitive)
    field_mappings = {
        # Name fields
        'name': ['name', 'full name', 'candidate name', 'your name'],
        'email': ['email', 'email address', 'e-mail'],
        'phone': ['phone', 'phone number', 'mobile', 'contact number'],
        'skills': ['skills', 'technical skills', 'technologies', 'expertise'],
        'years_experience': ['experience', 'years of experience', 'work experience', 'total experience'],
        'location': ['location', 'city', 'current location', 'address'],
        'position_interest': ['position', 'job title', 'role', 'position of interest', 'desired role'],
        'availability': ['availability', 'when can you start', 'available from'],
        'resume_url': ['resume', 'cv', 'resume link', 'upload resume', 'resume file']
    }
    
    # Process each field in the response
    for form_field, form_value in response.items():
        if not form_value or str(form_value).strip() == '':
            continue
            
        form_field_lower = form_field.lower().strip()
        
        # Find matching candidate field
        for candidate_field, possible_names in field_mappings.items():
            if any(possible_name in form_field_lower for possible_name in possible_names):
                if candidate_field == 'skills':
                    # Parse skills (comma-separated or newline-separated)
                    skills_text = str(form_value)
                    skills = [skill.strip() for skill in skills_text.replace('\n', ',').split(',') if skill.strip()]
                    candidate[candidate_field] = skills
                elif candidate_field == 'years_experience':
                    # Extract numeric value from experience
                    try:
                        exp_str = str(form_value).lower()
                        # Look for numbers in the text
                        import re
                        numbers = re.findall(r'\d+', exp_str)
                        if numbers:
                            candidate[candidate_field] = int(numbers[0])
                    except:
                        candidate[candidate_field] = 0
                else:
                    candidate[candidate_field] = str(form_value).strip()
                break
    
    # Set default name if empty
    if not candidate['name'] and candidate['email']:
        candidate['name'] = candidate['email'].split('@')[0].replace('.', ' ').title()
    
    return candidate


class OneDriveResumeHandler(FileSystemEventHandler):
    """Handler for OneDrive resume file events"""
    
    def __init__(self):
        super().__init__()
        self.processing = set()  # Track files being processed
    
    def on_created(self, event):
        """Handle new file creation in OneDrive folder"""
        if event.is_directory:
            return
        
        filepath = event.src_path
        filename = os.path.basename(filepath)
        
        # Check if it's a valid resume file
        if not allowed_file(filename):
            print(f"Skipping non-resume file: {filename}")
            return
        
        # Avoid processing the same file multiple times
        if filepath in self.processing:
            return
        
        self.processing.add(filepath)
        
        # Wait a bit for file to be fully written
        time.sleep(2)
        
        try:
            self.process_onedrive_resume(filepath, filename)
        finally:
            self.processing.discard(filepath)
    
    def process_onedrive_resume(self, filepath, filename):
        """Process a resume file from OneDrive"""
        try:
            print(f"\n[AUTO-UPLOAD] Processing resume from OneDrive: {filename}")
            
            # Extract text from the file
            text = extract_text_from_file(filepath)
            
            if not text or len(text.strip()) < 50:
                print(f"[WARNING] Skipping {filename}: Insufficient text content")
                return
            
            # Parse the resume
            candidate_data = parse_resume(text)
            
            # Copy file to uploads folder
            secure_name = secure_filename(filename)
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            new_filename = f"{timestamp}_{secure_name}"
            upload_path = os.path.join(UPLOAD_FOLDER, new_filename)
            
            shutil.copy2(filepath, upload_path)
            candidate_data['resume_file'] = new_filename
            candidate_data['upload_date'] = datetime.now().isoformat()
            candidate_data['source'] = 'OneDrive Auto-Upload'
            
            # Add to database
            candidates = load_candidates()
            
            # Check for duplicates by email
            if candidate_data.get('email'):
                existing = [c for c in candidates if c.get('email') == candidate_data['email']]
                if existing:
                    print(f"[WARNING] Duplicate found: {candidate_data.get('name', 'Unknown')} ({candidate_data['email']})")
                    print(f"   Skipping to avoid duplicate entry")
                    return
            
            candidates.append(candidate_data)
            save_candidates(candidates)
            
            print(f"[SUCCESS] Successfully added: {candidate_data.get('name', 'Unknown')})")
            print(f"   Email: {candidate_data.get('email', 'N/A')}")
            print(f"   Skills: {', '.join(candidate_data.get('skills', [])[:5])}")
            
            # Move file to processed folder
            if ONEDRIVE_PROCESSED_FOLDER:
                processed_path = os.path.join(ONEDRIVE_PROCESSED_FOLDER, filename)
                # Handle duplicates in processed folder
                counter = 1
                base_name, ext = os.path.splitext(filename)
                while os.path.exists(processed_path):
                    processed_path = os.path.join(ONEDRIVE_PROCESSED_FOLDER, f"{base_name}_{counter}{ext}")
                    counter += 1
                
                shutil.move(filepath, processed_path)
                print(f"[INFO] Moved to processed: {os.path.basename(processed_path)}")
            
        except Exception as e:
            print(f"[ERROR] Error processing {filename}: {str(e)}")
            import traceback
            traceback.print_exc()


def start_onedrive_watcher():
    """Start the OneDrive folder watcher in a separate thread"""
    if not ONEDRIVE_WATCH_ENABLED:
        print("\n[INFO] OneDrive auto-upload is DISABLED")
        return
    
    if not ONEDRIVE_WATCH_FOLDER:
        print("\n[WARNING] OneDrive watch folder not configured")
        return
    
    if not os.path.exists(ONEDRIVE_WATCH_FOLDER):
        print(f"\n[WARNING] OneDrive watch folder does not exist: {ONEDRIVE_WATCH_FOLDER}")
        return
    
    print(f"\n[OneDrive Auto-Upload] Starting watcher...")
    print(f"   Watching: {ONEDRIVE_WATCH_FOLDER}")
    print(f"   Processed: {ONEDRIVE_PROCESSED_FOLDER}")
    print(f"   Drop resume files (.pdf, .doc, .docx, .txt) into the watch folder")
    print(f"   They will be automatically processed and added to the website!\n")
    
    event_handler = OneDriveResumeHandler()
    observer = Observer()
    observer.schedule(event_handler, ONEDRIVE_WATCH_FOLDER, recursive=False)
    observer.start()
    
    return observer


if __name__ == '__main__':
    # Print all registered routes for debugging
    print("\n=== Registered Routes ===")
    for rule in app.url_map.iter_rules():
        print(f"{rule.endpoint:30s} {str(rule.methods):30s} {rule}")
    print("========================\n")
    
    # Start OneDrive watcher in a separate thread
    onedrive_observer = start_onedrive_watcher()
    
    try:
        app.run(debug=True, port=5000, use_reloader=False)
    finally:
        if onedrive_observer:
            onedrive_observer.stop()
            onedrive_observer.join()
