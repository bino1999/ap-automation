# Environment Variables Guide

This document explains all environment variables needed for the AP Automation backend.

## Required Variables (Must be set)

### Database Configuration

**DATABASE_URL**
- Description: PostgreSQL connection string
- Format: `postgresql://[username]:[password]@[host]:[port]/[database_name]`
- Example: `postgresql://postgres:mypassword@localhost:5432/ap_automation_db`
- Default: None (REQUIRED)
- Notes: 
  - Create the database first in PostgreSQL
  - Ensure user has permissions to create tables
  - Use localhost or 127.0.0.1 for local development

### Claude AI Configuration

**CLAUDE_API_KEY**
- Description: Anthropic's Claude API key
- Format: `sk-proj-xxxxxxxxxxxxxxxxxxxxxxxx`
- Example: `sk-proj-xxxXXXxxxXXXxxxXXXxxxXXX`
- Default: None (REQUIRED)
- Notes:
  - Get from: https://console.anthropic.com/
  - Keep secret (never commit to git)
  - Ensure account has sufficient credits

**CLAUDE_MODEL**
- Description: Claude model version to use
- Options: `claude-sonnet-4`, `claude-3-opus`, `claude-3-sonnet`, etc.
- Default: `claude-sonnet-4`
- Notes: Newer models may have better accuracy but higher costs

### Security

**SECRET_KEY**
- Description: Secret key for JWT token generation
- Format: Any random string (minimum 32 characters recommended)
- Example: `your-secret-key-change-in-production-12345`
- Default: None (REQUIRED)
- Notes:
  - Use `openssl rand -hex 32` to generate in terminal
  - MUST change in production
  - Keep secret (never commit to git)

## Optional Variables (Have defaults)

### Application Settings

**ENVIRONMENT**
- Description: Application environment
- Options: `development`, `staging`, `production`
- Default: `development`
- Notes: Affects logging level and error verbosity

**DEBUG**
- Description: Enable debug mode
- Options: `true`, `false`
- Default: `true`
- Notes: Set to `false` in production

**API_TITLE**
- Description: API title (shown in docs)
- Default: `AP Automation API`

**API_VERSION**
- Description: API version
- Default: `1.0.0`

### PDF Processing

**UPLOAD_FOLDER**
- Description: Directory to store uploaded PDFs
- Default: `uploads`
- Notes: Created automatically if doesn't exist

**MAX_UPLOAD_SIZE**
- Description: Maximum file size in bytes
- Default: `50000000` (50 MB)
- Notes: Adjust based on your storage

**PDF_DPI**
- Description: Resolution for PDF to image conversion
- Default: `150`
- Options: 100-300 (higher = better quality, slower processing)

**PDF_MAX_PAGES**
- Description: Maximum pages allowed per PDF
- Default: `100`
- Notes: Prevents abuse, adjust based on typical document size

**ALLOWED_EXTENSIONS**
- Description: Allowed file extensions
- Default: `pdf`
- Notes: Currently only PDF is supported

### Application Behavior

**OUTLET_CODE_PATTERN**
- Description: Regex pattern for outlet codes
- Default: `F\d{4}` (matches F5063, F5080, etc.)
- Notes: Adjust if your outlet codes follow different pattern

**BATCH_PROCESSING_SIZE**
- Description: Number of records to process per batch
- Default: `5`
- Notes: Adjust for performance tuning

**CONFIDENCE_THRESHOLD_LOW**
- Description: Low confidence threshold
- Default: `0.50`
- Range: 0.0-1.0
- Notes: Scores below this are highlighted for review

**CONFIDENCE_THRESHOLD_MEDIUM**
- Description: Medium confidence threshold
- Default: `0.75`
- Range: 0.0-1.0

**CONFIDENCE_THRESHOLD_HIGH**
- Description: High confidence threshold
- Default: `0.90`
- Range: 0.0-1.0

### API & CORS

**ALGORITHM**
- Description: Algorithm for JWT token signing
- Default: `HS256`
- Options: HS256, RS256, etc.

**ACCESS_TOKEN_EXPIRE_MINUTES**
- Description: JWT token expiration time in minutes
- Default: `30`
- Notes: Adjust based on security requirements

**ALLOWED_ORIGINS**
- Description: Comma-separated list of CORS allowed origins
- Default: `http://localhost:3000,http://localhost:8000`
- Format: `http://localhost:3000,http://example.com,https://api.example.com`
- Notes: Add your frontend URL here

### Email Configuration (Optional)

**SMTP_SERVER**
- Description: SMTP server for sending emails
- Default: `smtp.gmail.com`
- Example: `smtp.gmail.com`, `mail.company.com`
- Notes: Optional, for future notifications

**SMTP_PORT**
- Description: SMTP server port
- Default: `587`
- Notes: 587 = Secure (TLS), 465 = SSL

**SMTP_USER**
- Description: SMTP username/email
- Example: `notifications@company.com`
- Notes: Optional

**SMTP_PASSWORD**
- Description: SMTP password/app password
- Notes: For Gmail, use App Password (not regular password)

