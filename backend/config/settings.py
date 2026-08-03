import os
from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(BASE_DIR / ".env"),
        extra="ignore",
        case_sensitive=False
    )

    APP_NAME: str = "NovaTech 智能知识助手"
    APP_VERSION: str = "4.0.0"
    APP_HOST: str = "0.0.0.0"
    USER_PORT: int = 5000
    ADMIN_PORT: int = 5001
    DEBUG: bool = False

    MYSQL_HOST: str = "localhost"
    MYSQL_PORT: int = 3306
    MYSQL_USER: str = "root"
    MYSQL_PASSWORD: str = "root"
    MYSQL_DATABASE: str = "novatech_knowledge"

    DATABASE_URL: str = ""
    USE_SQLITE: bool = True

    VECTOR_STORE_DIR: str = str(BASE_DIR / "data" / "vector_store")
    KNOWLEDGE_BASE_DIR: str = str(BASE_DIR / "knowledge_base")
    MODEL_PATH: str = str(BASE_DIR / "models" / "embedding" / "all-MiniLM-L6-v2")
    FRONTEND_DIST_DIR: str = str(BASE_DIR / "frontend" / "dist")
    LOG_DIR: str = str(BASE_DIR / "data" / "logs")
    DATA_DIR: str = str(BASE_DIR / "data")
    UPLOAD_DIR: str = str(BASE_DIR / "data" / "uploads")

    EMBEDDING_MODEL: str = "all-MiniLM-L6-v2"
    EMBEDDING_DEVICE: str = "cpu"
    EMBEDDING_NORMALIZE: bool = True

    VECTOR_SEARCH_K: int = 10
    VECTOR_FALLBACK_TOP_K: int = 5
    QUERY_EXPAND_MAX: int = 10
    RELEVANCE_THRESHOLD: float = 0.45
    ANSWER_COVERAGE_THRESHOLD: float = 0.35

    LLM_MODEL: str = "deepseek-v4-pro"
    LLM_TEMPERATURE: float = 0.0
    LLM_TIMEOUT: int = 60
    LLM_MAX_TOKENS: int = 2000
    DEEPSEEK_API_KEY: str = ""

    CACHE_MAX_SIZE: int = 10
    CACHE_TTL: int = 3600

    ADMIN_USERNAME: str = "admin"
    ADMIN_PASSWORD: str = "admin123"
    ADMIN_TOKEN_EXPIRE: int = 24
    USER_TOKEN_EXPIRE: int = 72
    JWT_SECRET_KEY: str = "novatech_admin_secret_key_2026_secure"

    QUERY_LOG_FILE: str = str(Path(LOG_DIR) / "queries.log")

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        if self.USE_SQLITE:
            db_path = Path(self.DATA_DIR) / "novatech.db"
            self.DATABASE_URL = f"sqlite+aiosqlite:///{db_path}"
        else:
            self.DATABASE_URL = (
                f"mysql+aiomysql://{self.MYSQL_USER}:{self.MYSQL_PASSWORD}"
                f"@{self.MYSQL_HOST}:{self.MYSQL_PORT}/{self.MYSQL_DATABASE}"
            )


settings = Settings()