from pydantic_settings import BaseSettings
from pydantic import field_validator
from typing import List
import os


class Settings(BaseSettings):
    # Application
    APP_NAME: str = "Release Management System"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    API_V1_PREFIX: str = "/api/v1"

    # JWT
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # MySQL Database
    DB_HOST: str = "localhost"
    DB_PORT: int = 3306
    DB_NAME: str = "rms_db"
    DB_USER: str = "root"
    DB_PASSWORD: str = ""

    # CORS
    ALLOWED_ORIGINS: str = "http://localhost:3000"


    @property
    def DATABASE_URL(self) -> str:
        from urllib.parse import quote_plus
        password = quote_plus(self.DB_PASSWORD)
        return (
            f"mysql+pymysql://{self.DB_USER}:{password}"
            f"@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
    )

    @property
    def ALLOWED_ORIGINS_LIST(self) -> List[str]:
        return [origin.strip() for origin in self.ALLOWED_ORIGINS.split(",")]
 
    model_config = {"env_file": ".env", "case_sensitive": True}


settings = Settings()
#This creates ONE single instance of Settings that the entire project imports and uses. So anywhere in the project you can write: