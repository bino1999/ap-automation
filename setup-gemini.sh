#!/bin/bash

# ============================================
# Gemini API Setup Script
# ============================================
# This script helps you set up the Gemini API for AP Automation
# 
# Usage: bash setup-gemini.sh

echo "🚀 AP Automation - Gemini API Setup"
echo "===================================="
echo ""

# Check if .env exists
if [ ! -f "backend/.env" ]; then
    echo "❌ backend/.env not found!"
    echo "Please make sure you're in the ap-automation directory"
    exit 1
fi

# Ask user for Gemini API key
echo "📝 Enter your Gemini API key (from https://aistudio.google.com/app/apikey):"
read -p "> " GEMINI_KEY

if [ -z "$GEMINI_KEY" ]; then
    echo "❌ API key cannot be empty!"
    exit 1
fi

# Update .env file
echo ""
echo "📝 Updating .env file..."
sed -i '' "s/GEMINI_API_KEY=.*/GEMINI_API_KEY=$GEMINI_KEY/" backend/.env

# Check if update was successful
if grep -q "GEMINI_API_KEY=$GEMINI_KEY" backend/.env; then
    echo "✅ .env file updated successfully"
else
    echo "⚠️  Could not verify .env update. Please manually add:"
    echo "   GEMINI_API_KEY=$GEMINI_KEY"
fi

echo ""
echo "📦 Installing dependencies..."
cd backend
pip install -r requirements.txt --quiet
if [ $? -eq 0 ]; then
    echo "✅ Dependencies installed"
else
    echo "❌ Failed to install dependencies"
    exit 1
fi

echo ""
echo "✨ Setup complete!"
echo ""
echo "Next steps:"
echo "1. cd backend"
echo "2. uvicorn main:app --reload"
echo "3. Go to http://localhost:3000 → Dashboard"
echo "4. Try 'Generate Test Data' to verify setup"
echo ""
echo "Or run these commands:"
echo "  cd backend && uvicorn main:app --reload"
