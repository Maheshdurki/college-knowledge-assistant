"""
Configuration module for College Knowledge Assistant.
Loads settings from .env file with production-ready defaults and validations.
"""
import os
from pathlib import Path
from typing import Literal
from dotenv import load_dotenv

# Enable offline cache mode automatically when the local HuggingFace model is already cached
_hf_cache = Path(os.getenv("HF_HOME", Path.home() / ".cache" / "huggingface")) / "hub"
if _hf_cache.exists() and any(_hf_cache.glob("models--sentence-transformers--*")):
    os.environ.setdefault("HF_HUB_OFFLINE", "1")
    os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")

# Base paths
ROOT_DIR = Path(__file__).resolve().parent.parent
ENV_PATH = ROOT_DIR / ".env"

# Load .env if present
if ENV_PATH.exists(): 
    load_dotenv(dotenv_path=ENV_PATH)
else:
    load_dotenv()


class Settings:
    """Application settings and runtime configuration."""

    ROOT_DIR: Path = ROOT_DIR

    # LLM Settings
    LLM_PROVIDER: Literal["gemini", "openai", "llama", "mock"] = os.getenv("LLM_PROVIDER", "gemini").lower()
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    GEMINI_MODEL: str = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
    GEMINI_TIMEOUT_MS: int = int(os.getenv("GEMINI_TIMEOUT_MS", "20000"))

    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    OPENAI_MODEL: str = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

    LLAMA_API_BASE_URL: str = os.getenv("LLAMA_API_BASE_URL", "http://localhost:11434/v1")
    LLAMA_MODEL: str = os.getenv("LLAMA_MODEL", "llama3")

    # Embeddings & Vector Store
    EMBEDDING_BACKEND: Literal["auto", "onnx", "sentence-transformers"] = os.getenv("EMBEDDING_BACKEND", "auto").lower()
    EMBEDDING_MODEL_NAME: str = os.getenv("EMBEDDING_MODEL_NAME", "sentence-transformers/all-MiniLM-L6-v2")
    EMBEDDING_DEVICE: str = os.getenv("EMBEDDING_DEVICE", "cpu")
    CHROMA_PERSIST_DIRECTORY: Path = Path(os.getenv("CHROMA_PERSIST_DIRECTORY", str(ROOT_DIR / "chroma_db")))
    COLLECTION_NAME: str = os.getenv("COLLECTION_NAME", "uce_ku_knowledge_base")
    DATA_DIRECTORY: Path = Path(os.getenv("DATA_DIRECTORY", str(ROOT_DIR / "data")))

    # Chunking Configuration
    CHUNK_SIZE: int = int(os.getenv("CHUNK_SIZE", "700"))
    CHUNK_OVERLAP: int = int(os.getenv("CHUNK_OVERLAP", "100"))

    # RAG Retrieval & Guardrails
    TOP_K: int = int(os.getenv("TOP_K", "8"))
    SIMILARITY_THRESHOLD: float = float(os.getenv("SIMILARITY_THRESHOLD", "0.30"))
    MAX_HISTORY_TURNS: int = int(os.getenv("MAX_HISTORY_TURNS", "5"))

    # Security & Admin (No insecure hardcoded default secret in production)
    ADMIN_TOKEN: str = os.getenv("ADMIN_TOKEN", "")
    MAX_UPLOAD_MB: int = int(os.getenv("MAX_UPLOAD_MB", "15"))
    CORS_ORIGINS: list[str] = [
        o.strip() for o in os.getenv("CORS_ORIGINS", "").split(",") if o.strip()
    ]

    # Server Host & Port (Honors cloud-injected PORT, then API_PORT, else 8000)
    API_HOST: str = os.getenv("API_HOST", "0.0.0.0")
    API_PORT: int = int(os.getenv("PORT", os.getenv("API_PORT", "8000")))

    # Metadata & Categories
    CATEGORIES: list[str] = ["syllabus", "regulations", "exams", "calendar", "general", "faculty", "placements", "facilities"]

    @classmethod
    def get_hash_file_path(cls) -> Path:
        cls.CHROMA_PERSIST_DIRECTORY.mkdir(parents=True, exist_ok=True)
        return cls.CHROMA_PERSIST_DIRECTORY / "file_hashes.json"


settings = Settings()
