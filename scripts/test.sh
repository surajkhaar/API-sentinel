#!/bin/bash
# Test script for API Sentinel
# Runs tests for backend and frontend

set -e

echo "================================================"
echo "API Sentinel Test Script"
echo "================================================"

# Color codes
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

TEST_FAILED=0

# Backend tests
echo -e "\n${YELLOW}Running backend tests...${NC}"
cd backend

if [ ! -d ".venv" ]; then
    echo -e "${RED}Virtual environment not found. Run ./scripts/build.sh first${NC}"
    exit 1
fi

source .venv/bin/activate

# Check if pytest is installed
if ! command -v pytest &> /dev/null; then
    echo "Installing pytest..."
    pip install pytest pytest-asyncio httpx
fi

# Create tests directory if it doesn't exist
if [ -d "tests" ]; then
    echo "Running pytest..."
    pytest tests/ -v || TEST_FAILED=1
    echo -e "${GREEN}✓ Backend tests completed${NC}"
else
    echo -e "${YELLOW}! No tests directory found. Skipping backend tests${NC}"
fi

cd ..

# Frontend tests
echo -e "\n${YELLOW}Running frontend tests...${NC}"
cd frontend

if [ ! -d "node_modules" ]; then
    echo "Installing npm dependencies..."
    npm install
fi

# Check if test command exists in package.json
if grep -q '"test"' package.json; then
    echo "Running npm test..."
    npm test || TEST_FAILED=1
    echo -e "${GREEN}✓ Frontend tests completed${NC}"
else
    echo -e "${YELLOW}! No test script in package.json. Skipping frontend tests${NC}"
fi

cd ..

# Summary
echo -e "\n${YELLOW}================================================${NC}"
if [ $TEST_FAILED -eq 0 ]; then
    echo -e "${GREEN}All tests passed!${NC}"
    exit 0
else
    echo -e "${RED}Some tests failed!${NC}"
    exit 1
fi
