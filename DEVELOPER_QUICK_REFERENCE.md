# AP Automation - Developer Quick Reference

## Quick Links

### 🚀 Getting Started
- Ready to start? → [FULL_STACK_SETUP.md](FULL_STACK_SETUP.md) (20 minutes)
- Quick reference? → [README.md](README.md)
- Current on status? → [PROJECT_COMPLETION_SUMMARY.md](PROJECT_COMPLETION_SUMMARY.md)

### 🛠️ Backend
- Setup guide → [backend/QUICK_START.md](backend/QUICK_START.md)
- Full docs → [backend/README.md](backend/README.md)
- API reference → [backend/POSTMAN_TESTING_GUIDE.md](backend/POSTMAN_TESTING_GUIDE.md)
- Environment → [backend/ENV_VARIABLES_GUIDE.md](backend/ENV_VARIABLES_GUIDE.md)

### 🎨 Frontend
- Setup guide → [frontend/QUICK_START.md](frontend/QUICK_START.md)
- Full docs → [frontend/README.md](frontend/README.md)
- Components → [frontend/components/](frontend/components/)
- Pages → [frontend/app/](frontend/app/)

---

## Common Commands

### Backend
```bash
cd backend

# Activate environment
source venv/bin/activate  # macOS/Linux
venv\Scripts\activate     # Windows

# Install dependencies
pip install -r requirements.txt

# Create database tables
python -c "from models.database import Base, engine; Base.metadata.create_all(bind=engine)"

# Start development server
python -m uvicorn main:app --reload --port 8000

# Run with specific environment
DEBUG=true python -m uvicorn main:app --reload
```

### Frontend
```bash
cd frontend

# Install dependencies
npm install

# Development server (http://localhost:3000)
npm run dev

# Production build
npm run build

# Run production server
npm start

# Type checking
npm run type-check

# Code quality check
npm run lint

# Format code
npm run format
```

### Database
```bash
# Connect to database
psql ap_automation_db

# List all tables
psql ap_automation_db -c "\dt"

# Get table info
psql ap_automation_db -c "\d+ extracted_records"

# Get row count
psql ap_automation_db -c "SELECT COUNT(*) FROM extracted_records;"
```

---

## API Endpoints Reference

### Authentication
```
POST   /api/auth/login              - Login user
POST   /api/auth/register           - Create account
GET    /api/auth/me                 - Get current user
POST   /api/auth/logout             - Logout
```

### Documents
```
POST   /api/documents/upload        - Upload PDF files
GET    /api/documents               - List documents [paginated]
GET    /api/documents/{id}          - Get document details
DELETE /api/documents/{id}          - Delete document
POST   /api/documents/{id}/reprocess - Reprocess extraction
```

### Records
```
GET    /api/records                 - List records [filters: status, vendor, account, confidence]
GET    /api/records/{id}            - Get record details
PATCH  /api/records/{id}            - Update record (edit vendor/account)
POST   /api/records/{id}/approve    - Approve single record
POST   /api/records/approve-all     - Bulk approve records
GET    /api/records/export          - Export as CSV/Excel [?format=csv|excel]
```

### Vendors
```
GET    /api/vendors                 - List vendors
POST   /api/vendors                 - Create vendor
GET    /api/vendors/{id}            - Get vendor
PATCH  /api/vendors/{id}            - Update vendor
DELETE /api/vendors/{id}            - Delete vendor
```

### Accounts
```
GET    /api/accounts                - List accounts
POST   /api/accounts                - Create account
GET    /api/accounts/{id}           - Get account
PATCH  /api/accounts/{id}           - Update account
DELETE /api/accounts/{id}           - Delete account
```

### Audit
```
GET    /api/audit                   - Get audit logs [filters: action, entity_type]
```

### Health
```
GET    /api/health                  - Check API health
```

---

## Frontend Pages Reference

### Login Page `/`
- Create account or login
- JWT token stored in localStorage
- Redirects to /dashboard on success

### Dashboard `/dashboard`
- **Stats Cards**: Total docs, processed, total records, approved, avg confidence
- **Quick Actions**: Links to upload, review, mapping, audit
- **Recent Uploads**: Last 5 uploaded documents with record count

### Upload `/upload`
- Drag-drop PDF upload
- Max 5 files, 50MB total
- Shows upload progress per file
- Auto-triggers extraction on backend

### Review `/review`
- DataTable with all extracted records
- **Columns**: Vendor, Account Code, Amount, Date, Confidence, Status
- **Filters**: Status, Min Confidence, Vendor, Account
- **Actions**: 
  - Click row to edit
  - Inline edit vendor/account
  - Bulk approve selected rows
  - Export as CSV

