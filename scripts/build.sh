#!/bin/bash
# Build script for API Sentinel
# Builds both backend and frontend for production

set -e

echo "================================================"
echo "API Sentinel Build Script"
echo "================================================"

# Color codes
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check prerequisites
echo -e "\n${YELLOW}Checking prerequisites...${NC}"

if ! command -v python3 &> /dev/null; then
    echo -e "${RED}ERROR: Python 3 is not installed${NC}"
    exit 1
fi

if ! command -v npm &> /dev/null; then
    echo -e "${RED}ERROR: npm is not installed${NC}"
    exit 1
fi

echo -e "${GREEN}✓ Python 3 installed${NC}"
echo -e "${GREEN}✓ npm installed${NC}"

# Backend build
echo -e "\n${YELLOW}Building backend...${NC}"
cd backend

# Check if venv exists
if [ ! -d ".venv" ]; then
    echo "Creating Python virtual environment..."
    python3 -m venv .venv
fi

source .venv/bin/activate

echo "Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

echo "Running Python syntax check..."
python3 -m py_compile app/*.py

echo -e "${GREEN}✓ Backend build successful${NC}"

cd ..

# Frontend build
echo -e "\n${YELLOW}Building frontend...${NC}"
cd frontend

echo "Installing npm dependencies..."
npm install

echo "Running production build..."
npm run build

echo -e "${GREEN}✓ Frontend build successful${NC}"

cd ..

# Summary
echo -e "\n${GREEN}================================================${NC}"
echo -e "${GREEN}Build Successful!${NC}"
echo -e "${GREEN}================================================${NC}"
echo ""
echo "Backend: dist ready at backend/app"
echo "Frontend: dist ready at frontend/dist"
echo ""
echo "Next steps:"
echo "1. Backend: uvicorn app.main:app --host 0.0.0.0 --port 8000"
echo "2. Frontend: npm run preview"
echo ""
