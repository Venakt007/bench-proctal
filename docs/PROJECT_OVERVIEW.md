# Deltacubes Recruitment Portal - Project Overview

## 🎯 Project Vision

The Deltacubes Recruitment Portal is a modern, AI-powered recruitment management system designed to streamline the hiring process for both recruiters and job seekers. It combines intelligent candidate matching with comprehensive resume parsing to create an efficient, user-friendly recruitment platform.

## 🏗️ Technical Architecture

### Frontend (React)
- **Framework**: React 18 with functional components and hooks
- **Routing**: React Router for single-page application navigation
- **Styling**: CSS modules with responsive design
- **State Management**: React hooks (useState, useEffect, useCallback)
- **API Communication**: Fetch API with proxy configuration

### Backend (Flask)
- **Framework**: Flask with RESTful API design
- **AI/ML**: Scikit-learn for TF-IDF vectorization and cosine similarity
- **File Processing**: PyPDF2, python-docx for resume parsing
- **Data Storage**: JSON file-based database (scalable to SQL)
- **File Handling**: Secure upload with type validation

### Key Features

#### 🤖 AI-Powered Matching
- **Algorithm**: Multi-factor scoring system
  - Skills matching (70% weight)
  - Experience level (20% weight)
  - Technology domain (10% weight)
- **Text Analysis**: TF-IDF vectorization for semantic matching
- **Rating System**: 0-5 star ratings for easy evaluation

#### 📄 Resume Parsing
- **File Support**: PDF, DOC, DOCX, TXT formats
- **Data Extraction**: 
  - Contact information (email, phone)
  - Skills (500+ technical skills database)
  - Experience estimation
  - Education and certifications
- **Text Processing**: Advanced regex patterns for accurate extraction

#### 👥 Candidate Management
- **CRUD Operations**: Create, read, update, delete candidates
- **Search & Filter**: By skills, experience, location, availability
- **File Management**: Resume and ID proof uploads
- **LinkedIn Integration**: Direct professional networking

## 📊 Data Flow

```
Job Seeker Application
        ↓
Frontend Form Validation
        ↓
API Request to Backend
        ↓
Resume Parsing & Analysis
        ↓
Data Storage (JSON)
        ↓
Recruiter Dashboard
        ↓
AI Matching Algorithm
        ↓
Ranked Results Display
```

## 🔧 Development Workflow

### Local Development
1. **Setup**: Run `scripts/setup.sh` (Linux/Mac) or `scripts/setup.bat` (Windows)
2. **Backend**: `cd backend && python app.py`
3. **Frontend**: `npm start`
4. **Access**: http://localhost:3000

### Production Build
1. **Build**: `./build-production.sh`
2. **Deploy**: Follow `HOSTINGER_DEPLOYMENT_GUIDE.md`
3. **Verify**: Use `DEPLOYMENT_CHECKLIST.md`

### CI/CD Pipeline
- **GitHub Actions**: Automated testing and deployment
- **Quality Gates**: Linting, testing, security scanning
- **Deployment**: Automated staging and production deployment

## 📈 Scalability Considerations

### Current Limitations
- **Database**: JSON file-based (suitable for 1000+ candidates)
- **Concurrent Users**: 50-100 in development mode
- **File Storage**: Local filesystem

### Scaling Path
1. **Database Migration**: PostgreSQL or MySQL
2. **File Storage**: AWS S3 or Google Cloud Storage
3. **Caching**: Redis for improved performance
4. **Load Balancing**: Multiple Flask instances
5. **CDN**: Static asset delivery optimization

## 🔒 Security Implementation

### Current Security Features
- **Input Validation**: All form inputs sanitized
- **File Upload Security**: Type and size restrictions
- **CORS Configuration**: Proper cross-origin handling
- **Environment Variables**: Sensitive data protection

### Production Security Recommendations
- **Authentication**: Implement proper user management
- **HTTPS**: SSL/TLS certificates
- **Rate Limiting**: API endpoint protection
- **Audit Logging**: Track user actions
- **Database Encryption**: Encrypt sensitive data

## 🧪 Testing Strategy

### Manual Testing
- **Frontend**: User interface and navigation
- **Backend**: API endpoints and data processing
- **Integration**: End-to-end user workflows

### Automated Testing (Planned)
- **Unit Tests**: Individual component testing
- **Integration Tests**: API endpoint testing
- **E2E Tests**: Complete user journey testing

## 📚 Documentation Structure

```
docs/
├── PROJECT_OVERVIEW.md          # This file
├── API_DOCUMENTATION.md         # API endpoints and usage
├── DEPLOYMENT_GUIDE.md          # Production deployment
├── DEVELOPMENT_GUIDE.md         # Local development setup
└── TROUBLESHOOTING.md           # Common issues and solutions
```

## 🎯 Future Roadmap

### Version 2.0
- [ ] PostgreSQL database integration
- [ ] Advanced analytics dashboard
- [ ] Email notifications
- [ ] Bulk candidate import/export
- [ ] Interview scheduling

### Version 3.0
- [ ] Machine learning improvements
- [ ] Video interview integration
- [ ] Mobile application
- [ ] Multi-language support
- [ ] Advanced reporting

## 🤝 Contributing

### Development Standards
- **Code Style**: ESLint for JavaScript, PEP 8 for Python
- **Git Workflow**: Feature branches with pull requests
- **Documentation**: Update docs for new features
- **Testing**: Add tests for new functionality

### Getting Started
1. Fork the repository
2. Read `CONTRIBUTING.md`
3. Set up development environment
4. Create feature branch
5. Submit pull request

## 📞 Support

### Resources
- **Documentation**: Comprehensive guides in `/docs`
- **Issues**: GitHub issue tracker
- **Discussions**: GitHub Discussions for questions

### Contact
- **Email**: support@deltacubes.com
- **GitHub**: Create issues for bugs and features
- **Community**: Join our discussions

---

**Built with ❤️ for the recruitment community**

*Empowering recruiters with AI-driven candidate matching*