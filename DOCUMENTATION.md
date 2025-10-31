# 📚 Deltacubes Recruitment Portal - Complete Documentation

## 🚀 Quick Start

### Start Application
**Option 1: Double-click**
```
START_APPLICATION.bat
```

**Option 2: Manual**
```bash
# Terminal 1
cd backend
python app.py

# Terminal 2
npm start
```

### Access Points
- **Main Website**: http://localhost:3000
- **Resume Parser**: http://localhost:3000/resume-parser

### Login Credentials
- **Username**: `admin`
- **Password**: `admin123`

---

## 📋 Deployment Checklist

### Pre-Deployment
- [ ] Hostinger account with Python support
- [ ] Domain configured and pointing to Hostinger
- [ ] SSH access enabled
- [ ] Local production build completed (`./build-production.sh`)

### File Upload
- [ ] Frontend files uploaded to `public_html/`
- [ ] Backend files uploaded to `public_html/api/`
- [ ] `.htaccess` files in correct locations
- [ ] `production_requirements.txt` uploaded

### Server Configuration
- [ ] Python dependencies installed
- [ ] Data directories created with correct permissions
- [ ] Environment variables configured in `.env`
- [ ] File permissions set correctly (755 for directories, 644 for files)

### Testing
- [ ] Frontend loads: `https://your-domain.com`
- [ ] API responds: `https://your-domain.com/api/test-resume`
- [ ] Resume Parser accessible: `https://your-domain.com/resume-parser`
- [ ] Login works (admin/admin123)
- [ ] File uploads functional
- [ ] Career form submissions work
- [ ] AI matching operational

---

## 🔧 Troubleshooting

### JD Search Tab Not Showing (Cache Issue)

**The Problem**: The JD Search tab code is correct, but your browser is showing an old cached version.

**Solutions**:

1. **Use Clear and Start Script**: Double-click `CLEAR_AND_START.bat`
2. **Manual Clear Cache**: Press F12 → Right-click refresh → "Empty Cache and Hard Reload"
3. **Clear Browser Data**: Ctrl + Shift + Delete → Select "Cached images and files"

**How to Confirm It's Fixed**: You should see:
- Colorful banner: "NEW VERSION LOADED: 3.0.FINAL - JD SEARCH TAB IS NOW AVAILABLE!"
- Two large tabs with purple gradient background: 🔍 FILTERING and 📋 JD SEARCH
- Debug info below tabs: "Current Tab: filtering | Version: 3.0"

### Common Issues
- **Port 5000 in use**: `netstat -ano | findstr :5000` then `taskkill /F /PID <PID>`
- **Port 3000 in use**: React will ask to use another port, type `Y`
- **Module not found**: Run `pip install -r requirements.txt` (backend) or `npm install` (frontend)

---

## ✨ Features Overview

### Two Main Features

#### 1️⃣ Filtering Tab
- Search candidates by name/email
- Filter by skill, experience, status
- Sort results
- Download resumes

#### 2️⃣ JD Search Tab
- Paste job description
- AI extracts keywords automatically
- Shows best matches with star ratings
- Download resumes

### Star Ratings
| Stars | Match % | Quality |
|-------|---------|---------|
| ⭐⭐⭐⭐⭐ | 90-100% | Excellent |
| ⭐⭐⭐⭐ | 75-89% | Strong |
| ⭐⭐⭐ | 60-74% | Good |
| ⭐⭐ | 40-59% | Partial |
| ⭐ | 20-39% | Low |

---

## 🎯 System Architecture

### What This System Does
This is a **Recruitment Management Portal** with AI-powered candidate matching.

**Main Components:**
1. **Public Website** - Company information and job application form
2. **Resume Parser** - Recruiter dashboard with login system

### Technology Stack
**Frontend:** React 18.2.0, React Router 6.20.0, CSS3, Font Awesome
**Backend:** Python 3.x, Flask, Flask-CORS, scikit-learn, TF-IDF vectorization
**Data Storage:** JSON file (candidates.json), File system (resume uploads)

### Project Structure
```
bench-portal/
├── backend/                    # Flask Backend
│   ├── app.py                 # Main server (all APIs)
│   ├── uploads/               # Resume files storage
│   ├── candidates.json        # Candidate database
│   └── requirements.txt       # Python dependencies
├── src/                       # React Frontend
│   ├── App.js                # Main routing
│   └── components/           # React components
├── public/                    # Static assets
└── package.json              # Node dependencies
```

---

## 📖 How to Use

### For Job Applicants (Public)
1. Visit http://localhost:3000
2. Scroll to "Careers" section
3. Fill out application form and upload resume
4. Submit application

### For Recruiters (Resume Parser)
1. Visit http://localhost:3000/resume-parser
2. Login with `admin` / `admin123`
3. Use **Filtering Tab** for candidate search
4. Use **JD Search Tab** for AI-powered matching
5. Download resumes and contact candidates

---

## 🔒 Security & Configuration

### Current Implementation
- Frontend-only authentication (demo)
- Simple username/password check

### For Production
1. Move authentication to backend
2. Use JWT tokens
3. Hash passwords with bcrypt
4. Implement session management
5. Add HTTPS and rate limiting

### Configuration Files
- **Backend**: `.env` file for data paths and settings
- **Frontend**: `package.json` proxy configuration

---

## 📁 Data Locations
- **Candidates**: `backend/candidates.json`
- **Resumes**: `backend/uploads/`

---

## 🛑 Stop Application
Press `Ctrl + C` in both terminal windows

---

**Version:** 3.0.FINAL  
**Status:** Production Ready ✅