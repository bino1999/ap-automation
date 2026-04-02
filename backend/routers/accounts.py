from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from models.database import get_db, AccountMaster
from schemas import AccountMasterCreate, AccountMasterUpdate, AccountMasterResponse
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/accounts", tags=["accounts"])


@router.get("/", response_model=list[AccountMasterResponse])
async def list_accounts(
    account_type: str = Query(None),
    active_only: bool = Query(True),
    skip: int = Query(0, ge=0),
    limit: int = Query(200, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """List all account codes from Standard Ledger"""
    
    query = db.query(AccountMaster)
    
    if active_only:
        query = query.filter(AccountMaster.active == True)
    
    if account_type:
        query = query.filter(AccountMaster.account_type == account_type)
    
    accounts = query.offset(skip).limit(limit).all()
    return accounts


@router.get("/{account_code}", response_model=AccountMasterResponse)
async def get_account(
    account_code: str,
    db: Session = Depends(get_db)
):
    """Get a specific account code"""
    
    account = db.query(AccountMaster).filter(
        AccountMaster.account_code == account_code
    ).first()
    
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    
    return account


@router.post("/", response_model=AccountMasterResponse)
async def create_account(
    account: AccountMasterCreate,
    db: Session = Depends(get_db)
):
    """Create a new account code"""
    
    # Check if code already exists
    existing = db.query(AccountMaster).filter(
        AccountMaster.account_code == account.account_code
    ).first()
    
    if existing:
        raise HTTPException(status_code=400, detail="Account code already exists")
    
    new_account = AccountMaster(
        account_code=account.account_code,
        account_description=account.account_description,
        account_type=account.account_type
    )
    
    db.add(new_account)
    db.commit()
    db.refresh(new_account)
    
    return new_account


@router.put("/{account_code}", response_model=AccountMasterResponse)
async def update_account(
    account_code: str,
    account: AccountMasterUpdate,
    db: Session = Depends(get_db)
):
    """Update an account code"""
    
    db_account = db.query(AccountMaster).filter(
        AccountMaster.account_code == account_code
    ).first()
    
    if not db_account:
        raise HTTPException(status_code=404, detail="Account not found")
    
    update_data = account.dict(exclude_unset=True)
    
    for field, value in update_data.items():
        setattr(db_account, field, value)
    
    db.commit()
    db.refresh(db_account)
    
    return db_account
