from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    # API Keys
    openai_api_key: Optional[str] = None
    anthropic_api_key: Optional[str] = None
    google_api_key: Optional[str] = None

    # Email settings
    smtp_server: str = "smtp.gmail.com"
    smtp_port: int = 587
    smtp_username: Optional[str] = None
    smtp_password: Optional[str] = None
    from_email: Optional[str] = None

    # Application settings
    max_file_size: int = 10 * 1024 * 1024  # 10MB
    allowed_extensions: list = ['.pdf', '.docx', '.doc']

    # AI Model settings
    default_model: str = "openai"
    max_tokens: int = 4000
    temperature: float = 0.7
    
    class Config:
        env_file = ".env"
        case_sensitive = False

def get_settings() -> Settings:
    return Settings()
