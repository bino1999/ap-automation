import pandas as pd
from io import BytesIO
from typing import List, Optional
from models.database import ExtractedRecord, DocumentCategoryEnum
from sqlalchemy.orm import Session
import logging

logger = logging.getLogger(__name__)


class ExportService:
    """Handles CSV and Excel export of extracted records"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def export_to_csv(self, records: List[ExtractedRecord]) -> BytesIO:
        """Export records to CSV format"""
        
        try:
            data = self._prepare_export_data(records)
            df = pd.DataFrame(data)
            
            # Create BytesIO buffer
            output = BytesIO()
            df.to_csv(output, index=False, encoding='utf-8')
            output.seek(0)
            
            return output
            
        except Exception as e:
            logger.error(f"CSV export error: {str(e)}")
            raise
    
    def export_to_excel(self, records: List[ExtractedRecord]) -> BytesIO:
        """Export records to Excel format"""
        
        try:
            data = self._prepare_export_data(records)
            df = pd.DataFrame(data)
            
            # Create BytesIO buffer
            output = BytesIO()
            
            with pd.ExcelWriter(output, engine='openpyxl') as writer:
                df.to_excel(writer, sheet_name='AP Records', index=False)
                
                # Format columns
                worksheet = writer.sheets['AP Records']
                for idx, col in enumerate(df.columns, 1):
                    worksheet.column_dimensions[chr(64 + idx)].width = 15
            
            output.seek(0)
            return output
            
        except Exception as e:
            logger.error(f"Excel export error: {str(e)}")
            raise
    
    def _prepare_export_data(self, records: List[ExtractedRecord]) -> List[dict]:
        """Prepare records for export with proper formatting"""
        
        export_data = []
        
        for record in records:
            export_record = {
                'Company Name': record.company_name,
                'Outlet Code': record.outlet_code,
                'Document Category': record.document_category,
                'Date': record.date,
                'Vendor Code': record.vendor_code or '',
                'Vendor Name': record.vendor_name,
                'Invoice Number': record.invoice_number,
                'Debit': record.debit or '',
                'Credit': record.credit or '',
                'Total Amount': record.total_amount,
                'Account Code': record.account_code or '',
                'Account Description': record.account_description or '',
                'CN Number': record.cn_number or '',
                'Description': record.document_description,
                'Document Type': record.document_type,
                'Confidence': f"{record.confidence:.2f}",
                'Status': record.status,
                'File Name': record.file_name,
                'Page Number': record.page_number,
                'Extraction Remarks': record.extraction_remarks or ''
            }
            
            export_data.append(export_record)
        
        return export_data


export_service = None  # Will be instantiated per request with db session
