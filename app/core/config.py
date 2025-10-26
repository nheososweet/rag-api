from pydantic_settings import BaseSettings
from pydantic import Field
from typing import List

class Settings(BaseSettings):
    VLLM_URL: str = Field(default="http://localhost:3000")
    ALLOWED_ORIGINS: List[str] = Field(default=["*"])
    API_PORT: int = Field(default=8080)

    # RAG Settings
    EMBEDDING_MODEL: str = Field(default="google/embeddinggemma-300m")
    VECTOR_STORE_PATH: str = Field(default="./data/vector_store")  # ChromaDB storage
    CHUNK_SIZE: int = Field(default=3000)  # Size of text chunks for embedding
    CHUNK_OVERLAP: int = Field(default=50)  # Overlap between chunks
    TOP_K_RETRIEVAL: int = Field(default=3)  # Number of relevant docs to retrieve

    class Config:
        env_file = ".env"

settings = Settings()