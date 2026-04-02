# AP Automation Backend

A FastAPI-based backend for the AP (Accounts Payable) Automation System that handles document extraction, data enrichment, and vendor/account code assignment using Claude AI.

## Project Structure

```
backend/
├── config.py                 # Configuration and settings
├── main.py                   # FastAPI app entry point
├── schemas.py               # Pydantic models
├── models/
│   └── database.py          # SQLAlchemy models and ORM
├── routers/
│   ├── documents.py         # PDF upload & document endpoints
│   ├── records.py           # Extracted records CRUD & approval
│   ├── vendors.py           # Vendor master management
│   ├── accounts.py          # Account code management
│   ├── audit.py             # Audit log endpoints
│   └── auth.py              # User authentication
├── services/
│   ├── extraction.py        # Claude API extraction logic
│   ├── enrichment.py        # Vendor & account mapping engine
│   └── export.py            # CSV/Excel export
├── prompts/
│   └── extraction_prompt.py # Claude API system prompt
├── uploads/                 # PDF storage (created at runtime)
└── migrations/              # Alembic migration files
```

## Setup Instructions

### 1. Prerequisites

- Python 3.9+
- PostgreSQL 12+
- Claude API key (from Anthropic)

### 2. Environment Setup

```bash
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Environment Configuration

Create a `.env` file in the backend directory:

```bash
cp .env.example .env
```

Edit `.env` with your actual values:

```env
# Database
DATABASE_URL=postgresql://username:password@localhost:5432/ap_automation_db

# Claude API
CLAUDE_API_KEY=sk-proj-xxxxxxxxxxxxx
CLAUDE_MODEL=claude-sonnet-4

# Security
SECRET_KEY=your-super-secret-key-change-in-production
ALGORITHM=HS256

# CORS
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:8000

# PDF Processing
PDF_DPI=150
PDF_MAX_PAGES=100
```

### 4. Database Setup

Create PostgreSQL database:

```sql
CREATE DATABASE ap_automation_db;
```

The database tables will be created automatically on first run.

### 5. Run the Server

```bash
# On macOS/Linux
python main.py

# Or use uvicorn directly
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`

API Documentation: `http://localhost:8000/docs` (Swagger UI)

## Environment Variables

### Required Variables

| Variable | Description | Example |
|----------|-------------|---------|
| `DATABASE_URL` | PostgreSQL connection string | `postgresql://user:pass@localhost/db` |
| `CLAUDE_API_KEY` | Anthropic Claude API key | `sk-proj-xxx` |
| `SECRET_KEY` | Secret key for JWT tokens | Any random string |

### Optional Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `ENVIRONMENT` | development | Environment (development/production) |
| `DEBUG` | true | Enable debug mode |
| `CLAUDE_MODEL` | claude-sonnet-4 | Claude model version |
| `PDF_DPI` | 150 | PDF image resolution |
| `PDF_MAX_PAGES` | 100 | Maximum pages per PDF |
| `ALLOWED_ORIGINS` | localhost:3000,8000 | CORS allowed origins |

## API Endpoints Overview

### Documents
- `POST /api/documents/upload` - Upload PDF files
- `GET /api/documents` - List documents
- `GET /api/documents/{id}` - Get document details
- `DELETE /api/documents/{id}` - Delete document
- `POST /api/documents/{id}/reprocess` - Re-extract document

### Records
- `GET /api/records` - List extracted records
- `GET /api/records/{id}` - Get single record
- `PATCH /api/records/{id}` - Edit record
- `POST /api/records/{id}/approve` - Approve record
- `POST /api/records/approve-all` - Bulk approve
- `GET /api/records/export/data` - Export records

### Vendors
- `GET /api/vendors` - List vendors
- `GET /api/vendors/{code}` - Get vendor
- `POST /api/vendors` - Create vendor
- `PUT /api/vendors/{code}` - Update vendor
- `DELETE /api/vendors/{code}` - Delete vendor

### Accounts
- `GET /api/accounts` - List account codes
- `GET /api/accounts/{code}` - Get account
- `POST /api/accounts` - Create account
- `PUT /api/accounts/{code}` - Update account

### Audit
- `GET /api/audit` - List audit logs
- `GET /api/audit/documents/{id}` - Document audit trail
- `GET /api/audit/records/{id}` - Record audit trail

### Auth
- `POST /api/auth/register` - Register user
- `POST /api/auth/login` - Login user
- `GET /api/auth/me` - Get current user

## Development

### Running Tests

```bash
pytest
```

### Code Formatting

```bash
black .
```

### Linting

```bash
flake8 .
```

## Database Migrations (Alembic)

```bash
# Initialize Alembic (one-time)
alembic init migrations

# Create migration
alembic revision --autogenerate -m "Description"

# Apply migrations
alembic upgrade head

# Downgrade
alembic downgrade -1
```

## Key Features

✅ PDF upload and processing  
✅ Claude AI extraction  
✅ 3-tier vendor matching  
✅ 6-level account code assignment  
✅ Confidence scoring  
✅ Audit trail logging  
✅ CSV/Excel export  
✅ User authentication  
✅ Role-based access control  

## Troubleshooting

### Database Connection Error
- Verify PostgreSQL is running
- Check DATABASE_URL in .env
- Ensure database exists

### Claude API Error
- Verify CLAUDE_API_KEY is correct
- Check Anthropic account status
- Verify model name matches available models

### PDF Processing Error
- Check file is valid PDF
- Ensure PDF is not corrupted
- Verify PDF size < 50MB

## License

Confidential - MCT Vision Sdn Bhd
