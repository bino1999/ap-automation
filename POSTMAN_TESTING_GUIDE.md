# Postman Testing Guide - AP Automation API

This guide explains how to test the AP Automation backend API using Postman.

## Prerequisites

1. **Postman** installed (download from https://www.postman.com/downloads/)
2. **Backend API running** on `http://localhost:8000`
3. **PostgreSQL running** with the database initialized
4. **Valid .env file** with all required credentials

## Setup Steps

### 1. Import Collection

Create a new collection in Postman:
- Name: `AP Automation API`
- Description: `Testing endpoints for AP Automation System`

### 2. Set Up Environment Variables in Postman

Create a new environment in Postman named `Local Development`:

```
BASEURL = http://localhost:8000
API_KEY = (Leave empty for now, will be set after login)
CURRENT_DOCUMENT_ID = (Will be set after upload)
CURRENT_RECORD_ID = (Will be set after extraction)
```

## Testing Workflow

### Phase 1: Authentication

#### 1.1 Register User
```
POST /api/auth/register

Body (JSON):
{
  "name": "John Doe",
  "email": "john@example.com",
  "password": "SecurePassword123",
  "role": "reviewer"
}

Expected Response: 200 OK
{
  "id": 1,
  "name": "John Doe",
  "email": "john@example.com",
  "role": "reviewer",
  "active": true,
  "created_at": "2024-03-31T..."
}
```

#### 1.2 Login User
```
POST /api/auth/login

Params:
- email: john@example.com
- password: SecurePassword123

Expected Response: 200 OK
{
  "id": 1,
  "email": "john@example.com",
  "name": "John Doe",
  "role": "reviewer",
  "access_token": "token_1",
  "token_type": "bearer"
}

// Save the access_token value to Postman environment variable: {{API_KEY}}
```

#### 1.3 Get Current User
```
GET /api/auth/me

Headers:
- Authorization: Bearer {{API_KEY}}

Expected Response: 200 OK
```

### Phase 2: Vendor & Account Code Setup

#### 2.1 Add Vendors to Master
```
POST /api/vendors

Body (JSON):
{
  "vendor_code": "VTLO10010005",
  "vendor_name": "BAUSCH & LOMB (MALAYSIA) SDN BHD",
  "creditor_type": "TRADE",
  "aliases": ["B&L", "BAUSCH LOMB"]
}

Repeat for all vendors from the PRD vendor list
```

#### 2.2 Add Account Codes
```
POST /api/accounts

Body (JSON):
{
  "account_code": "6010/000",
  "account_description": "PURCHASES - HQ",
  "account_type": "PURCHASES"
}

Repeat for all account codes from the PRD
```

#### 2.3 List Vendors
```
GET /api/vendors?limit=50

Expected Response: 200 OK with list of vendors
```

#### 2.4 List Account Codes
```
GET /api/accounts?limit=100

Expected Response: 200 OK with list of accounts
```

### Phase 3: Document Upload & Extraction

#### 3.1 Upload PDF Document
```
POST /api/documents/upload

Body: Form-data
- files: [Select your PDF file]

Example: sample_invoice.pdf

Expected Response: 200 OK
[
  {
    "id": 1,
    "filename": "sample_invoice.pdf",
    "outlet_code": "F5063",
    "status": "uploaded",
    "total_pages": 3,
    "upload_date": "2024-03-31T...",
    "created_at": "2024-03-31T..."
  }
]

// Save the document ID to Postman: {{CURRENT_DOCUMENT_ID}} = 1
```

#### 3.2 Check Document Status (Poll Until Ready)
```
GET /api/documents/{{CURRENT_DOCUMENT_ID}}

Expected progression:
1. status: "uploading"
2. status: "extracting"
3. status: "enriching"
4. status: "ready"

In 'ready' status:
{
  "id": 1,
  "filename": "sample_invoice.pdf",
  "outlet_code": "F5063",
  "status": "ready",
  "total_pages": 3,
  "total_records": 45,           // Total extracted transactions
  "approved_records": 0,
  "error_message": null
}
```

#### 3.3 List All Documents
```
GET /api/documents?skip=0&limit=10

Expected Response: 200 OK with list of documents
```

### Phase 4: Review & Edit Records

#### 4.1 List Extracted Records for Document
```
GET /api/records?document_id={{CURRENT_DOCUMENT_ID}}&limit=50

Expected Response: 200 OK
[
  {
    "id": 1,
    "document_id": 1,
    "page_number": 1,
    "vendor_name": "BAUSCH & LOMB (MALAYSIA) SDN BHD",
    "vendor_code": "VTLO10010005",
    "account_code": "6011/000",
    "account_description": "PURCHASES - OTHER SUPPLIES",
    "invoice_number": "INV-2024-001",
    "date": "31/03/2024",
    "debit": 5000.00,
    "credit": null,
    "total_amount": 5000.00,
    "confidence": 0.95,
    "status": "enriched",
    "extraction_remarks": null,
    "created_at": "2024-03-31T..."
  },
  ...
]

// Save a record ID: {{CURRENT_RECORD_ID}} = 1
```

#### 4.2 Get Single Record
```
GET /api/records/{{CURRENT_RECORD_ID}}

Expected Response: 200 OK (single record details)
```

#### 4.3 Filter Records by Status
```
GET /api/records?document_id={{CURRENT_DOCUMENT_ID}}&status=enriched

// Get only enriched records (not yet approved)
```

#### 4.4 Filter Low Confidence Records
```
GET /api/records?document_id={{CURRENT_DOCUMENT_ID}}&confidence_min=0.0&confidence_min=0.50

// Find records below 50% confidence for review
```

#### 4.5 Edit a Record (Inline Edit)
```
PATCH /api/records/{{CURRENT_RECORD_ID}}

Body (JSON):
{
  "vendor_code": "VTLO10010030",
  "account_code": "6025/000",
  "debit": 5250.00,
  "document_description": "Updated description"
}

Expected Response: 200 OK (updated record)
```

#### 4.6 Approve Single Record
```
POST /api/records/{{CURRENT_RECORD_ID}}/approve

Expected Response: 200 OK
{
  "message": "Record approved"
}
```

#### 4.7 Bulk Approve All Records in Document
```
POST /api/records/approve-all

Body (JSON):
{
  "document_id": {{CURRENT_DOCUMENT_ID}}
}

Expected Response: 200 OK
{
  "message": "45 records approved"
}
```

### Phase 5: Export Data

#### 5.1 Export Records as CSV
```
GET /api/records/export/data?format=csv&document_id={{CURRENT_DOCUMENT_ID}}

Expected Response:
- Status: 200 OK
- Content-Type: text/csv
- File downloaded: ap_records.csv

CSV Columns:
Company Name, Outlet Code, Document Category, Date, Vendor Code, Vendor Name,
Invoice Number, Debit, Credit, Total Amount, Account Code, Account Description,
CN Number, Description, Document Type, Confidence, Status, File Name, Page Number,
Extraction Remarks
```

#### 5.2 Export Records as Excel
```
GET /api/records/export/data?format=excel&document_id={{CURRENT_DOCUMENT_ID}}

Expected Response:
- Status: 200 OK
- Content-Type: application/vnd.openxmlformats-officedocument.spreadsheetml.sheet
- File downloaded: ap_records.xlsx
```

### Phase 6: Audit Trail

#### 6.1 List All Audit Logs
```
GET /api/audit?skip=0&limit=50

Expected Response: 200 OK with audit log entries
```

#### 6.2 Get Document Audit Trail
```
GET /api/audit/documents/{{CURRENT_DOCUMENT_ID}}

Shows all actions on the document: upload, extraction, enrichment
```

#### 6.3 Get Record Audit Trail
```
GET /api/audit/records/{{CURRENT_RECORD_ID}}

Shows all edits and approvals on the record
```

## Advanced Testing Scenarios

### Scenario 1: High-Volume Document Upload

```
POST /api/documents/upload

Body: Form-data
- files: [invoice_1.pdf, invoice_2.pdf, invoice_3.pdf, ...]

Tests: Multiple file handling, concurrent processing
```

### Scenario 2: Record Filtering & Sorting

```
GET /api/records?document_id=1&vendor_code=VTLO10010005&status=enriched&confidence_min=0.80&limit=100

Tests: Complex filtering combinations
```

### Scenario 3: Vendor Code Matching Accuracy

Test the 3-tier matching by uploading documents with:
- Exact vendor names
- Vendor name abbreviations (SDN. BHD. vs SDN BHD)
- Partial vendor names
- Misspelled names

Check if vendor_code is correctly assigned in enrichment.

### Scenario 4: Focus Point Special Rules

Upload Focus Point invoice with:
- ROYALTY FEE in description → should map to 4001/F05
- FRANCHISE FEE in description → should map to 4001/F06
- MEDKAD/PMCARE claim → should map to 4001/F01
- Regular invoice → should map to FV100001

### Scenario 5: Account Code Priority Rules

Test records with:
- PAYMENT document type → account_code should be empty
- "SINKING FUND" in description → should map to 3500/001
- "BEING CN OF" CN → should map to 3002/004 (main), 9D21/000 (admin fee)
- ROYALTY FEE description → should map to 9C13/000

## Error Testing

### Test 400 Bad Request
```
POST /api/vendors

Body (JSON):
{
  "vendor_code": "",  // Empty code
  "vendor_name": "Test",
  "creditor_type": "TRADE"
}

Expected: 400 Bad Request
```

### Test 404 Not Found
```
GET /api/documents/99999

Expected: 404 Not Found
{
  "detail": "Document not found"
}
```

### Test 409 Conflict
```
POST /api/vendors (duplicate code)

Expected: 400 Bad Request
{
  "detail": "Vendor code already exists"
}
```

## Performance Testing

### Measure Document Processing Time
```
Time the following:
1. POST /api/documents/upload (upload)
2. Poll GET /api/documents/{id} until status = "ready"
3. Total time should be < 5 minutes for 33-page PDF
```

### Measure Export Time
```
Time the following:
1. GET /api/records/export/data?format=csv
2. Time for 1000 records: should be < 10 seconds
```

### Measure Vendor Matching Accuracy
```
Upload 100 test records with various vendor names
Check if vendor_code assignment rate > 90%
```

## Postman Collection Export/Import

### To Export Collection:
1. Click collection name → "..." → "Export"
2. Choose format (JSON v2.1 recommended)
3. Save as `AP_Automation_API.postman_collection.json`

### To Import Collection:
1. Click "Import" button
2. Select `AP_Automation_API.postman_collection.json`
3. Click "Import"

## Troubleshooting

### Error: "Connection refused"
- Verify backend is running: `http://localhost:8000/health`
- Check port 8000 is not in use

### Error: "Database connection error"
- Verify PostgreSQL is running
- Check DATABASE_URL in .env
- Verify database `ap_automation_db` exists

### Error: "CLAUDE_API_KEY invalid"
- Verify API key in .env is correct
- Check Anthropic account has valid billing
- Verify model name matches available models

### Records not enriched
- Check vendor_master has entries
- Verify vendor names in database match document vendor names
- Check account_master has entries for mapped codes

### Confidence scores are all same
- Claude might be returning identical scores
- Review extraction prompt in `prompts/extraction_prompt.py`
- Ensure Claude is instructed to vary scores

## Performance Benchmarks

| Operation | Target | Actual |
|-----------|--------|--------|
| 33-page PDF extraction | < 5 min | - |
| Record enrichment (per record) | < 100ms | - |
| CSV export (1000 records) | < 10s | - |
| Vendor matching accuracy | > 90% | - |
| Account code accuracy | > 85% | - |

Fill in "Actual" column after testing.
