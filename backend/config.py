from pathlib import Path
from pydantic_settings import BaseSettings

_PROJECT_ROOT = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    gemini_api_key: str
    ollama_base_url: str = "http://localhost:11434"
    embedding_model: str = "embeddinggemma:300m"
    chat_model: str = "gemma4:12b"
    chat_ctx_size: int = 16384
    data_dir: str = str(_PROJECT_ROOT / "data")
    db_path: str = str(_PROJECT_ROOT / "data" / "jurisgraph.db")
    chroma_dir: str = str(_PROJECT_ROOT / "data" / "chroma")

    model_config = {"env_file": str(_PROJECT_ROOT / ".env")}


settings = Settings()
