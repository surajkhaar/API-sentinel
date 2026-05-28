#!/bin/bash
# Docker build script for API Sentinel
# Builds Docker images for backend and frontend

set -e

echo "================================================"
echo "API Sentinel Docker Build Script"
echo "================================================"

# Color codes
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo -e "${RED}ERROR: Docker is not installed${NC}"
    exit 1
fi

echo -e "${GREEN}✓ Docker installed${NC}"

# Get version (from package.json or hardcode)
VERSION="${1:-1.0.0}"
REGISTRY="${2:-}"

if [ -z "$REGISTRY" ]; then
    IMAGE_PREFIX=""
else
    IMAGE_PREFIX="${REGISTRY}/"
fi

echo -e "\n${YELLOW}Building Docker images...${NC}"
echo "Version: $VERSION"
echo "Registry: ${REGISTRY:-local}"

# Build backend
echo -e "\n${YELLOW}Building backend image...${NC}"
docker build \
    -t "${IMAGE_PREFIX}api-sentinel-backend:${VERSION}" \
    -t "${IMAGE_PREFIX}api-sentinel-backend:latest" \
    -f backend/Dockerfile \
    ./backend

echo -e "${GREEN}✓ Backend image built${NC}"

# Build frontend (optional)
echo -e "\n${YELLOW}Building frontend image...${NC}"
docker build \
    -t "${IMAGE_PREFIX}api-sentinel-frontend:${VERSION}" \
    -t "${IMAGE_PREFIX}api-sentinel-frontend:latest" \
    -f frontend/Dockerfile \
    ./frontend

echo -e "${GREEN}✓ Frontend image built${NC}"

# Summary
echo -e "\n${GREEN}================================================${NC}"
echo -e "${GREEN}Docker build successful!${NC}"
echo -e "${GREEN}================================================${NC}"
echo ""
echo "Images built:"
echo "- ${IMAGE_PREFIX}api-sentinel-backend:${VERSION}"
echo "- ${IMAGE_PREFIX}api-sentinel-backend:latest"
echo "- ${IMAGE_PREFIX}api-sentinel-frontend:${VERSION}"
echo "- ${IMAGE_PREFIX}api-sentinel-frontend:latest"
echo ""
echo "Next steps:"
echo "1. Test locally: docker-compose up"
echo "2. Push to registry: docker push ${IMAGE_PREFIX}api-sentinel-backend:${VERSION}"
echo ""
