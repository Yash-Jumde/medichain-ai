from pydantic_settings import BaseSettings
from pydantic import ConfigDict
from typing import List, Optional
import os

class Settings(BaseSettings):
    model_config = ConfigDict(
        env_file=".env",
        case_sensitive=False,
        extra='ignore'  # Allow extra fields from .env
    )
    
    # Google Cloud
    google_cloud_project: str
    google_application_credentials: Optional[str] = None
    gemini_api_key: str
    google_maps_api_key: str
    firestore_database: str = "medichain-db"
    
    # App Config
    app_name: str = "MediChain AI"
    app_version: str = "1.0.0"
    environment: str = "development"
    debug: bool = True
    
    # API Config
    api_host: str = "0.0.0.0"
    api_port: int = 8080
    cors_origins: List[str] = ["http://localhost:3000"]
    
    # Security
    secret_key: str
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    
    # Feature Flags
    enable_emergency_detection: bool = True
    enable_medication_checker: bool = True
    enable_multilanguage: bool = True
    enable_pdf_reports: bool = True
    enable_reminders: bool = True
    
    # Languages
    supported_languages: str = "en,es,hi,fr,ar"
    
    # Emergency Detection
    emergency_keywords: str = "chest pain,difficulty breathing,severe bleeding,unconscious,heart attack,stroke,suicide"
    
    @property
    def languages_list(self) -> List[str]:
        return [lang.strip() for lang in self.supported_languages.split(",")]
    
    @property
    def emergency_keywords_list(self) -> List[str]:
        return [kw.strip().lower() for kw in self.emergency_keywords.split(",")]

settings = Settings()