from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    APP_NAME: str = "Finunique Backend"
    VERSION: str = "0.1.0"
    # MSG91 & OTP Settings
    MSG91_AUTH_KEY: str = ""
    MSG91_TEMPLATE_ID_N_REG: str = ""
    MSG91_TEMPLATE_ID_FOR_LOG: str = ""
    MSG91_TEMPLATE_ID_FOR_FORGET_PASSWORD: str = ""
    MSG91_TEMPLATE_ID_FOR_RESET_MPIN: str = ""
    OTP_EXPIRY_MINUTES: int = 5
    OTP_RESEND_SECONDS: int = 60
    OTP_LENGTH: int = 6
    MAX_OTP_ATTEMPTS: int = 3
    
    AADHAAR_BASE_URL: str
    AADHAAR_API_TOKEN: str
    PAN_BASE_URL: str
    PAN_API_TOKEN: str
    SERVICE_BASE_URL: str = "https://server.finuniques.in/api"
    REQUEST_TIMEOUT: int = 30
    LOG_LEVEL: str = "INFO"
    DEBUG: bool = False
    
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

settings = Settings()