### Mapping `/mapping`
- **Vendors Tab**: View/add vendors
- **Accounts Tab**: View/add accounts
- **Rules Tab**: Keyword matching rules (API-only)

### Audit `/audit`
- View all system changes
- **Filters**: Action (create/update/delete), Entity Type
- **Filters**: User ID, Date range
- **Columns**: Action, Entity, User, Timestamp, Changes (JSON)

---

## Frontend Component Architecture

### Base Components
```
Button
  ├── Variants: primary | secondary | danger | success
  ├── Sizes: sm | md | lg
  └── States: disabled, loading

Card
  ├── Title (optional)
  ├── Padding: sm | md | lg
  └── StatCard (specialized for stats)

DataTable
  ├── Columns with render functions
  ├── Selectable rows with bulk actions
  ├── Inline editing
  ├── Pagination controls
  └── Loading states

Layout
  ├── Sidebar with navigation
  ├── Header with title
  └── Main content area

StatusBadge
  ├── DocumentStatus variants (6 colors)
  └── RecordStatus variants (5 colors)

UploadZone
  ├── React-dropzone integration
  ├── File validation
  └── Progress tracking
```

### Composition Example
```tsx
<Layout>
  <div className="space-y-6">
    {/* Header */}
    <h1>Review Records</h1>
    
    {/* Stats */}
    <div className="grid grid-cols-5 gap-4">
      <StatCard label="Total" value={totalRecords} />
      {/* ... */}
    </div>
    
    {/* Filters + Actions */}
    <Card>
      <select onChange={handleStatusFilter} />
      <Button onClick={handleApprove}>Approve Selected</Button>
    </Card>
    
    {/* Data Table */}
    <DataTable
      columns={columns}
      data={records}
      selectable
      onSelectionChange={setSelected}
    />
  </div>
</Layout>
```

---

## State Management (Zustand)

### Store Examples
```typescript
// useAuthStore
const { user, token, setUser, setToken, logout } = useAuthStore();

// useDocumentsStore
const { documents, filters, setDocuments, setFilters } = useDocumentsStore();

// useRecordsStore
const { records, selectedRecords, setRecords, setSelectedRecords } = useRecordsStore();

// useNotificationStore
const { show } = useNotificationStore();
show('Success!', 'success');

// useUIStore
const { openModal, closeModal } = useUIStore();
```

---

## API Client Usage

```typescript
import { ApiClient } from '@services/api';

const api = ApiClient.getInstance();

// Authentication
await api.login(email, password);
await api.register(email, password);
const user = await api.getCurrentUser();

// Documents
const docs = await api.getDocuments({ page: 1, pageSize: 20 });
await api.uploadDocument(formData);
await api.deleteDocument(id);

// Records
const records = await api.getRecords({ page: 1, pageSize: 20, status: 'pending' });
await api.updateRecord(id, { vendor_name: 'New Vendor' });
await api.approveRecord(id);
const csv = await api.exportRecords({ format: 'csv' });

// Vendors
const vendors = await api.getVendors();
await api.createVendor({ name: 'Vendor X', vendor_code: 'VX' });

// Masters
const accounts = await api.getAccounts();
const logs = await api.getAuditLog({ page: 1, pageSize: 50 });
```

---

## TypeScript Types

### Key Interfaces
```typescript
// From types/index.ts

// Authentication
interface User {
  id: number;
  name: string;
  email: string;
  role: 'admin' | 'user' | 'viewer';
}

// Documents
interface Document {
  id: number;
  file_name: string;
  status: 'uploading' | 'processing' | 'enriched' | 'approved' | 'rejected' | 'failed';
  extracted_records_count: number;
  created_at: string;
}

// Records (21 fields)
interface ExtractedRecord {
  id: number;
  vendor_name: string;
  account_code: string;
  amount: number;
  transaction_date: string;
  status: 'pending' | 'approved' | 'rejected' | 'under_review' | 'exported';
  confidence_score: number;
  // ... 15 more fields
}

// Generic API response
interface ApiResponse<T> {
  data: T | T[];
  total: number;
  page: number;
  pageSize: number;
}
```

---

## Environment Variables

### Backend (.env)
```bash
# Required
DATABASE_URL=postgresql://user:password@localhost:5432/ap_automation_db
CLAUDE_API_KEY=sk-ant-xxxxx
SECRET_KEY=your-secret-key-here

# Optional (with defaults available)
DEBUG=false
ENVIRONMENT=development
LOG_LEVEL=INFO
CORS_ORIGINS=http://localhost:3000
```

