# 🚀 GitHub Setup Instructions

## Step 1: Create GitHub Repository

1. Go to [GitHub.com](https://github.com) and login
2. Click **"New repository"** (green button)
3. Repository settings:
   - **Name**: `deltacubes-recruitment-portal`
   - **Description**: `AI-powered recruitment management system with intelligent candidate matching`
   - **Visibility**: Public (recommended)
   - **Don't initialize** (we have existing code)

## Step 2: Update Repository URLs

After creating the repository, update these files with your GitHub username:

**In `package.json`**, replace `YOUR_USERNAME` with your actual GitHub username:
```json
"url": "https://github.com/YOUR_USERNAME/deltacubes-recruitment-portal.git"
```

## Step 3: Push to GitHub

```bash
# Add your GitHub repository as remote (replace YOUR_USERNAME)
git remote add origin https://github.com/YOUR_USERNAME/deltacubes-recruitment-portal.git

# Push to GitHub
git branch -M main
git push -u origin main
```

## Step 4: Enable GitHub Features

In your GitHub repository settings:
- ✅ Enable **Issues** for bug tracking
- ✅ Enable **Discussions** for community questions  
- ✅ Enable **Projects** for project management
- ✅ Enable **Wiki** for additional documentation

## Step 5: Configure GitHub Pages (Optional)

For a live demo:
1. Go to **Settings** → **Pages**
2. **Source**: Deploy from a branch
3. **Branch**: `gh-pages` (will be created automatically)
4. Update `package.json` homepage to your GitHub Pages URL

Your repository is now ready for collaboration! 🎉