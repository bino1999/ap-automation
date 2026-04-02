#!/bin/bash

# AP Automation Backend Setup Script
# This script sets up the backend environment quickly

set -e  # Exit on error

echo "=================================="
echo "AP Automation Backend Setup"
echo "=================================="
echo ""

# Check Python version
echo "Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.9 or higher."
    exit 1
fi

PYTHON_VERSION=$(python3 --version | awk '{print $2}')
echo "✓ Python version: $PYTHON_VERSION"
echo ""

# Check PostgreSQL
echo "Checking PostgreSQL installation..."
if ! command -v psql &> /dev/null; then
    echo "⚠️  PostgreSQL client not found (psql)"
    echo "   Backend will still work if database is accessible"
else
    echo "✓ PostgreSQL client found"
fi
echo ""

# Navigate to backend directory
cd "$(dirname "$0")/backend" || exit 1
echo "Working directory: $(pwd)"
echo ""

# Create virtual environment
echo "Creating virtual environment..."
if [ -d "venv" ]; then
    echo "Virtual environment already exists."
    read -p "Remove and recreate? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        rm -rf venv
        python3 -m venv venv
    fi
else
    python3 -m venv venv
fi
echo "✓ Virtual environment ready"
echo ""

# Activate virtual environment
echo "Activating virtual environment..."
if [ -f "venv/bin/activate" ]; then
    source venv/bin/activate
    echo "✓ Virtual environment activated"
else
    echo "❌ Failed to activate virtual environment"
    exit 1
fi
echo ""

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip setuptools wheel > /dev/null 2>&1
echo "✓ pip upgraded"
echo ""

# Install dependencies
echo "Installing dependencies from requirements.txt..."
if [ -f "requirements.txt" ]; then
    pip install -r requirements.txt
    echo "✓ Dependencies installed"
else
    echo "❌ requirements.txt not found"
    exit 1
fi
echo ""

# Check for .env file
echo "Checking .env file..."
if [ -f ".env" ]; then
    echo "⚠️  .env file already exists"
    read -p "Overwrite with template? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        cp .env.example .env
        echo "✓ .env updated from template"
    fi
else
    if [ -f ".env.example" ]; then
        cp .env.example .env
        echo "✓ .env created from template"
    else
        echo "❌ .env.example not found"
        exit 1
    fi
fi
echo ""

# Edit .env instructions
echo "Next steps:"
echo "1. Edit the .env file with your configuration:"
echo "   nano .env  (or use your preferred editor)"
echo ""
echo "2. Required settings to update:"
echo "   - DATABASE_URL: Your PostgreSQL connection string"
echo "   - CLAUDE_API_KEY: Your Anthropic Claude API key"
echo "   - SECRET_KEY: Generate with: openssl rand -hex 32"
echo ""

# Offer to open editor
read -p "Open .env in editor now? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    # Try to open with common editors
    if command -v nano &> /dev/null; then
        nano .env
    elif command -v vim &> /dev/null; then
        vim .env
    elif command -v code &> /dev/null; then
        code .env
    else
        echo "No editor found. Edit .env manually."
    fi
fi
echo ""

# Verify .env configuration
echo "Verifying .env configuration..."
if grep -q "sk-proj-" .env 2>/dev/null; then
    echo "⚠️  CLAUDE_API_KEY appears to be set"
else
    echo "⚠️  CLAUDE_API_KEY not set (will need to configure)"
fi

if grep -q "postgresql://" .env 2>/dev/null; then
    echo "⚠️  DATABASE_URL appears to be set"
else
    echo "⚠️  DATABASE_URL not set (will need to configure)"
fi
echo ""

# Database creation helper
echo "Database setup helper..."
read -p "Create PostgreSQL database now? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "Enter PostgreSQL connection details:"
    read -p "Enter PostgreSQL host [localhost]: " PG_HOST
    PG_HOST=${PG_HOST:-localhost}
    
    read -p "Enter PostgreSQL user [postgres]: " PG_USER
    PG_USER=${PG_USER:-postgres}
    
    read -sp "Enter PostgreSQL password: " PG_PASSWORD
    echo
    
    DB_NAME="ap_automation_db"
    
    echo "Creating database: $DB_NAME"
    PGPASSWORD="$PG_PASSWORD" psql -h "$PG_HOST" -U "$PG_USER" -c "CREATE DATABASE $DB_NAME;" 2>/dev/null || echo "Database may already exist"
    echo "✓ Database setup complete (or already exists)"
fi
echo ""

# Test imports
echo "Testing Python imports..."
if python3 -c "import fastapi; import sqlalchemy; import anthropic" 2>/dev/null; then
    echo "✓ All required packages imported successfully"
else
    echo "❌ Some packages failed to import"
    exit 1
fi
echo ""

# Final instructions
echo "=================================="
echo "✓ Setup Complete!"
echo "=================================="
echo ""
echo "To start the development server, run:"
echo ""
echo "  source venv/bin/activate  (if not already activated)"
echo "  python main.py"
echo ""
echo "Or with uvicorn directly:"
echo "  uvicorn main:app --reload --host 0.0.0.0 --port 8000"
echo ""
echo "API will be available at: http://localhost:8000"
echo "API Documentation: http://localhost:8000/docs"
echo ""
echo "Next: Edit .env with your configuration and start the server"
echo ""
