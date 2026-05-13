from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    APP_NAME: str = "LocalMind Vault"
    DATABASE_URL: str = "postgresql+psycopg://localmind:localmind@localhost:5433/localmind"
    REDIS_URL: str = "redis://localhost:6380"
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    LLM_MODEL: str = "qwen2.5:1.5b"
    EMBEDDING_MODEL: str = "nomic-embed-text"

    class Config:
        env_file = ".env"


settings = Settings()