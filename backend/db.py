"""Acceso a SQLite usando el contexto de Flask (una conexión por petición)."""
import sqlite3

from flask import g

from config import DB_PATH


def get_db():
    """Abre la conexión solo si esta petición todavía no la tiene."""
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def close_db(error=None):
    """Cierra la conexión al terminar la petición."""
    db = g.pop("db", None)
    if db is not None:
        db.close()


def query_all(sql, params=()):
    return [dict(fila) for fila in get_db().execute(sql, params).fetchall()]


def query_one(sql, params=()):
    fila = get_db().execute(sql, params).fetchone()
    return dict(fila) if fila else None


def execute(sql, params=()):
    db = get_db()
    cursor = db.execute(sql, params)
    db.commit()
    return cursor
