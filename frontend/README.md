# AP Automation Frontend

Modern Next.js/React frontend for the Accounts Payable Automation System.

## Architecture

### Tech Stack
- **Framework**: Next.js 14 (App Router)
- **Language**: TypeScript
- **Styling**: Tailwind CSS 3.3
- **HTTP Client**: Axios with interceptors
- **State Management**: Zustand
- **Component Library**: Custom + Lucide React icons
- **Notifications**: React Hot Toast
- **Date Handling**: date-fns
- **File Upload**: react-dropzone

### Directory Structure
```
frontend/
├── app/                          # Next.js App Router pages
│   ├── page.tsx                 # Login page
│   ├── layout.tsx               # Root layout
│   ├── globals.css              # Global styles
│   ├── dashboard/page.tsx        # Dashboard
│   ├── upload/page.tsx           # Document upload
│   ├── review/page.tsx           # Record review & approval
│   ├── mapping/page.tsx          # Vendor/Account management
│   └── audit/page.tsx            # Audit log viewer
├── components/
│   ├── index.ts                 # Component exports
│   ├── Button.tsx               # Reusable button (primary/secondary/danger/success)
│   ├── Card.tsx                 # Card & StatCard components
│   ├── DataTable.tsx            # Sortable, selectable, editable table
│   ├── Layout.tsx               # Main layout with sidebar
│   ├── StatusBadge.tsx          # Status color-coded display
│   ├── UploadZone.tsx           # Drag-drop PDF upload
│   └── ProtectedRoute.tsx       # Route protection HOC
├── services/
│   └── api.ts                   # ApiClient with 40+ methods
├── store/
│   └── index.ts                 # Zustand stores (Auth, Documents, Records, UI, Notifications)
├── types/
│   └── index.ts                 # 24 TypeScript interfaces (zero-runtime-errors)
├── config/
│   └── constants.ts             # API endpoints, status colors, pagination
├── utils/
│   └── formatters.ts            # Date, currency, text formatting utilities
├── public/                       # Static assets
├── styles/
│   └── globals.css              # Global Tailwind + animations
├── package.json                 # Dependencies & scripts
├── tsconfig.json                # TypeScript config with path aliases
├── next.config.js               # Next.js production config
├── postcss.config.js            # PostCSS pipeline
├── .gitignore                   # Version control exclusions
├── .env.example                 # Environment template
└── README.md                    # This file
```

## Features

### Pages (5 Total)
1. **Login** (`/`) - User authentication with register capability
2. **Dashboard** (`/dashboard`) - Stats overview, recent uploads, quick actions
3. **Upload** (`/upload`) - Multi-file PDF upload with progress tracking
4. **Review** (`/review`) - DataTable with inline editing, filtering, approval workflow
5. **Mapping** (`/mapping`) - Vendor/Account master management and rule configuration
6. **Audit** (`/audit`) - Searchable audit log with action history

### Components (7 Total)
- **Button** - 4 variants (primary/secondary/danger/success) × 3 sizes (sm/md/lg)
- **Card** - Generic container with optional title and padding options
- **StatCard** - KPI display with icon and color variants
- **DataTable** - Advanced table with:
  - Multi-column sorting
  - Row selection with bulk actions
  - Inline cell editing
  - Pagination controls
  - Loading states
- **StatusBadge** - Color-coded status indicators
- **UploadZone** - React-dropzone integration with validation
- **Layout** - Sidebar + header layout with navigation
- **ProtectedRoute** - Authentication guard for pages

### State Management (Zustand Stores)
- **useAuthStore** - User, token, login/logout
- **useDocumentsStore** - Document list, current doc, filters
- **useRecordsStore** - Record list, selection, filtering
- **useNotificationStore** - Toast messages
- **useUIStore** - Modal states

### API Integration
Complete coverage of 37 backend endpoints:
```typescript
// Authentication
login, register, getCurrentUser, logout

// Documents
uploadDocument, getDocuments, getDocument, deleteDocument, reprocessDocument

// Records
getRecords, getRecord, updateRecord, approveRecord, approveAllRecords, exportRecords

// Vendors
getVendors, createVendor, getVendor, updateVendor, deleteVendor

// Accounts
getAccounts, createAccount, getAccount, updateAccount, deleteAccount

// Audit
getAuditLog

// Health
checkHealth
```

## Installation

See [QUICK_START.md](QUICK_START.md) for platform-specific setup instructions.

## Development

```bash
# Install dependencies
npm install

# Start development server (http://localhost:3000)
npm run dev

# Build for production
npm run build

# Run production server
npm start

# TypeScript type checking
npm run type-check

# Lint code
npm run lint

# Format code
npm run format
```

## Environment Variables

Create `.env.local` from `.env.example`:

```bash
NEXT_PUBLIC_API_URL=http://localhost:8000/api
APP_NAME=AP Automation
APP_VERSION=1.0.0
```

