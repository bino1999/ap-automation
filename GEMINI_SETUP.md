# 🚀 Gemini API Setup Guide

## Step 1: Get Your Gemini API Key

1. Go to [Google AI Studio](https://aistudio.google.com/app/apikey)
2. Sign in with your Google account
3. Click **"Create API key"**
4. Copy the generated API key

## Step 2: Update Environment Variables

Add the Gemini API key to your `.env` file:

```bash
# Backend .env file
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-1.5-flash

# Example:
# GEMINI_API_KEY=AIzaSyD-xxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

## Step 3: Install New Dependencies

```bash
cd backend

# Remove old anthropic package (optional)
pip uninstall anthropic -y

# Install new Gemini package
pip install -r requirements.txt
```

## Step 4: Restart Backend

```bash
cd backend
uvicorn main:app --reload
```

---

## What Changed from Claude to Gemini?

| Aspect | Claude | Gemini |
|--------|--------|--------|
| **Library** | anthropic | google-generativeai |
| **API Key** | CLAUDE_API_KEY | GEMINI_API_KEY |
| **Model** | claude-sonnet-4 | gemini-1.5-flash |
| **API Method** | messages.create() | generate_content() |
| **Image Format** | Base64 string | PIL Image object |
| **Response** | message.content[0].text | response.text |

---

## Why Gemini?

✅ **Free tier available** - 15 RPM, 1M tokens/day  
✅ **Good for document extraction** - Handles images well  
✅ **Faster responses** - Flash model is optimized  
✅ **Simpler API** - Direct PIL image support  

---

## Testing the Setup

### 1. Generate Test Data First

```bash
# This will verify the system works without extraction
# Go to Dashboard → "✨ Generate Test Data"
```

### 2. Upload a Real PDF

1. Go to **Upload** page
2. Upload a PDF file
3. **Check backend console** for:
   ```
   Starting extraction for document X
   Gemini response for page Y: {...}
   Extracted Z rows from page W
   ```

### 3. Check Records Appear

If logs show successful extraction but no records appear:
- Check frontend console (F12 → Console)
- Check browser Network tab for API responses
- Verify database connection

---

## Common Issues & Fixes

### Issue: "GEMINI_API_KEY not found"

**Fix:** Add to your `.env` file and restart backend

```bash
echo "GEMINI_API_KEY=your_key_here" >> backend/.env
uvicorn main:app --reload
```

### Issue: "Invalid API key"

**Fix:** Verify the key is correct in Google AI Studio

```bash
# Test the key directly
curl -X POST "https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key=YOUR_KEY" \
  -H "Content-Type: application/json" \
  -d '{"contents":[{"parts":[{"text":"test"}]}]}'
```

### Issue: Rate Limit (429 error)

**Fix:** Free tier limits are 15 requests per minute. Upgrade to paid tier or wait.

### Issue: Still No Records After Extraction

1. Check if test data works first
2. Verify extraction logs show "Extracted X rows"
3. Check API response in Network tab (F12 → Network)
4. Check database for records using mock data summary:
   ```bash
   curl http://localhost:8000/api/mock/data-summary
   ```

---

## Gemini Model Options

| Model | Speed | Cost | Use Case |
|-------|-------|------|----------|
| **gemini-1.5-flash** | ⚡ Fast | 💰 Cheap | Document extraction (default) |
| **gemini-1.5-pro** | 🐢 Slower | 💸 Expensive | Complex analysis |
| **gemini-2.0-flash** | ⚡⚡ Fastest | 💰 Cheapest | Simple tasks |

Current setting: `GEMINI_MODEL=gemini-1.5-flash` (recommended)

---

## Verification Checklist

- [ ] GEMINI_API_KEY added to .env
- [ ] Backend restarted after .env changes
- [ ] `pip install -r requirements.txt` run (installs google-generativeai)
- [ ] Test data generates successfully
- [ ] PDF upload shows extraction logs
- [ ] Records appear in database/UI

---

## Next Steps

1. **Add key to `.env`** ← Start here
2. **Install dependencies**: `pip install -r requirements.txt`
3. **Restart backend**: `uvicorn main:app --reload`
4. **Test with mock data**: Dashboard → "✨ Generate Test Data"
5. **Upload real PDF** and watch extraction logs

Ready to go! 🎉
