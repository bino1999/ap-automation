from google import genai
from google.genai import types
import re
import json
import os
import asyncio
from typing import List, Dict, Any, Optional
from config import settings
from prompts.extraction_prompt import get_extraction_prompt
import logging

logger = logging.getLogger(__name__)


def _parse_gemini_json(text: str) -> Any:
    """Strip markdown code fences and parse JSON from Gemini response."""
    text = text.strip()
    # Remove ```json ... ``` or ``` ... ``` wrappers
    text = re.sub(r'^```json\s*', '', text)
    text = re.sub(r'^```\s*', '', text)
    text = re.sub(r'\s*```$', '', text)
    text = text.strip()
    return json.loads(text)


class ExtractionService:
    def __init__(self):
        self.client = genai.Client(api_key=settings.GEMINI_API_KEY)

    async def extract_pdf(self, file_path: str) -> tuple[List[Dict[str, Any]], int, Optional[str]]:
        """
        Upload the PDF directly to Gemini and extract all transaction data in a single API call.

        Returns:
            Tuple of (extracted_data_list, total_pages, error_message)
        """
        # Resolve to absolute path so background tasks always find the file
        abs_path = os.path.abspath(file_path)
        if not os.path.exists(abs_path):
            return [], 0, f"File not found: {abs_path}"

        uploaded_file = None
        try:
            # ── STEP 1: Upload PDF to Gemini ──────────────────────────────────
            file_size_kb = os.path.getsize(abs_path) // 1024
            logger.info("=" * 60)
            logger.info(f"[EXTRACTION] START  | file={os.path.basename(abs_path)} size={file_size_kb}KB model={settings.GEMINI_MODEL}")
            logger.info("=" * 60)

            logger.info(f"[EXTRACTION] STEP 1 | Uploading PDF to Gemini Files API...")
            uploaded_file = await asyncio.to_thread(
                self.client.files.upload,
                file=abs_path,
                config=types.UploadFileConfig(
                    mime_type="application/pdf",
                    display_name=os.path.basename(abs_path),
                ),
            )
            logger.info(f"[EXTRACTION] STEP 1 | ✓ PDF uploaded  gemini_file={uploaded_file.name}  uri={uploaded_file.uri}")

            # ── STEP 2: Call Gemini generate_content ─────────────────────────
            logger.info(f"[EXTRACTION] STEP 2 | Calling Gemini generate_content...")
            prompt = get_extraction_prompt()

            response = await self.client.aio.models.generate_content(
                model=settings.GEMINI_MODEL,
                contents=[
                    types.Part.from_uri(
                        file_uri=uploaded_file.uri,
                        mime_type="application/pdf",
                    ),
                    types.Part.from_text(text=prompt),
                ],
            )

            response_text = response.text
            logger.info(f"[EXTRACTION] STEP 2 | ✓ Gemini responded  chars={len(response_text)}")
            logger.info(f"[EXTRACTION] STEP 2 | Raw response preview:\n{response_text[:500]}")

            # ── STEP 3: Parse JSON ────────────────────────────────────────────
            logger.info(f"[EXTRACTION] STEP 3 | Parsing JSON response...")
            try:
                extracted_data = _parse_gemini_json(response_text)
            except json.JSONDecodeError as e:
                logger.error(f"[EXTRACTION] STEP 3 | ✗ JSON parse FAILED: {e}")
                logger.error(f"[EXTRACTION] STEP 3 | Full raw response:\n{response_text}")
                return [], 0, f"AI response was not valid JSON: {str(e)}"

            if not isinstance(extracted_data, list):
                logger.warning(f"[EXTRACTION] STEP 3 | Response is {type(extracted_data).__name__}, attempting to unwrap...")
                if isinstance(extracted_data, dict):
                    for key in ("data", "transactions", "rows", "results"):
                        if isinstance(extracted_data.get(key), list):
                            extracted_data = extracted_data[key]
                            logger.info(f"[EXTRACTION] STEP 3 | Unwrapped list from key '{key}'")
                            break
                    else:
                        logger.error(f"[EXTRACTION] STEP 3 | ✗ Could not find list in dict keys: {list(extracted_data.keys())}")
                        extracted_data = []
                else:
                    extracted_data = []

            logger.info(f"[EXTRACTION] STEP 3 | ✓ JSON parsed  rows={len(extracted_data)}")

            # ── STEP 4: Log extracted data ────────────────────────────────────
            if extracted_data:
                logger.info(f"[EXTRACTION] STEP 4 | ✓ EXTRACTION SUCCESS — {len(extracted_data)} rows extracted")
                logger.info(f"[EXTRACTION] STEP 4 | First row sample:")
                logger.info(f"  {json.dumps(extracted_data[0], ensure_ascii=False, indent=2)}")
                if len(extracted_data) > 1:
                    logger.info(f"[EXTRACTION] STEP 4 | Last row sample:")
                    logger.info(f"  {json.dumps(extracted_data[-1], ensure_ascii=False, indent=2)}")
                logger.info(f"[EXTRACTION] STEP 4 | All extracted rows:")
                for idx, row in enumerate(extracted_data, 1):
                    vendor = row.get('vendor_name', 'N/A')
                    date = row.get('date', 'N/A')
                    inv = row.get('invoice_number', 'N/A')
                    debit = row.get('debit')
                    credit = row.get('credit')
                    doc_type = row.get('document_type', 'N/A')
                    logger.info(f"  Row {idx:3d}: [{doc_type}] {date} | {vendor} | inv={inv} | debit={debit} credit={credit}")
            else:
                logger.warning(f"[EXTRACTION] STEP 4 | ✗ EXTRACTION RETURNED 0 ROWS — possible empty document or wrong format")
                logger.warning(f"[EXTRACTION] STEP 4 | Full raw response:\n{response_text}")

            # ── Page count ────────────────────────────────────────────────────
            total_pages = 1
            if extracted_data and isinstance(extracted_data[0], dict):
                max_page = max(
                    (int(r.get("page_number", 1)) for r in extracted_data if r.get("page_number")),
                    default=1,
                )
                total_pages = max_page

            logger.info("=" * 60)
            logger.info(f"[EXTRACTION] DONE   | rows={len(extracted_data)}  pages={total_pages}")
            logger.info("=" * 60)
            return extracted_data, total_pages, None

        except Exception as e:
            logger.error("=" * 60)
            logger.error(f"[EXTRACTION] ✗ FATAL ERROR: {str(e)}")
            import traceback
            logger.error(traceback.format_exc())
            logger.error("=" * 60)
            return [], 0, f"PDF processing error: {str(e)}"

        finally:
            # Always delete the uploaded file from Gemini storage
            if uploaded_file:
                try:
                    await asyncio.to_thread(self.client.files.delete, name=uploaded_file.name)
                    logger.info(f"[EXTRACTION] CLEANUP | ✓ Deleted Gemini file: {uploaded_file.name}")
                except Exception as del_err:
                    logger.warning(f"[EXTRACTION] CLEANUP | Could not delete Gemini file {uploaded_file.name}: {del_err}")


# Singleton instance
extraction_service = ExtractionService()
