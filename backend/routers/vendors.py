from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from models.database import get_db, VendorMaster, CreditorTypeEnum
from schemas import VendorMasterCreate, VendorMasterUpdate, VendorMasterResponse
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/vendors", tags=["vendors"])


@router.get("/", response_model=list[VendorMasterResponse])
async def list_vendors(
    creditor_type: CreditorTypeEnum = Query(None),
    active_only: bool = Query(True),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """List all vendors in vendor master"""
    
    query = db.query(VendorMaster)
    
    if active_only:
        query = query.filter(VendorMaster.active == True)
    
    if creditor_type:
        query = query.filter(VendorMaster.creditor_type == creditor_type)
    
    vendors = query.offset(skip).limit(limit).all()
    return vendors


@router.get("/{vendor_code}", response_model=VendorMasterResponse)
async def get_vendor(
    vendor_code: str,
    db: Session = Depends(get_db)
):
    """Get a specific vendor by code"""
    
    vendor = db.query(VendorMaster).filter(
        VendorMaster.vendor_code == vendor_code
    ).first()
    
    if not vendor:
        raise HTTPException(status_code=404, detail="Vendor not found")
    
    return vendor


@router.post("/", response_model=VendorMasterResponse)
async def create_vendor(
    vendor: VendorMasterCreate,
    db: Session = Depends(get_db)
):
    """Add a new vendor or alias"""
    
    # Check if vendor code already exists
    existing = db.query(VendorMaster).filter(
        VendorMaster.vendor_code == vendor.vendor_code
    ).first()
    
    if existing:
        raise HTTPException(status_code=400, detail="Vendor code already exists")
    
    new_vendor = VendorMaster(
        vendor_code=vendor.vendor_code,
        vendor_name=vendor.vendor_name,
        creditor_type=vendor.creditor_type,
        aliases=vendor.aliases or []
    )
    
    db.add(new_vendor)
    db.commit()
    db.refresh(new_vendor)
    
    return new_vendor


@router.put("/{vendor_code}", response_model=VendorMasterResponse)
async def update_vendor(
    vendor_code: str,
    vendor: VendorMasterUpdate,
    db: Session = Depends(get_db)
):
    """Update vendor details or aliases"""
    
    db_vendor = db.query(VendorMaster).filter(
        VendorMaster.vendor_code == vendor_code
    ).first()
    
    if not db_vendor:
        raise HTTPException(status_code=404, detail="Vendor not found")
    
    update_data = vendor.dict(exclude_unset=True)
    
    for field, value in update_data.items():
        setattr(db_vendor, field, value)
    
    db.commit()
    db.refresh(db_vendor)
    
    return db_vendor


@router.delete("/{vendor_code}")
async def delete_vendor(
    vendor_code: str,
    db: Session = Depends(get_db)
):
    """Delete a vendor (soft delete by marking inactive)"""
    
    vendor = db.query(VendorMaster).filter(
        VendorMaster.vendor_code == vendor_code
    ).first()
    
    if not vendor:
        raise HTTPException(status_code=404, detail="Vendor not found")
    
    vendor.active = False
    db.commit()
    
    return {"message": "Vendor deleted"}
