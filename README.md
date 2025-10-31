# 🚀 Deltacubes Recruitment Portal

A modern, AI-powered recruitment management system built with React and Flask, featuring intelligent candidate matching and comprehensive resume parsing capabilities.

![Deltacubes Logo](public/final.png)

## ✨ Features

### 🎯 **For Job Seekers**
- **Modern Application Form** - Enhanced 11-field application process
- **Resume Upload** - Support for PDF, DOC, DOCX formats
- **ID Proof Upload** - Secure document handling
- **LinkedIn Integration** - Professional profile linking
- **Mobile Responsive** - Apply from any device

### 👨‍💼 **For Recruiters**
- **AI-Powered Matching** - Intelligent candidate-job matching with star ratings
- **Advanced Search & Filtering** - Find candidates by skills, experience, location
- **Resume Parser** - Automatic skill extraction and candidate profiling
- **Complete Candidate Management** - View, download, delete candidate profiles
- **LinkedIn Connect** - Direct professional networking
- **Horizontal Card Layout** - Clean, professional candidate display

### 🤖 **AI & Automation**
- **Comprehensive Skill Detection** - 500+ technical skills recognition
- **Experience Estimation** - Automatic years of experience calculation
- **Match Scoring** - Multi-factor scoring algorithm (skills 70%, experience 20%, technology 10%)
- **Star Rating System** - 0-5 star ratings for easy candidate evaluation
- **Text Analysis** - Advanced resume parsing with contact info extraction

## 🏗️ Architecture

```
Frontend (React)     Backend (Flask)      Database (JSON)
     ↓                      ↓                    ↓
┌─────────────┐    ┌─────────────────┐    ┌─────────────┐
│   Port 3000 │────│    Port 5000    │────│ File-based  │
│             │    │                 │    │   Storage   │
│ • Main Site │    │ • REST API      │    │             │
│ • Resume    │    │ • AI Matching   │    │ • candidates│
│   Parser    │    │ • File Upload   │    │   .json     │
│ • Forms     │    │ • Resume Parse  │    │ • uploads/  │
└─────────────┘    └─────────────────┘    └─────────────┘
```

## 🚀 Quick Start

### Prerequisites
- Node.js 16+ and npm
- Python 3.8+
- Git

### 1. Clone Repository
```bash
git clone https://github.com/yourusername/deltacubes-recruitment-portal.git
cd deltacubes-recruitment-portal
```

### 2. Install Dependencies
```bash
# Frontend dependencies
npm install

# Backend dependencies
cd backend
pip install -r requirements.txt
cd ..
```

### 3. Environment Setup
```bash
# Copy environment template
cp backend/.env.example backend/.env

# Update paths in backend/.env for your system
```

### 4. Start Development Servers
```bash
# Option 1: Use the startup script (Windows)
START_APPLICATION.bat

# Option 2: Manual startup
# Terminal 1 - Backend
cd backend
python app.py

# Terminal 2 - Frontend  
npm start
```

### 5. Access Application
- **Main Website**: http://localhost:3000
- **Resume Parser**: http://localhost:3000/resume-parser
- **Login**: admin / admin123

## 📁 Project Structure

```
deltacubes-recruitment-portal/
├── src/                          # React Frontend
│   ├── components/               # React Components
│   │   ├── Header.js            # Navigation
│   │   ├── Hero.js              # Landing page
│   │   ├── Services.js          # Services showcase
│   │   ├── Careers.js           # Job application form
│   │   ├── Footer.js            # Footer
│   │   └── ResumeParser.js      # AI-powered candidate management
│   ├── App.js                   # Main app with routing
│   └── index.js                 # React entry point
│
├── backend/                      # Flask API
│   ├── app.py                   # Main Flask server (1700+ lines)
│   ├── wsgi.py                  # Production WSGI entry
│   ├── requirements.txt         # Python dependencies
│   ├── .env.example            # Environment template
│   └── uploads/                 # Resume file storage
│
├── public/                       # Static assets
│   └── final.png                # Company logo
│
├── deployment/                   # Production build output
├── docs/                        # Documentation
└── scripts/                     # Utility scripts
```

## 🔧 Configuration

### Environment Variables
Create `backend/.env` with your settings:

