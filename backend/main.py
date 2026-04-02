from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
from sqlalchemy import text
import logging

from config import settings
from models.database import Base, engine
from routers import documents, records, vendors, accounts, audit, auth, mock_data

# Logging configuration
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# Create database tables on startup
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events"""
    
    # Startup
    logger.info("Creating database tables...")
    Base.metadata.create_all(bind=engine)

    # Add new enum values that may not exist in an existing DB (safe no-op if already present)
    with engine.connect() as conn:
        conn.execute(text(
            "DO $$ BEGIN "
            "  ALTER TYPE documentstatusenum ADD VALUE IF NOT EXISTS 'cancelled'; "
            "EXCEPTION WHEN duplicate_object THEN NULL; "
            "END $$;"
        ))
        conn.commit()

    logger.info("Database initialized")
    
    yield
    
    # Shutdown
    logger.info("Shutting down AP Automation API")


# Create FastAPI app
app = FastAPI(
    title=settings.API_TITLE,
    version=settings.API_VERSION,
    description="AP Automation System API - Accounts Payable document processing",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router)
app.include_router(documents.router)
app.include_router(records.router)
app.include_router(vendors.router)
app.include_router(accounts.router)
app.include_router(audit.router)
app.include_router(mock_data.router)


# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": settings.API_TITLE,
        "version": settings.API_VERSION,
        "environment": settings.ENVIRONMENT
    }


# Root endpoint
@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "AP Automation System API",
        "docs": "/docs",
        "version": settings.API_VERSION
    }


# Exception handlers
@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """Handle general exceptions"""
    logger.error(f"Unhandled exception: {str(exc)}")
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"}
    )


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
        log_level="info"
    )
