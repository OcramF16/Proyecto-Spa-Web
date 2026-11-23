"""Prepara SPA.db: crea las tablas de Marco y la tabla de usuarios de la API."""
import sqlite3

from config import DB_PATH
from GestionBD.Database import Database


def migrar():
    # Reutilizamos el esquema y los triggers del proyecto de BD original.
    base = Database(str(DB_PATH))
    if not base.connect():
        raise RuntimeError("No se pudo conectar con SPA.db")
    base.close()

    con = sqlite3.connect(DB_PATH)
    con.execute(
        """
        CREATE TABLE IF NOT EXISTS usuario (
            idusuario INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            rol TEXT NOT NULL CHECK (rol IN ('administrador', 'dependiente')),
            activo INTEGER NOT NULL DEFAULT 1
        )
        """
    )
    con.commit()
    con.close()
    print("Migración completada: SPA.db está lista.")


if __name__ == "__main__":
    migrar()
