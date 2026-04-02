#!/bin/bash

# AP Automation - Full Stack Post-Setup Verification Script
# Run this after completing FULL_STACK_SETUP.md to verify everything is configured correctly

echo "🔍 AP Automation - System Verification"
echo "======================================"
echo ""

# Color codes
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check function
check_command() {
    if command -v $1 &> /dev/null; then
        echo -e "${GREEN}✓${NC} $2: Found"
        return 0
    else
        echo -e "${RED}✗${NC} $2: Not found"
        return 1
    fi
}

check_port_listening() {
    if nc -z localhost $1 2>/dev/null; then
        echo -e "${GREEN}✓${NC} Service on port $1: Running"
        return 0
    else
        echo -e "${RED}✗${NC} Service on port $1: Not running"
        return 1
    fi
}

# Counter for issues
ISSUES=0

echo "📦 System Requirements"
echo "---"
check_command python3 "Python 3" || ((ISSUES++))
check_command node "Node.js" || ((ISSUES++))
check_command psql "PostgreSQL Client" || ((ISSUES++))
echo ""

echo "🚀 Required Services (should be running)"
echo "---"
check_port_listening 5432 "PostgreSQL" || ((ISSUES++))
check_port_listening 8000 "Backend API" || ((ISSUES++))
check_port_listening 3000 "Frontend" || ((ISSUES++))
echo ""

echo "🗄️ Database"
echo "---"
if psql ap_automation_db -c "\dt" &> /dev/null; then
    TABLE_COUNT=$(psql ap_automation_db -c "\dtS+" | grep -c "public |")
    if [ $TABLE_COUNT -ge 10 ]; then
        echo -e "${GREEN}✓${NC} Database 'ap_automation_db': Exists with $TABLE_COUNT tables"
    else
        echo -e "${YELLOW}⚠${NC} Database exists but has only $TABLE_COUNT tables (expected 14+)"
        ((ISSUES++))
    fi
else
    echo -e "${RED}✗${NC} Database 'ap_automation_db': Not accessible"
    ((ISSUES++))
fi
echo ""

echo "🔑 Environment Files"
echo "---"
if [ -f "backend/.env" ]; then
    if grep -q "DATABASE_URL" backend/.env && grep -q "CLAUDE_API_KEY" backend/.env; then
        echo -e "${GREEN}✓${NC} Backend .env: Found with required variables"
    else
        echo -e "${YELLOW}⚠${NC} Backend .env: Missing required variables"
        ((ISSUES++))
    fi
else
    echo -e "${RED}✗${NC} Backend .env: Not found"
    ((ISSUES++))
fi

if [ -f "frontend/.env.local" ]; then
    if grep -q "NEXT_PUBLIC_API_URL" frontend/.env.local; then
        echo -e "${GREEN}✓${NC} Frontend .env.local: Found with required variables"
    else
        echo -e "${YELLOW}⚠${NC} Frontend .env.local: Missing required variables"
        ((ISSUES++))
    fi
else
    echo -e "${RED}✗${NC} Frontend .env.local: Not found"
    ((ISSUES++))
fi
echo ""

echo "📂 Project Structure"
echo "---"
[ -d "backend" ] && echo -e "${GREEN}✓${NC} backend/ directory: Found" || echo -e "${RED}✗${NC} backend/ directory: Not found"
[ -d "frontend" ] && echo -e "${GREEN}✓${NC} frontend/ directory: Found" || echo -e "${RED}✗${NC} frontend/ directory: Not found"
[ -d "backend/models" ] && echo -e "${GREEN}✓${NC} backend/models/: Found" || echo -e "${RED}✗${NC} backend/models/: Not found"
[ -d "backend/services" ] && echo -e "${GREEN}✓${NC} backend/services/: Found" || echo -e "${RED}✗${NC} backend/services/: Not found"
[ -d "backend/routers" ] && echo -e "${GREEN}✓${NC} backend/routers/: Found" || echo -e "${RED}✗${NC} backend/routers/: Not found"
[ -d "frontend/app" ] && echo -e "${GREEN}✓${NC} frontend/app/: Found" || echo -e "${RED}✗${NC} frontend/app/: Not found"
[ -d "frontend/components" ] && echo -e "${GREEN}✓${NC} frontend/components/: Found" || echo -e "${RED}✗${NC} frontend/components/: Not found"
echo ""

echo "🔗 API Health Check"
echo "---"
if curl -s http://localhost:8000/api/health | grep -q '"status":"ok"'; then
    echo -e "${GREEN}✓${NC} Backend API /health: Responding"
else
    echo -e "${YELLOW}⚠${NC} Backend API /health: Not responding (API may not be running)"
    ((ISSUES++))
fi
echo ""

echo "🌐 Frontend Health Check"
echo "---"
if curl -s http://localhost:3000 | grep -q "html" 2>/dev/null; then
    echo -e "${GREEN}✓${NC} Frontend: Responding on port 3000"
else
    echo -e "${YELLOW}⚠${NC} Frontend: Not responding (may not be running)"
    ((ISSUES++))
fi
echo ""

# Summary
echo "📊 Verification Summary"
echo "======================================"
if [ $ISSUES -eq 0 ]; then
    echo -e "${GREEN}✓ All checks passed!${NC}"
    echo ""
    echo "🎉 System is ready to use!"
    echo ""
    echo "Next steps:"
    echo "1. Open http://localhost:3000 in your browser"
    echo "2. Login or create an account"
    echo "3. Go to /upload to test PDF processing"
    echo ""
else
    echo -e "${YELLOW}⚠ $ISSUES issues found${NC}"
    echo ""
    echo "Quick fixes:"
    echo "- Ensure PostgreSQL is running: brew services start postgresql (macOS)"
    echo "- Ensure backend is running: python -m uvicorn main:app --reload"
    echo "- Ensure frontend is running: npm run dev"
    echo "- Check .env files have correct values"
    echo ""
    echo "See FULL_STACK_SETUP.md for detailed troubleshooting"
    exit 1
fi