## Example .env Files

### Local Development
```env
# Local PostgreSQL
DATABASE_URL=postgresql://postgres:password@localhost:5432/ap_automation_db

# Claude API (Get from https://console.anthropic.com/)
CLAUDE_API_KEY=sk-proj-xxxXXXxxxXXXxxxXXXxxxXXX
CLAUDE_MODEL=claude-sonnet-4

# FastAPI
ENVIRONMENT=development
DEBUG=true
API_TITLE=AP Automation API
API_VERSION=1.0.0

# Security (Change this!)
SECRET_KEY=dev-secret-key-change-in-production-12345
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# CORS
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:8000

# PDF Processing
UPLOAD_FOLDER=uploads
MAX_UPLOAD_SIZE=50000000
PDF_DPI=150
PDF_MAX_PAGES=100
ALLOWED_EXTENSIONS=pdf

# Application Settings
OUTLET_CODE_PATTERN=F\d{4}
BATCH_PROCESSING_SIZE=5
CONFIDENCE_THRESHOLD_LOW=0.50
CONFIDENCE_THRESHOLD_MEDIUM=0.75
CONFIDENCE_THRESHOLD_HIGH=0.90
```

### Staging
```env
DATABASE_URL=postgresql://user:pass@staging-db.company.com:5432/ap_automation_staging

CLAUDE_API_KEY=sk-proj-xxxXXXxxxXXXxxxXXXxxxXXX
CLAUDE_MODEL=claude-sonnet-4

ENVIRONMENT=staging
DEBUG=false

SECRET_KEY=staging-secret-key-change-in-production-xxxxx
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60

ALLOWED_ORIGINS=https://staging-api.company.com,https://staging-app.company.com

UPLOAD_FOLDER=/var/uploads
MAX_UPLOAD_SIZE=100000000
PDF_DPI=150
PDF_MAX_PAGES=100

SMTP_SERVER=mail.company.com
SMTP_PORT=587
SMTP_USER=notifications@company.com
SMTP_PASSWORD=app-password
```

### Production
```env
DATABASE_URL=postgresql://user:securepass@prod-db.company.com:5432/ap_automation_prod

CLAUDE_API_KEY=sk-proj-xxxXXXxxxXXXxxxXXXxxxXXX
CLAUDE_MODEL=claude-sonnet-4

ENVIRONMENT=production
DEBUG=false

SECRET_KEY=production-secret-key-very-secure-xxxxxxxxxxxxx
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60

ALLOWED_ORIGINS=https://api.company.com,https://app.company.com

UPLOAD_FOLDER=/mnt/storage/uploads
MAX_UPLOAD_SIZE=100000000
PDF_DPI=100
PDF_MAX_PAGES=100

SMTP_SERVER=mail.company.com
SMTP_PORT=587
SMTP_USER=notifications@company.com
SMTP_PASSWORD=secure-app-password
```

## How to Generate SECRET_KEY

On Linux/macOS:
```bash
openssl rand -hex 32
# Output: a1b2c3d4e5f6a1b2c3d4e5f6a1b2c3d4e5f6a1b2c3d4e5f6a1b2c3d4e5f6
```

On Windows (using Python):
```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

## How to Get Claude API Key

1. Go to https://console.anthropic.com/
2. Sign up or log in
3. Navigate to "API Keys"
4. Click "Create Key"
5. Copy the key (starts with `sk-proj-`)
6. Add to your .env file

**IMPORTANT**: 
- Treat API key like a password
- Never commit to git
- Rotate periodically in production
- Set usage limits in Anthropic console

## Environment Variables Validation

The application will fail to start if:
- `DATABASE_URL` is not set or invalid
- `CLAUDE_API_KEY` is not set or invalid
- `SECRET_KEY` is not set
- `ALLOWED_ORIGINS` is empty or misconfigured

Check logs for detailed error messages.

## Troubleshooting

### "ModuleNotFoundError: No module named 'config'"
- Ensure you're running from `backend/` directory
- Check PYTHONPATH includes current directory

### "psycopg2.OperationalError: could not connect to server"
- Verify `DATABASE_URL` is correct
- Ensure PostgreSQL is running
- Check credentials are correct

### "anthropic.AuthenticationError: Invalid API Key"
- Verify `CLAUDE_API_KEY` is correct
- Ensure API key hasn't expired
- Check Anthropic account has credits

### CORS error in browser
- Verify `ALLOWED_ORIGINS` includes your frontend URL
- Restart backend after changing .env
- Check URL format (include http:// or https://)

## Security Checklist

- [ ] Changed `SECRET_KEY` from example
- [ ] Changed `CLAUDE_API_KEY` to actual key
- [ ] `.env` is in .gitignore (not committed)
- [ ] Database credentials are strong
- [ ] `DEBUG=false` in production
- [ ] `ALLOWED_ORIGINS` restricted to your domains
- [ ] Used secure SMTP password (app password for Gmail)
- [ ] Rotating API keys regularly
- [ ] Monitoring API costs in Anthropic console