### Frontend (.env.local)
```bash
# Required
NEXT_PUBLIC_API_URL=http://localhost:8000/api

# Optional
APP_NAME=AP Automation
APP_VERSION=1.0.0
```

---

## Troubleshooting Quick Guide

| Problem | Solution |
|---------|----------|
| Backend won't start | Check DATABASE_URL and CLAUDE_API_KEY in .env |
| Frontend blank page | Check browser console (F12), verify NEXT_PUBLIC_API_URL |
| Port 8000 in use | `lsof -i :8000` then `kill -9 <PID>` |
| Port 3000 in use | `lsof -i :3000` then `kill -9 <PID>` |
| Database connection error | `psql ap_automation_db` to verify |
| Module not found | `npm install` for frontend, `pip install -r requirements.txt` for backend |
| Types not recognized | `npm run type-check` in frontend |
| 401 Unauthorized | Check token in localStorage, try logging out and back in |
| CORS error | Verify `NEXT_PUBLIC_API_URL` doesn't have trailing slash |

---

## Testing Quick Reference

### Manual API Testing (Postman)
```
1. Import collection from POSTMAN_TESTING_GUIDE.md
2. Set base URL to http://localhost:8000/api
3. Run requests in sequence:
   a. POST /auth/register or /auth/login
   b. Copy token from response
   c. Set Authorization: Bearer {token}
   d. Test document upload, records, etc.
```

### Verification Script
```bash
# Run verification
bash verify-setup.sh

# Checks:
# ✓ Python/Node/PostgreSQL installed
# ✓ Ports 5432/8000/3000 listening
# ✓ Database exists with 10+ tables
# ✓ .env files configured
# ✓ API health endpoint responds
```

---

## File Organization Tips

### Finding Code
```
Component:      frontend/components/Button.tsx
Page:          frontend/app/dashboard/page.tsx
API Service:   frontend/services/api.ts
Type:          frontend/types/index.ts
State:         frontend/store/index.ts
API Route:     backend/routers/documents.py
Database Model: backend/models/database.py
Service Logic:  backend/services/extraction.py
```

### Import Aliases (Frontend)
```typescript
// These are configured in tsconfig.json
import { Button } from '@components';
import { ApiClient } from '@services/api';
import { useAuthStore } from '@store';
import type { User } from '@types';
import { formatDate } from '@utils/formatters';
import { API_ENDPOINTS } from '@config/constants';
```

---

## Performance Tips

### Frontend
- Zustand selectors prevent re-renders
- DataTable virtualization for 1000+ rows (consider react-window)
- Image optimization with Next.js Image component
- CSS-in-JS compiled to static CSS at build time

### Backend
- Index frequently queried columns (vendor_name, account_code, status)
- Query optimization for large DateTable requests
- Pagination limits (max pageSize: 100)
- Connection pooling with SQLAlchemy

### Database
- Check query plans: `EXPLAIN ANALYZE SELECT ...`
- Monitor slow queries (log_min_duration_statement)
- Vacuum regularly: `VACUUM;`

---

## Security Checklist

✅ HTTPS in production (uncomment HTTPS redirect)  
✅ CORS configured (whitelist frontend domain)  
✅ JWT tokens (short expiry recommended)  
✅ Password hashing (bcrypt with 10 rounds)  
✅ SQL injection protection (using SQLAlchemy ORM)  
✅ XSS protection (React auto-escaping)  
✅ CSRF protection (use JWT instead of cookies)  
✅ Rate limiting (implement in production)  
✅ API key rotation (Claude API key)  
✅ Environment variables (never commit .env)

---

## Useful Links

- **FastAPI Docs**: https://fastapi.tiangolo.com/
- **Next.js Docs**: https://nextjs.org/docs
- **SQLAlchemy Docs**: https://docs.sqlalchemy.org/
- **TypeScript Handbook**: https://www.typescriptlang.org/docs/
- **Tailwind CSS**: https://tailwindcss.com/docs
- **Zustand**: https://github.com/pmndrs/zustand
- **Axios**: https://axios-http.com/docs/intro
- **Claude API**: https://console.anthropic.com/docs/

---

## Contact & Support

All documentation is in the `ap-automation/` directory:
- Questions about setup? → See `FULL_STACK_SETUP.md`
- Questions about APIs? → See `backend/POSTMAN_TESTING_GUIDE.md`
- Questions about components? → See `frontend/README.md`
- Issues? → Check troubleshooting sections above

---

**Last Updated**: January 2024  
**Version**: 1.0.0  
**Quick Ref Version**: 1.0
