#!/bin/bash

# Deltacubes Recruitment Portal Setup Script
# This script sets up the development environment

set -e

echo "🚀 Setting up Deltacubes Recruitment Portal..."

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    print_error "Node.js is not installed. Please install Node.js 16+ from https://nodejs.org/"
    exit 1
fi

# Check Node.js version
NODE_VERSION=$(node --version | cut -d'v' -f2 | cut -d'.' -f1)
if [ "$NODE_VERSION" -lt 16 ]; then
    print_error "Node.js version 16+ is required. Current version: $(node --version)"
    exit 1
fi

print_status "Node.js version: $(node --version) ✓"

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    print_error "Python 3 is not installed. Please install Python 3.8+ from https://python.org/"
    exit 1
fi

# Check Python version
PYTHON_VERSION=$(python3 --version | cut -d' ' -f2 | cut -d'.' -f1-2)
print_status "Python version: $(python3 --version) ✓"

# Install frontend dependencies
print_status "Installing frontend dependencies..."
npm install

if [ $? -ne 0 ]; then
    print_error "Failed to install frontend dependencies"
    exit 1
fi

print_status "Frontend dependencies installed ✓"

# Install backend dependencies
print_status "Installing backend dependencies..."
cd backend

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    print_status "Creating Python virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Upgrade pip
pip install --upgrade pip

# Install requirements
pip install -r requirements.txt

if [ $? -ne 0 ]; then
    print_error "Failed to install backend dependencies"
    exit 1
fi

print_status "Backend dependencies installed ✓"

# Go back to root directory
cd ..

# Create environment file if it doesn't exist
if [ ! -f "backend/.env" ]; then
    print_status "Creating environment configuration..."
    cp backend/.env.example backend/.env
    print_warning "Please update backend/.env with your configuration"
fi

# Create data directories
print_status "Creating data directories..."
mkdir -p backend/uploads
mkdir -p backend/candidates

# Set permissions
chmod 755 backend/uploads
chmod 755 backend/candidates

print_status "Data directories created ✓"

# Create initial database file if it doesn't exist
if [ ! -f "backend/candidates.json" ]; then
    echo "[]" > backend/candidates.json
    print_status "Initial database file created ✓"
fi

echo ""
echo "🎉 Setup completed successfully!"
echo ""
echo "📋 Next steps:"
echo "1. Update backend/.env with your configuration"
echo "2. Start the development servers:"
echo "   - Backend: cd backend && python app.py"
echo "   - Frontend: npm start"
echo "3. Open http://localhost:3000 in your browser"
echo ""
echo "📚 Documentation:"
echo "- README.md - Complete project documentation"
echo "- QUICK_REFERENCE.md - Quick start guide"
echo "- HOSTINGER_DEPLOYMENT_GUIDE.md - Production deployment"
echo ""
echo "🆘 Need help? Check the documentation or create an issue on GitHub"