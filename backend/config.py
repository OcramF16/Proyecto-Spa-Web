"""Configuración central del backend."""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
FRONTEND_DIR = BASE_DIR.parent / "frontend"


class Config:
    # En desarrollo sirve; en producción debe venir de una variable de entorno.
    SECRET_KEY = os.environ.get("SECRET_KEY", "clave-desarrollo-clinica-spa")
    DB_PATH = BASE_DIR / "SPA.db"
    DEBUG = True


# Los scripts (db.py, migrate.py, seed_usuarios.py) importan esta constante directa.
DB_PATH = Config.DB_PATH
