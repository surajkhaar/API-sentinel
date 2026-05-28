#!/bin/bash
# Lint script for API Sentinel
# Checks code quality for both backend and frontend

set -e

echo "================================================"
echo "API Sentinel Lint Script"
echo "================================================"

# Color codes
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

LINT_FAILED=0

# Backend linting
echo -e "\n${YELLOW}Linting backend...${NC}"
cd backend

if [ ! -d ".venv" ]; then
    echo -e "${RED}Virtual environment not found. Run ./scripts/build.sh first${NC}"
    exit 1
fi

source .venv/bin/activate

# Check if flake8 is installed
if ! command -v flake8 &> /dev/null; then
    echo "Installing flake8..."
    pip install flake8
fi

echo "Running flake8..."
flake8 app --max-line-length=120 --exclude=__pycache__ || LINT_FAILED=1

if [ $LINT_FAILED -eq 0 ]; then
    echo -e "${GREEN}✓ Backend lint passed${NC}"
else
    echo -e "${RED}✗ Backend lint found issues${NC}"
fi

cd ..

# Frontend linting
echo -e "\n${YELLOW}Linting frontend...${NC}"
cd frontend

if [ ! -d "node_modules" ]; then
    echo "Installing npm dependencies..."
    npm install
fi

echo "Running ESLint..."
npm run lint || LINT_FAILED=1

if [ $LINT_FAILED -eq 0 ]; then
    echo -e "${GREEN}✓ Frontend lint passed${NC}"
else
    echo -e "${RED}✗ Frontend lint found issues${NC}"
fi

cd ..

# Summary
echo -e "\n${YELLOW}================================================${NC}"
if [ $LINT_FAILED -eq 0 ]; then
    echo -e "${GREEN}Lint check passed!${NC}"
    exit 0
else
    echo -e "${RED}Lint check found issues!${NC}"
    exit 1
fi
