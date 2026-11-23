"""Carga los usuarios de prueba (los mismos que muestra el login del frontend)."""
import sqlite3

from werkzeug.security import generate_password_hash

from config import DB_PATH
from migrate import migrar

USUARIOS = [
    ("marco", "marco123", "administrador"),
    ("anthony", "anthony123", "administrador"),
    ("dependiente", "dep123", "dependiente"),
]


def sembrar():
    migrar()
    con = sqlite3.connect(DB_PATH)
    for username, password, rol in USUARIOS:
        con.execute(
            """
            INSERT INTO usuario (username, password_hash, rol)
            VALUES (?, ?, ?)
            ON CONFLICT(username) DO UPDATE SET
                password_hash = excluded.password_hash,
                rol = excluded.rol,
                activo = 1
            """,
            (username, generate_password_hash(password), rol),
        )
    con.commit()
    con.close()
    print(f"Usuarios cargados: {', '.join(u[0] for u in USUARIOS)}")


if __name__ == "__main__":
    sembrar()
