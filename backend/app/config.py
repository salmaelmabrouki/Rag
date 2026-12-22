from pathlib import Path
import os
from dataclasses import dataclass


def _load_env_file() -> None:
    env_path = Path(".env")
    if not env_path.is_file():
        return
    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip("\"'"))


@dataclass
class Settings:
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    openai_chat_model: str = os.getenv("OPENAI_CHAT_MODEL", "gpt-4o-mini")
    openai_embedding_model: str = os.getenv("OPENAI_EMBEDDING_MODEL", "text-embedding-3-small")
    chroma_path: str = os.getenv("CHROMA_PATH", "./data/chroma")
    upload_dir: str = os.getenv("UPLOAD_DIR", "./data/uploads")
    max_upload_mb: int = int(os.getenv("MAX_UPLOAD_MB", "25"))
    top_k: int = int(os.getenv("TOP_K", "5"))
    frontend_origin: str = os.getenv("FRONTEND_ORIGIN", "http://localhost:4200")

    def prepare_dirs(self) -> None:
        Path(self.chroma_path).mkdir(parents=True, exist_ok=True)
        Path(self.upload_dir).mkdir(parents=True, exist_ok=True)


_load_env_file()
settings = Settings(
    openai_api_key=os.getenv("OPENAI_API_KEY", ""),
    openai_chat_model=os.getenv("OPENAI_CHAT_MODEL", "gpt-4o-mini"),
    openai_embedding_model=os.getenv("OPENAI_EMBEDDING_MODEL", "text-embedding-3-small"),
    chroma_path=os.getenv("CHROMA_PATH", "./data/chroma"),
    upload_dir=os.getenv("UPLOAD_DIR", "./data/uploads"),
    max_upload_mb=int(os.getenv("MAX_UPLOAD_MB", "25")),
    top_k=int(os.getenv("TOP_K", "5")),
    frontend_origin=os.getenv("FRONTEND_ORIGIN", "http://localhost:4200"),
)
settings.prepare_dirs()
