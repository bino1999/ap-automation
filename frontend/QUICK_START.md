# Frontend Quick Start Guide

Get the AP Automation frontend running in 5 minutes!

## Prerequisites

- Node.js 18+ ([download](https://nodejs.org/))
- npm 9+ (comes with Node.js)
- Backend API running on `http://localhost:8000` (see backend README)

## Quick Start

### 1. Install Dependencies
```bash
cd frontend
npm install
```

### 2. Configure Environment
```bash
# Copy template
cp .env.example .env.local

# Verify backend URL (should be http://localhost:8000/api)
cat .env.local
```

### 3. Start Development Server
```bash
npm run dev
```

### 4. Open in Browser
- Navigate to `http://localhost:3000`
- Login with demo credentials:
  - Email: `test@example.com`
  - Password: `password`

## Platform-Specific Setup

### macOS / Linux

```bash
# 1. Navigate to project
cd /path/to/ap-automation/frontend

# 2. Install dependencies
npm install

# 3. Setup environment
cp .env.example .env.local

# 4. Start development
npm run dev

# 5. In new terminal, verify backend
curl http://localhost:8000/api/health
```

### Windows

```powershell
# 1. Navigate to project
cd C:\path\to\ap-automation\frontend

# 2. Install dependencies
npm install

# 3. Setup environment
Copy-Item .env.example .env.local

# 4. Start development
npm run dev

# 5. Verify backend
Invoke-WebRequest http://localhost:8000/api/health
```

## Available Commands

```bash
npm run dev          # Start development server (with hot reload)
npm run build        # Build for production
npm start            # Run production server
npm run type-check   # TypeScript validation
npm run lint         # ESLint code quality
npm run format       # Prettier code formatting
npm run clean        # Clear build artifacts
```

## Full Development Workflow

### Terminal 1: Start Backend
```bash
cd backend
source venv/bin/activate  # or `venv\Scripts\activate` on Windows
python -m uvicorn main:app --reload --port 8000
# Backend now running on http://localhost:8000
```

### Terminal 2: Start Frontend
```bash
cd frontend
npm run dev
# Frontend now running on http://localhost:3000
```

### Terminal 3: (Optional) Monitor Logs
```bash
# Watch TypeScript compilation
npm run type-check -- --watch
```

## Typical Usage Flow

1. **Login** (http://localhost:3000)
   - Use demo credentials or create account
   - Token automatically stored in browser

2. **Dashboard** (http://localhost:3000/dashboard)
   - View statistics
   - See recent uploads
   - Quick navigation

3. **Upload** (http://localhost:3000/upload)
   - Drag & drop PDF files
   - Wait for extraction
   - See progress bar

4. **Review** (http://localhost:3000/review)
   - Check extracted records
   - Edit vendor/account codes
   - Approve records
   - Export as CSV

5. **Mapping** (http://localhost:3000/mapping)
   - Manage vendor master
   - Manage account master
   - Configure rules

6. **Audit** (http://localhost:3000/audit)
   - View change history
   - Filter by action/entity

## Troubleshooting

### Issue: "Cannot find module"
```bash
# Solution: Reinstall dependencies
rm -rf node_modules package-lock.json
npm install
```

### Issue: "Port 3000 in use"
```bash
# macOS/Linux: Find and kill process
lsof -i :3000
kill -9 <PID>

# Windows: Find and kill process
netstat -ano | findstr :3000
taskkill /PID <PID> /F

# Or use different port
npm run dev -- -p 3001
```

### Issue: "Backend connection refused"
```bash
# 1. Verify backend is running
curl http://localhost:8000/api/health

# 2. Check .env.local has correct URL
cat .env.local | grep NEXT_PUBLIC_API_URL

# 3. Check browser console for CORS errors
# - Make sure backend has CORS enabled
# - Restart backend if needed
```

### Issue: "Module not found: @components"
```bash
# Solution: TypeScript path aliases issue
# Run TypeScript compiler to generate .d.ts files
npm run type-check

# Then restart dev server
npm run dev
```

### Issue: Blank page after login
```bash
# 1. Open browser console (F12)
# 2. Check for JavaScript errors
# 3. Verify token in localStorage: 
#    console.log(localStorage.getItem('access_token'))
# 4. Check API response via Network tab
# 5. Restart dev server
```

## Environment Variables

Create `.env.local` with:

```bash
# API Configuration (Required)
NEXT_PUBLIC_API_URL=http://localhost:8000/api

# App Display (Optional)
APP_NAME=AP Automation
APP_VERSION=1.0.0
```

**Note**: Variables prefixed with `NEXT_PUBLIC_` are accessible in browser. Never include sensitive data in these!

## Next Steps

- ✅ Frontend running locally
- ✅ Connected to backend API
- ✅ Can upload and process PDFs
- 📖 Read [README.md](README.md) for detailed documentation
- 📖 Read [../backend/README.md](../backend/README.md) for backend details
- 🧪 TODO: Add test suite with Jest
- 🚀 TODO: Prepare for production deployment

## Testing the Full System

```bash
# 1. Terminal 1: Start Backend
cd backend
python -m uvicorn main:app --reload

# 2. Terminal 2: Start Frontend  
cd frontend
npm run dev

# 3. Test workflow
# - Login at http://localhost:3000
# - Go to /upload
# - Upload sample PDF
# - Go to /review
# - See extracted records
# - Approve records
# - Export as CSV

# 4. Check API directly (optional)
curl -H "Authorization: Bearer <token>" \
  http://localhost:8000/api/documents
```

## Performance Tips

- Close unused browser tabs (reduces memory)
- Use Chrome DevTools to profile slow pages
- Check Network tab for slow API calls
- Use `npm run type-check` to catch errors before running

## Next Learning Steps

1. Review component code in `components/`
2. Check API service in `services/api.ts`
3. Explore state management in `store/index.ts`
4. Read Tailwind docs: https://tailwindcss.com
5. Read Next.js docs: https://nextjs.org

## Need Help?

- **Frontend not loading**: Check browser console (F12) for errors
- **API errors**: Check backend logs in Terminal 1
- **Types not recognized**: Run `npm run type-check`
- **Build fails**: Try `rm -rf .next node_modules && npm install && npm run build`

---

**You're all set!** 🚀 The AP Automation frontend is ready for development.