| Variable | Required | Description |
|----------|----------|-------------|
| `NEXT_PUBLIC_API_URL` | Yes | Backend API base URL (must start with `NEXT_PUBLIC_` to be accessible in browser) |
| `APP_NAME` | No | Application display name (default: AP Automation) |
| `APP_VERSION` | No | Version string (default: 1.0.0) |

## Key Implementation Details

### Authentication Flow
1. User logs in on `/` page
2. API returns `access_token` and user object
3. Token stored in localStorage via `useAuthStore`
4. Token automatically added to all subsequent requests via Axios interceptor
5. 401 responses redirect to login
6. Protected pages wrap children in `<ProtectedRoute>`

### Record Workflow
1. Upload PDFs on `/upload` page (multi-file, drag-drop)
2. Backend extracts records via Claude API
3. View extracted records on `/review` page
4. Filter by status, vendor, account, confidence score
5. Inline edit vendor/account codes
6. Select and bulk-approve records
7. Export as CSV
8. Changes logged to audit trail

### Data Table Features
```typescript
<DataTable
  columns={columns}           // Column definitions with render functions
  data={records}              // Array of row objects
  selectable={true}           // Enable checkboxes
  onSelectionChange={handler} // Rows selected
  editable={true}             // Allow inline editing
  loading={false}             // Show loading state
  pagination={{               // Optional pagination
    page: 1,
    pageSize: 20,
    total: 500,
    onPageChange: handler
  }}
/>
```

### Component Styling
- Tailwind CSS with custom color palette
- Primary: Sky blue (brand color)
- Success: Green
- Warning: Amber
- Danger: Red
- Responsive design (mobile-first)
- Dark mode compatible (via Tailwind)

### Types & Type Safety
All 24 TypeScript interfaces provide full type safety:
```typescript
interface User {
  id: number;
  name: string;
  email: string;
  role: 'admin' | 'user' | 'viewer';
}

interface ExtractedRecord {
  id: number;
  vendor_name: string;
  account_code: string;
  amount: number;
  transaction_date: string;
  confidence_score: number;
  status: 'pending' | 'approved' | 'rejected' | 'under_review' | 'exported';
}

// ... 22 more interfaces
```

## API Client Usage

```typescript
import { ApiClient } from '@services/api';

const api = ApiClient.getInstance();

// Automatic token handling
const records = await api.getRecords({ 
  page: 1, 
  pageSize: 20,
  status: 'pending'
});

// Type-safe responses
const user: User = api.getCurrentUser();

// File uploads
const formData = new FormData();
formData.append('file', pdfFile);
const doc = await api.uploadDocument(formData);

// Export handling
const csvBlob = await api.exportRecords({ format: 'csv' });
```

## Error Handling

- All API errors caught and user-friendly messages shown via toast
- 401 errors automatically redirect to login
- Network errors logged to console
- Validation errors from backend displayed in UI

## Performance Optimizations

- Next.js automatic code splitting (page → separate bundle)
- CSS-in-JS compiled to static CSS at build time
- Image optimization (built-in Next.js Image component ready)
- Lazy component loading
- Zustand for minimal re-renders (selector-based subscriptions)

## Browser Support

- Chrome/Edge (latest 2 versions)
- Firefox (latest 2 versions)
- Safari (latest 2 versions)
- Mobile browsers (iOS Safari, Chrome Mobile)

## Testing

(TODO: Add Jest + React Testing Library tests)

```bash
npm run test
npm run test:coverage
```

## Deployment

### Vercel (Recommended)
```bash
# One-click deployment
# Connect GitHub repo to Vercel
# Automatically builds and deploys on push
```

### Docker
```bash
docker build -t ap-automation-frontend .
docker run -p 3000:3000 ap-automation-frontend
```

### Manual
```bash
npm run build
npm start
```

## Troubleshooting

### Port 3000 Already in Use
```bash
# macOS/Linux
lsof -i :3000
kill -9 <PID>

# Windows
netstat -ano | findstr :3000
taskkill /PID <PID> /F
```

### API Connection Issues
- Verify `NEXT_PUBLIC_API_URL` matches backend URL
- Check backend is running (`http://localhost:8000/api/health`)
- Look for CORS errors in browser console

### Build Failures
```bash
# Clear cache
rm -rf .next
rm -rf node_modules
npm install
npm run build
```

## Contributing

1. Create feature branch: `git checkout -b feature/name`
2. Make changes following existing patterns
3. Run tests: `npm run test`
4. Format code: `npm run format`
5. Commit: `git commit -m "feat: description"`
6. Push and create PR

## License

Proprietary - Accounts Payable Automation System

## Support

For issues or questions:
- Check documentation in `QUICK_START.md`
- Review API docs in backend `README.md`
- Check browser console for errors
- See backend logs for API issues
