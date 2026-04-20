from pydantic_settings import BaseSettings
from typing import List
import os

class Settings(BaseSettings):
    PROJECT_NAME: str = "XJTU Date"
    VERSION: str = "1.0.0"
    API_PREFIX: str = "/api/v1"
    
    # Database
    DATABASE_URL: str = "sqlite+aiosqlite:///./xjtudate.db"
    
    # JWT
    SECRET_KEY: str = "xjtudate-secret-key-change-in-production-2024"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 days
    
    # Aliyun DirectMail (邮件推送)
    ALIYUN_ACCESS_KEY_ID: str = os.getenv("ALIYUN_ACCESS_KEY_ID", "")
    ALIYUN_ACCESS_KEY_SECRET: str = os.getenv("ALIYUN_ACCESS_KEY_SECRET", "")
    ALIYUN_REGION: str = os.getenv("ALIYUN_REGION", "cn-hangzhou")
    ALIYUN_EMAIL_FROM: str = os.getenv("ALIYUN_EMAIL_FROM", "noreply@xjtudate.com")
    
    # Email (SMTP - 备用)
    SMTP_HOST: str = ""
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    EMAILS_FROM: str = "noreply@xjtudate.com"
    
    # Public URLs
    PUBLIC_BASE_URL: str = os.getenv("PUBLIC_BASE_URL", "http://81.70.228.203:8000")

    # Allowed domains for email verification
    ALLOWED_DOMAINS: List[str] = ["stu.xjtu.edu.cn", "xjtu.edu.cn"]
    
    class Config:
        env_file = ".env"
        extra = "allow"  # 允许额外字段

settings = Settings()
