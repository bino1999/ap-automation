# 🧪 Test Data Generation Guide

## Quick Start - Generate Test Data

To quickly populate your system with test data and verify everything is working:

### Step 1: Start Backend & Frontend
```bash
# Terminal 1 - Backend
cd backend
uvicorn main:app --reload

# Terminal 2 - Frontend  
cd frontend
npm run dev
```

### Step 2: Generate Test Data
1. Go to **Dashboard** (http://localhost:3000/dashboard)
2. Scroll down to **"🧪 Development & Testing"** section
3. Click **"✨ Generate Test Data"**
4. Wait for success message (creates 3 documents with 15 records each)

### Step 3: Verify Display
Now you should see:
- ✅ Documents in "Recent Uploads" section
- ✅ Stats showing total documents/records
- ✅ Records in the "Review" page
- ✅ Entries in "Audit Log" page

---

## What Gets Created

When you click **"Generate Test Data"**, the system creates:

```
3 Documents:
├─ test_document_1.pdf (15 records)
├─ test_document_2.pdf (15 records)  
└─ test_document_3.pdf (15 records)

Total: 45 sample extracted records
```

Each record includes:
- Random vendor name (from 10+ vendors)
- Random invoice number
- Random amounts (debit/credit)
- Random descriptions
- Confidence scores (0.7 - 1.0)
- Various statuses (EXTRACTED, ENRICHED, APPROVED)

---

## Diagnosing Issues

### Issue: No records appear after test data generation

1. **Check Backend Logs**
   - Look for error messages
   - Verify database connection

2. **Check Frontend Console**
   - Press F12 → Console tab
   - Look for fetch/API errors

3. **Clear & Retry**
   - Click "🗑️ Clear All Data"
   - Try generating again

### Issue: Records generate but don't display in Review page

This indicates a **display bug**, not an extraction issue. Check:
- API response is correct: F12 → Network → getRecords
- Frontend state management in store
- Component rendering logic

### Issue: Dashboard shows 0 records but database has data

This indicates an **API response issue**. Check:
- Backend `getRecords` endpoint response
- Database query in records.py router
- API client mapping

---

## Clear Test Data

When done testing or want to start fresh:

1. Click **"🗑️ Clear All Data"** on Dashboard
2. Confirm the dialog
3. All test data deleted, system reset

---

## Troubleshooting the Real Extraction

After confirming test data **displays correctly**, troubleshoot real PDF extraction:

1. **Check CLAUDE_API_KEY**
   ```bash
   echo $CLAUDE_API_KEY  # Should print your key
   ```

2. **Check Backend Logs During Upload**
   - Upload a PDF file
   - Watch backend console for:
     - "Starting extraction for document X"
     - "Claude response for page Y"  
     - "Extracted Z rows from page W"
     - Any JSON parsing errors

3. **Verify PDF Content**
   - PDFs must have readable transaction tables
   - Must include: dates, amounts, references, descriptions
   - Scanned/image-only PDFs may not work

4. **Test with Simple PDF**
   - Create a PDF with just 1 transaction
   - If that extracts, issue might be with complex PDFs

---

## API Endpoints (For Advanced Testing)

```bash
# Generate test data
curl -X POST http://localhost:8000/api/mock/generate-test-data

# With parameters
curl -X POST "http://localhost:8000/api/mock/generate-test-data?num_documents=5&records_per_doc=20"

# Get data summary
curl http://localhost:8000/api/mock/data-summary

# Clear test data
curl -X DELETE http://localhost:8000/api/mock/clear-test-data
```

Response example:
```json
{
  "documents": 3,
  "records": 45,
  "audit_logs": 48
}
```

---

## Next Steps

✅ If test data displays correctly:
- Real extraction issue is likely Claude API or PDF parsing
- Check logs during PDF upload for specific errors

❌ If test data doesn't display:
- Database/API issue needs fixing first
- Debug using browser DevTools (F12)
