from typing import List, Optional, Dict, Any, Tuple
from models.database import ExtractedRecord, VendorMaster, AccountMaster, VendorAccountMap, KeywordRule, DocumentCategoryEnum
from sqlalchemy.orm import Session
from fuzzywuzzy import fuzz
import re
import logging

logger = logging.getLogger(__name__)


class VendorMatchResult:
    def __init__(self, vendor_code: str, confidence: float):
        self.vendor_code = vendor_code
        self.confidence = confidence


class AccountCodeResult:
    def __init__(self, account_code: str, account_description: str, rule_applied: str):
        self.account_code = account_code
        self.account_description = account_description
        self.rule_applied = rule_applied


class EnrichmentService:
    """Handles vendor code and account code assignment with multi-tier matching"""
    
    def __init__(self, db: Session):
        self.db = db
    
    # ===== VENDOR CODE MATCHING (3-TIER) =====
    
    def match_vendor_code(self, extracted_vendor_name: str) -> VendorMatchResult:
        """
        Match vendor name using 3-tier approach:
        1. Exact match (case-insensitive)
        2. Alias match (known variations)
        3. Fuzzy/keyword match (partial)
        
        Returns VendorMatchResult with code and confidence
        """
        
        # Tier 1: Exact match
        vendor = self.db.query(VendorMaster).filter(
            VendorMaster.vendor_name.ilike(extracted_vendor_name.strip())
        ).first()
        
        if vendor:
            return VendorMatchResult(vendor.vendor_code, 1.0)
        
        # Tier 2: Alias match
        vendor = self._match_by_alias(extracted_vendor_name)
        if vendor:
            return VendorMatchResult(vendor.vendor_code, 0.95)
        
        # Tier 3: Fuzzy/keyword match
        result = self._fuzzy_match_vendor(extracted_vendor_name)
        if result:
            return result
        
        # No match found
        return VendorMatchResult("UNKNOWN", 0.0)
    
    def _match_by_alias(self, vendor_name: str) -> Optional[VendorMaster]:
        """Match against vendor aliases"""
        
        # Normalize the vendor name
        normalized_name = vendor_name.strip().upper()
        
        # Common normalization rules
        normalized_name = normalized_name.replace("SDN. BHD.", "SDN BHD")
        normalized_name = normalized_name.replace("SDN BHD.", "SDN BHD")
        normalized_name = normalized_name.replace("S/B", "SDN BHD")
        normalized_name = normalized_name.replace("(M)", "(MALAYSIA)")
        normalized_name = normalized_name.replace("(M.)", "(MALAYSIA)")
        
        # Check all vendors
        vendors = self.db.query(VendorMaster).all()
        
        for vendor in vendors:
            # Check if normalized name matches vendor name
            if vendor.vendor_name.upper() == normalized_name:
                return vendor
            
            # Check aliases
            if vendor.aliases:
                for alias in vendor.aliases:
                    if alias.upper() == normalized_name:
                        return vendor
        
        return None
    
    def _fuzzy_match_vendor(self, vendor_name: str) -> Optional[VendorMatchResult]:
        """Fuzzy match on key distinguishing words"""
        
        vendors = self.db.query(VendorMaster).all()
        best_match = None
        best_ratio = 0
        
        for vendor in vendors:
            # Extract key words
            vendor_words = set(vendor.vendor_name.upper().split())
            input_words = set(vendor_name.upper().split())
            
            # Check if any key word matches
            common_words = vendor_words.intersection(input_words)
            
            if common_words and len(common_words) > 1:  # At least 2 words match
                # Calculate similarity ratio
                ratio = fuzz.token_set_ratio(vendor.vendor_name.upper(), vendor_name.upper())
                
                if ratio > best_ratio and ratio > 70:  # At least 70% match
                    best_match = VendorMatchResult(vendor.vendor_code, ratio / 100)
                    best_ratio = ratio
        
        return best_match if best_match else None
    
    def apply_focus_point_rules(self, vendor_code: str, description: str) -> str:
        """
        Apply Focus Point 8-code sub-code rules.
        Returns the correct Focus Point vendor code based on description.
        """
        
        if not vendor_code.startswith("FV") and vendor_code not in ["FV100001", "4001/F01", "4001/F02", "4001/F03", 
                                                                       "4001/F04", "4001/F05", "4001/F06", "4000/F01"]:
            return vendor_code  # Not a Focus Point vendor
        
        desc_upper = description.upper()
        
        # Check keywords in order of priority
        if "ROYALTY FEE" in desc_upper:
            return "4001/F05"
        elif "FRANCHISE FEE" in desc_upper:
            return "4001/F06"
        elif "RENTAL" in desc_upper or "SALES COMM" in desc_upper or "COURIER" in desc_upper:
            return "4001/F01"
        elif "MEDKAD" in desc_upper or "PMCARE" in desc_upper or "AIA" in desc_upper or \
             "MICARE" in desc_upper or "G-FLEX" in desc_upper or "MBPP" in desc_upper:
            return "4001/F01"  # CN claim
        elif "BEING CN OF" in desc_upper:
            return "4001/F01"
        elif "MANAGEMENT FEE" in desc_upper:
            return "4001/F03"
        elif "INITIAL" in desc_upper or "FITOUT" in desc_upper or "SET UP" in desc_upper:
            return "4001/F02"
        else:
            # Default trade code
            return "FV100001"
    
    # ===== ACCOUNT CODE ASSIGNMENT (6-RULE PRIORITY ENGINE) =====
    
    def assign_account_code(self, record: ExtractedRecord) -> Tuple[str, str]:
        """
        Assign account code using priority rules.
        
        Rule 1: PAYMENT rows → always blank
        Rule 2: Description keyword rules → override default
        Rule 3: Vendor-Account Direct Map → default code per vendor
        Rule 4: CN claim special handling → 3002/004 for main, 9D21/000 for admin
        Rule 5: Prompt payment discounts → 6025/000
        Rule 6: Goods returned → 6021/000
        
        Returns: (account_code, account_description)
        """
        
        # Rule 1: PAYMENT rows - always blank
        if record.document_type == DocumentCategoryEnum.PAYMENT or record.document_category == DocumentCategoryEnum.PAYMENT:
            return "", ""
        
        # Rule 2: Description keyword rules (highest priority)
        keyword_result = self._match_keyword_rule(record.document_description)
        if keyword_result:
            account = self.db.query(AccountMaster).filter(
                AccountMaster.account_code == keyword_result[0]
            ).first()
            if account:
                return account.account_code, account.account_description
        
        # Rule 3: Vendor-Account Direct Map
        if record.vendor_code and record.vendor_code != "UNKNOWN":
            mapping = self.db.query(VendorAccountMap).filter(
                VendorAccountMap.vendor_code == record.vendor_code,
                VendorAccountMap.document_type == record.document_type
            ).order_by(VendorAccountMap.priority).first()
            
            if mapping:
                account = self.db.query(AccountMaster).filter(
                    AccountMaster.account_code == mapping.account_code
                ).first()
                if account:
                    return account.account_code, account.account_description
        
        # Rule 4: CN claim special handling
        if record.document_category == DocumentCategoryEnum.CN:
            desc = record.document_description.upper()
            
            if "BEING CN OF" in desc:
                # Main claim amount
                if "ADMIN" not in desc and "FEE" not in desc and "%" not in desc:
                    return "3002/004", "CASH VOUCHER"
                # Admin fee deduction line
                else:
                    return "9D21/000", "SERVICE/ADMIN CHARGE"
        
        # Rule 5: Prompt payment discounts
        desc_upper = record.document_description.upper()
        if "PROMPT PAYMENT" in desc_upper or "DISCOUNT" in desc_upper and record.document_category == DocumentCategoryEnum.CN:
            return "6025/000", "PURCHASES - DISCOUNT ALLOWED"
        
        # Rule 6: Goods returned
        if "GOODS RETURNED" in desc_upper or "RETURN" in desc_upper and record.document_category == DocumentCategoryEnum.CN:
            return "6021/000", "PURCHASES RETURNED - OTHER SUPPLIES"
        
        # Default: No account code
        return "", ""
    
    def _match_keyword_rule(self, description: str) -> Optional[Tuple[str, str]]:
        """Match description against keyword rules"""
        
        rules = self.db.query(KeywordRule).order_by(KeywordRule.priority).all()
        description_upper = description.upper()
        
        for rule in rules:
            keyword_upper = rule.keyword.upper()
            
            if rule.match_type == "exact":
                if description_upper == keyword_upper:
                    return (rule.account_code, rule.account_description)
            
            elif rule.match_type == "phrase":
                if keyword_upper in description_upper:
                    return (rule.account_code, rule.account_description)
            
            elif rule.match_type == "keyword":
                # Check if all keywords are present
                keywords = keyword_upper.split()
                if all(kw in description_upper for kw in keywords):
                    return (rule.account_code, rule.account_description)
        
        return None
    
    async def enrich_record(self, record: ExtractedRecord) -> None:
        """
        Enrich a single extracted record with vendor and account codes.
        """
        
        try:
            vendor_name = record.vendor_name or "N/A"
            description = record.document_description or "N/A"

            # Step 1: Vendor code assignment
            vendor_match = self.match_vendor_code(vendor_name)
            record.vendor_code = vendor_match.vendor_code

            if vendor_match.vendor_code == "UNKNOWN":
                logger.warning(f"[ENRICHMENT] Vendor NOT matched | vendor_name='{vendor_name}' → code=UNKNOWN  confidence=0.0")
            else:
                logger.info(f"[ENRICHMENT] Vendor matched     | vendor_name='{vendor_name}' → code={vendor_match.vendor_code}  confidence={vendor_match.confidence:.2f}")

            # Step 1b: Apply Focus Point special rules if applicable
            if vendor_match.vendor_code.startswith("FV") or "FOCUS POINT" in vendor_name.upper():
                original_code = record.vendor_code
                record.vendor_code = self.apply_focus_point_rules(
                    vendor_match.vendor_code,
                    description
                )
                if record.vendor_code != original_code:
                    logger.info(f"[ENRICHMENT] Focus Point rule | code {original_code} → {record.vendor_code}  desc='{description[:60]}'")

            # Step 2: Account code assignment
            account_code, account_description = self.assign_account_code(record)
            record.account_code = account_code
            record.account_description = account_description

            if account_code:
                logger.info(f"[ENRICHMENT] Account matched   | vendor={record.vendor_code}  account={account_code} ({account_description})")
            else:
                logger.warning(f"[ENRICHMENT] Account NOT matched | vendor={record.vendor_code}  doc_type={record.document_type}  desc='{description[:60]}'")

            # Update status
            record.status = "enriched"

        except Exception as e:
            logger.error(f"[ENRICHMENT] ✗ ERROR enriching record id={getattr(record, 'id', '?')} vendor='{record.vendor_name}': {str(e)}")
            raise
    
    async def enrich_records_batch(self, records: List[ExtractedRecord]) -> None:
        """Enrich multiple records"""
        
        for record in records:
            await self.enrich_record(record)


enrichment_service = None  # Will be instantiated per request with db session
