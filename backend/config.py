from pydantic_settings import BaseSettings
from typing import List

class Settings(BaseSettings):
    # Database
    DATABASE_URL: str
    
    # FastAPI
    ENVIRONMENT: str = "development"
    DEBUG: bool = True
    API_TITLE: str = "AP Automation API"
    API_VERSION: str = "1.0.0"
    
    # Gemini API (Google)
    GEMINI_API_KEY: str
    GEMINI_MODEL: str = "gemini-1.5-flash"
    
    # File uploads
    UPLOAD_FOLDER: str = "uploads"
    MAX_UPLOAD_SIZE: int = 50000000  # 50MB
    ALLOWED_EXTENSIONS: tuple = ("pdf",)
    
    # PDF Processing
    PDF_DPI: int = 200
    PDF_MAX_PAGES: int = 50
    
    # Security
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # CORS
    ALLOWED_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:8000"]
    
    # PDF Processing
    PDF_MAX_PAGES: int = 100
    PDF_DPI: int = 150
    
    # Application Settings
    OUTLET_CODE_PATTERN: str = r"F\d{4}"
    BATCH_PROCESSING_SIZE: int = 5
    CONFIDENCE_THRESHOLD_LOW: float = 0.50
    CONFIDENCE_THRESHOLD_MEDIUM: float = 0.75
    CONFIDENCE_THRESHOLD_HIGH: float = 0.90
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()
