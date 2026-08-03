from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    APP_NAME: str = "Finunique Backend"
    VERSION: str = "0.1.0"
    AUTH_SERVICE_BASE_URL: str
    AADHAAR_BASE_URL: str
    AADHAAR_API_TOKEN: str
    PAN_BASE_URL: str
    PAN_API_TOKEN: str
    REQUEST_TIMEOUT: int = 30
    LOG_LEVEL: str = "INFO"
    DEBUG: bool = False
    
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

settings = Settings()
