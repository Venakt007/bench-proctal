#!/bin/bash
# Production build script for deployment

set -e

echo "🚀 Building Deltacubes Recruitment Portal for Production..."

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

print_status() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

# Check if npm is available
if ! command -v npm &> /dev/null; then
    echo "Error: npm is not installed"
    exit 1
fi

# Install dependencies if node_modules doesn't exist
if [ ! -d "node_modules" ]; then
    print_status "Installing dependencies..."
    npm install
fi

# Build React frontend
print_status "Building React frontend..."
npm run build

if [ $? -ne 0 ]; then
    echo "Error: Frontend build failed"
    exit 1
fi

# Create deployment package
print_status "Creating deployment package..."
rm -rf deployment
mkdir -p deployment
mkdir -p deployment/backend
mkdir -p deployment/frontend
mkdir -p deployment/docs

# Copy backend files
print_status "Copying backend files..."
cp -r backend/* deployment/backend/
cp backend/.env.production deployment/backend/.env

# Copy built frontend
print_status "Copying frontend build..."
cp -r build/* deployment/frontend/

# Copy configuration files
print_status "Copying configuration files..."
cp package.json deployment/
cp README.md deployment/
cp LICENSE deployment/
cp CONTRIBUTING.md deployment/
cp SECURITY.md deployment/
cp public_html_.htaccess deployment/public_html.htaccess

# Copy documentation
cp HOSTINGER_DEPLOYMENT_GUIDE.md deployment/docs/
cp DEPLOYMENT_CHECKLIST.md deployment/docs/
cp QUICK_REFERENCE.md deployment/docs/ 2>/dev/null || true

# Create deployment info
cat > deployment/DEPLOYMENT_INFO.txt << EOF
Deltacubes Recruitment Portal - Production Build
Generated: $(date)
Version: $(grep '"version"' package.json | cut -d'"' -f4)

Contents:
- frontend/     : Built React application
- backend/      : Flask API server
- docs/         : Documentation files
- *.htaccess    : Apache configuration files

Next Steps:
1. Upload contents to your web server
2. Follow HOSTINGER_DEPLOYMENT_GUIDE.md
3. Use DEPLOYMENT_CHECKLIST.md to verify setup

Support: https://github.com/yourusername/deltacubes-recruitment-portal
EOF

# Create archive for easy upload
if command -v tar &> /dev/null; then
    print_status "Creating deployment archive..."
    tar -czf deltacubes-recruitment-portal-production.tar.gz -C deployment .
    print_status "Archive created: deltacubes-recruitment-portal-production.tar.gz"
fi

print_status "Production build complete!"
echo ""
echo "📂 Deployment files are in the 'deployment' folder"
echo "📦 Archive: deltacubes-recruitment-portal-production.tar.gz"
echo ""
echo "📋 Next steps:"
echo "1. Upload 'deployment' folder contents to your server"
echo "2. Follow the deployment guide in deployment/docs/"
echo "3. Use the deployment checklist to verify setup"
echo ""
print_warning "Remember to update environment variables for production!"

# Make scripts executable
chmod +x deployment/backend/wsgi.py 2>/dev/null || true