```bash
# Database paths
DATA_FILE_PATH=./candidates.json
UPLOAD_FOLDER_PATH=./uploads

# Server settings
FLASK_DEBUG=True
FLASK_PORT=5000

# AI matching settings
TOP_MATCHES_LIMIT=50
MATCH_SCORE_THRESHOLD=0.0

# Optional: OneDrive integration
ONEDRIVE_WATCH_ENABLED=False
```

## 🧪 Testing

### Manual Testing
1. **Frontend**: Navigate through all pages and forms
2. **Backend**: Test API endpoints at http://localhost:5000/api/
3. **Integration**: Submit job applications and test resume parser

### API Endpoints
```
GET  /api/candidates              # List candidates
POST /api/candidates              # Create candidate
GET  /api/candidates/:id          # Get candidate
PUT  /api/candidates/:id          # Update candidate
DELETE /api/candidates/:id        # Delete candidate
POST /api/careers/apply           # Job application
POST /api/match-candidates        # AI matching
POST /api/upload-resume           # Resume upload
```

## 🚀 Production Deployment

### Build for Production
```bash
# Create production build
./build-production.sh

# Files will be in deployment/ folder
```

### Deployment Options

#### 1. Hostinger Hosting
Follow the comprehensive guide: `HOSTINGER_DEPLOYMENT_GUIDE.md`

#### 2. Heroku Deployment
```bash
# Install Heroku CLI and login
heroku create your-app-name
git push heroku main
```

#### 3. VPS/Cloud Server
- Upload `deployment/` folder contents
- Configure web server (Apache/Nginx)
- Set up Python WSGI
- Configure SSL certificate

## 📊 Performance & Scalability

### Current Capabilities
- **Concurrent Users**: 50-100 (development)
- **Resume Storage**: File-based (easily scalable)
- **Database**: JSON (can migrate to PostgreSQL/MySQL)
- **AI Processing**: Real-time matching for 1000+ candidates

### Scaling Options
- **Database**: Migrate to PostgreSQL/MySQL
- **File Storage**: AWS S3, Google Cloud Storage
- **Caching**: Redis for improved performance
- **Load Balancing**: Multiple Flask instances

## 🔒 Security Features

- **Input Validation**: All form inputs sanitized
- **File Upload Security**: Type and size restrictions
- **CORS Configuration**: Proper cross-origin handling
- **Environment Variables**: Sensitive data protection
- **SQL Injection Prevention**: Parameterized queries ready
- **XSS Protection**: React's built-in protection

## 🤝 Contributing

### Development Workflow
1. Fork the repository
2. Create feature branch: `git checkout -b feature/amazing-feature`
3. Commit changes: `git commit -m 'Add amazing feature'`
4. Push to branch: `git push origin feature/amazing-feature`
5. Open Pull Request

### Code Standards
- **Frontend**: ESLint configuration included
- **Backend**: PEP 8 Python style guide
- **Commits**: Conventional commit messages
- **Documentation**: Update README for new features

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support

### Documentation
- **Complete Guide**: `README_COMPLETE.md`
- **Deployment Guide**: `HOSTINGER_DEPLOYMENT_GUIDE.md`
- **Quick Reference**: `QUICK_REFERENCE.md`

### Getting Help
1. Check existing documentation
2. Search GitHub issues
3. Create new issue with detailed description
4. Contact: support@deltacubes.com

## 🎯 Roadmap

### Version 2.0 (Planned)
- [ ] PostgreSQL database integration
- [ ] Advanced analytics dashboard
- [ ] Email notifications
- [ ] Bulk candidate import/export
- [ ] Advanced search filters
- [ ] Interview scheduling
- [ ] Multi-language support

### Version 3.0 (Future)
- [ ] Machine learning improvements
- [ ] Video interview integration
- [ ] Mobile app
- [ ] Advanced reporting
- [ ] Integration with job boards
- [ ] Automated screening

## 🏆 Acknowledgments

- **React Team** - Frontend framework
- **Flask Team** - Backend framework
- **Scikit-learn** - Machine learning capabilities
- **Font Awesome** - Icons
- **Contributors** - All project contributors

---

**Built with ❤️ by Deltacubes Team**

*Transforming recruitment with AI-powered technology*