import os


class Settings:
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./events.db")
    SECRET_KEY = os.getenv(
        "SECRET_KEY",
        "development-secret-key-change-before-deployment-123456"
   )
    ALGORITHM = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES = 60


settings = Settings()
