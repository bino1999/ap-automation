#!/bin/bash

# AP Automation - Frontend Setup Helper Script
# Run with: npm run setup OR bash scripts/setup.sh

echo "🚀 AP Automation Frontend Setup"
echo "================================"
echo ""

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m'

# Step 1: Create .env.local
echo "${BLUE}Step 1: Creating .env.local${NC}"
if [ -f ".env.local" ]; then
    echo "  ℹ .env.local already exists (keeping existing)"
else
    if [ -f ".env.example" ]; then
        cp .env.example .env.local
        echo "${GREEN}✓${NC} Created .env.local from .env.example"
    else
        echo "  ⚠ .env.example not found!"
        exit 1
    fi
fi
echo ""

# Step 2: Verify Node version
echo "${BLUE}Step 2: Verifying Node.js version${NC}"
NODE_VERSION=$(node -v)
echo "  Node version: $NODE_VERSION"
if [[ "$NODE_VERSION" == v1[8-9]* ]] || [[ "$NODE_VERSION" == v2[0-9]* ]]; then
    echo "${GREEN}✓${NC} Node.js version OK"
else
    echo "  ⚠ Recommended Node.js 18+ (you have $NODE_VERSION)"
fi
echo ""

# Step 3: Install dependencies
echo "${BLUE}Step 3: Installing dependencies${NC}"
if [ -d "node_modules" ]; then
    echo "  ℹ node_modules already exists"
    read -p "  Re-install dependencies? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        npm install
    fi
else
    echo "  Installing packages (this may take 1-2 minutes)..."
    npm install
fi
echo ""

# Step 4: Verify .env.local configuration
echo "${BLUE}Step 4: Verifying configuration${NC}"
if grep -q "NEXT_PUBLIC_API_URL" .env.local; then
    API_URL=$(grep "NEXT_PUBLIC_API_URL" .env.local | cut -d '=' -f 2)
    echo "  API URL: $API_URL"
    echo "${GREEN}✓${NC} Configuration found"
else
    echo "  ⚠ NEXT_PUBLIC_API_URL not configured in .env.local"
    echo "  Recommended value: http://localhost:8000/api"
    read -p "  Set API URL now? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        echo "NEXT_PUBLIC_API_URL=http://localhost:8000/api" >> .env.local
        echo "${GREEN}✓${NC} Configuration updated"
    fi
fi
echo ""

# Final message
echo "${GREEN}================================${NC}"
echo "${GREEN}✓ Frontend setup complete!${NC}"
echo "${GREEN}================================${NC}"
echo ""
echo "Next steps:"
echo "  1. Start frontend: npm run dev"
echo "  2. Open http://localhost:3000"
echo "  3. Verify backend is running on http://localhost:8000"
echo ""
echo "Available commands:"
echo "  npm run dev         - Start development server"
echo "  npm run build       - Build for production"
echo "  npm start           - Run production server"
echo "  npm run type-check  - Check TypeScript types"
echo "  npm run lint        - Check code quality"
echo "  npm run format      - Format code with Prettier"
echo ""
