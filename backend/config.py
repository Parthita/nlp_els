"""
Configuration settings for SIEM NL Query Middleware
"""

from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    """Application settings"""
    
    # API Settings
    api_title: str = "SIEM NL Query Middleware"
    api_version: str = "1.0.0"
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    
    # Query Limits
    max_query_size: int = 10000
    max_time_range_days: int = 90
    default_query_timeout: str = "30s"
    max_scroll_size: int = 1000
    
    # Session Settings
    session_timeout_hours: int = 2
    max_sessions: int = 1000
    
    # Connection Settings
    connection_timeout: float = 30.0
    max_retries: int = 3
    retry_delay: float = 1.0
    
    # NLP Settings
    ambiguity_threshold: float = 0.7
    max_suggestions: int = 3
    
    # Logging
    log_level: str = "INFO"
    log_format: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    # Security
    enable_cors: bool = True
    cors_origins: list = ["*"]
    
    # Feature Flags
    enable_llm_fallback: bool = False
    enable_query_caching: bool = False
    enable_metrics: bool = True
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

# Create global settings instance
settings = Settings()