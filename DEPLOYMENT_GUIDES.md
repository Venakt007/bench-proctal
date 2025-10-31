# 🚀 Deployment Guides - Deltacubes Recruitment Portal

## 🐙 GitHub Repository Setup

### Repository Creation
1. **Create GitHub Repository**:
   - Name: `deltacubes-recruitment-portal`
   - Description: `AI-powered recruitment management system with intelligent candidate matching`
   - Visibility: Public (recommended)

2. **Repository Settings**:
   - ✅ Enable Issues, Projects, Wiki, Discussions
   - ✅ Protect main branch with PR reviews
   - ✅ Require status checks and up-to-date branches

### Initial Setup
```bash
# Initialize and push to GitHub
git init
git add .
git commit -m "Initial commit: Deltacubes Recruitment Portal"
git remote add origin https://github.com/yourusername/deltacubes-recruitment-portal.git
git branch -M main
git push -u origin main
```

### GitHub Features
- **GitHub Actions**: Automated CI/CD pipelines included
- **Issue Templates**: Bug reports and feature requests
- **Security Scanning**: Trivy vulnerability detection
- **Project Management**: Kanban boards and milestones

---

## 🌐 Hostinger Deployment

### Prerequisites
- ✅ Hostinger hosting account (Business/Premium plan)
- ✅ Domain configured and SSH access enabled
- ✅ Python support available

### Step 1: Build Production Version
```bash
./build-production.sh
```

### Step 2: Upload Files
1. **Frontend**: Upload `deployment/frontend/` to `public_html/`
2. **Backend**: Upload `deployment/backend/` to `public_html/api/`

### Step 3: Configure Python Environment
```bash
# SSH into server
ssh username@your-domain.com
cd public_html/api

# Install dependencies
pip3 install -r production_requirements.txt --user
```

### Step 4: Environment Configuration
Update `public_html/api/.env`:
```bash
DATA_FILE_PATH=/home/yourusername/bench-portal-data/candidates.json
UPLOAD_FOLDER_PATH=/home/yourusername/bench-portal-data/uploads
FLASK_ENV=production
FLASK_DEBUG=False
```

### Step 5: Web Server Configuration
**Main .htaccess** (in `public_html`):
```apache
RewriteEngine On
RewriteCond %{REQUEST_FILENAME} !-f
RewriteCond %{REQUEST_FILENAME} !-d
RewriteCond %{REQUEST_URI} !^/api
RewriteRule . /index.html [L]

RewriteCond %{REQUEST_URI} ^/api
RewriteRule ^api/(.*)$ /api/wsgi.py/$1 [QSA,L]
```

**API .htaccess** (in `public_html/api`):
```apache
RewriteEngine On
RewriteCond %{REQUEST_FILENAME} !-f
RewriteCond %{REQUEST_FILENAME} !-d
RewriteRule ^api/(.*)$ wsgi.py/$1 [QSA,L]
```

### Step 6: Set Permissions
```bash
chmod 644 public_html/api/.env
chmod 755 public_html/api/wsgi.py
chmod 755 public_html/api/app.py
chmod -R 755 /home/yourusername/bench-portal-data
```

### Step 7: Testing
- **Frontend**: `https://your-domain.com`
- **API Test**: `https://your-domain.com/api/test-resume`
- **Resume Parser**: `https://your-domain.com/resume-parser`

### Troubleshooting
- **500 Error**: Check error logs and file permissions
- **API Issues**: Verify .htaccess files and mod_rewrite
- **Upload Issues**: Check folder permissions and disk space
- **Python Errors**: Install missing packages with `pip3 install --user`

---

## 🔄 Development Workflow

### Branch Strategy
```
main                    # Production-ready code
├── develop            # Integration branch
├── feature/new-ui     # Feature branches
├── hotfix/bug-fix     # Urgent fixes
└── release/v1.1.0     # Release preparation
```

### Contribution Process
```bash
# Create feature branch
git checkout -b feature/amazing-feature
git add .
git commit -m "feat: add amazing feature"
git push origin feature/amazing-feature
# Create Pull Request on GitHub
```

### Release Process
```bash
git tag -a v1.0.0 -m "Release version 1.0.0"
git push origin v1.0.0
# GitHub Actions automatically builds and deploys
```

---

## 🤖 Automation Features

### GitHub Actions Included
- ✅ **CI Pipeline**: Testing and code quality checks
- ✅ **Deployment Pipeline**: Automated production deployment
- ✅ **Security Scanning**: Vulnerability detection
- ✅ **Code Quality**: ESLint and Flake8 checks

### Deployment Secrets
Configure these in GitHub repository settings:
```
API_URL=https://your-api-domain.com
DEPLOY_HOST=your-server.com
DEPLOY_USER=your-username
DEPLOY_KEY=your-ssh-private-key
HOSTINGER_HOST=your-server.com
HOSTINGER_USER=your-username
HOSTINGER_PASSWORD=your-password
```

---

## 📊 Project Management

### GitHub Projects Setup
1. Create Kanban board with columns:
   - 📋 Backlog
   - 🏗️ In Progress
   - 👀 In Review
   - ✅ Done

2. Create milestones for releases:
   - **v1.1.0**: Bug fixes and improvements
   - **v2.0.0**: Database migration and advanced features
   - **v3.0.0**: Mobile app and enterprise features

### Community Features
- **Issue Templates**: Standardized bug reports and feature requests
- **Pull Request Template**: Consistent PR format
- **Contributing Guidelines**: Clear contribution process
- **Security Policy**: Responsible disclosure process

---

## 🌟 Going Live Checklist

### Pre-Launch
- [ ] Repository created and configured
- [ ] All code pushed to GitHub
- [ ] CI/CD pipeline working
- [ ] Documentation complete
- [ ] Security settings configured

### Production Deployment
- [ ] Frontend loads correctly
- [ ] API endpoints responding
- [ ] Resume Parser login works
- [ ] File uploads functional
- [ ] AI matching operational
- [ ] SSL certificate active

### Post-Launch
- [ ] Monitor error logs for 24 hours
- [ ] Test all features thoroughly
- [ ] Set up monitoring and alerts
- [ ] Document any issues and solutions
- [ ] Community features enabled

---

**Your Deltacubes Recruitment Portal is now ready for production and community collaboration! 🎉**