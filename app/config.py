from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    APP_NAME: str = "RAG Code Famille Sénégal"
    APP_ENV: str = "local"
    APP_DEBUG: bool = True

    DATABASE_URL: str

    OPENAI_API_KEY: str
    OPENAI_EMBEDDING_MODEL: str = "text-embedding-3-small"
    OPENAI_CHAT_MODEL: str = "gpt-4o-mini"

    EMBEDDING_DIMENSION: int = 1536

    UPLOAD_DIR: str = "data/uploads"
    PDF_BASE_URL: str = "http://localhost:8000/static"

    class Config:
        env_file = ".env"


settings = Settings()