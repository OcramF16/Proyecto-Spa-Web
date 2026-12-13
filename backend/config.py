"""Configuración central del backend."""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
FRONTEND_DIR = BASE_DIR.parent / "frontend"


def _es_produccion() -> bool:
    return os.environ.get("FLASK_ENV") == "production"


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY")
    if not SECRET_KEY:
        if _es_produccion():
            raise RuntimeError(
                "SECRET_KEY es obligatoria en producción. "
                "Exporte SECRET_KEY=... antes de arrancar."
            )
        SECRET_KEY = "dev-only-key-change-me"

    DB_PATH = BASE_DIR / "SPA.db"
    DEBUG = not _es_produccion()

    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = _es_produccion()

    MAX_CONTENT_LENGTH = 4 * 1024 * 1024


DB_PATH = Config.DB_PATH