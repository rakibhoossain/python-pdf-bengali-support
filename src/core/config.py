"""
Configuration settings for the PDF generation microservice
"""

import os
from typing import Optional
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings"""
    
    # Server settings
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    DEBUG: bool = False
    
    # PDF settings
    DEFAULT_PAGE_SIZE: str = "A4"
    DEFAULT_MARGIN_TOP: int = 20
    DEFAULT_MARGIN_BOTTOM: int = 30
    DEFAULT_MARGIN_LEFT: int = 25
    DEFAULT_MARGIN_RIGHT: int = 25
    
    # Font settings
    FONT_CACHE_SIZE: int = 100
    DEFAULT_FONT_SIZE: int = 10
    DEFAULT_FONT_FAMILY: str = "NotoSans"
    
    # Image settings
    MAX_IMAGE_SIZE: int = 10 * 1024 * 1024  # 10MB
    IMAGE_COMPRESSION_QUALITY: int = 85
    
    # Performance settings
    MAX_PRODUCTS_PER_DOCUMENT: int = 1000
    PDF_GENERATION_TIMEOUT: int = 30  # seconds
    
    # Paths
    ASSETS_PATH: str = "assets"
    FONTS_PATH: str = "assets/fonts"
    TEMPLATES_PATH: str = "assets/templates"
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# Global settings instance
settings = Settings()

# Ensure required directories exist
os.makedirs(settings.ASSETS_PATH, exist_ok=True)
os.makedirs(settings.FONTS_PATH, exist_ok=True)
os.makedirs(settings.TEMPLATES_PATH, exist_ok=True)
