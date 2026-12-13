"""Acceso a SQLite usando el contexto de Flask (una conexión por petición)."""
import sqlite3

from flask import g

from config import DB_PATH


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def close_db(error=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def query_all(sql, params=()):
    return [dict(fila) for fila in get_db().execute(sql, params).fetchall()]


def query_one(sql, params=()):
    fila = get_db().execute(sql, params).fetchone()
    return dict(fila) if fila else None


def execute(sql, params=(), commit=True):
    """Ejecuta y devuelve el cursor. Si commit=False, no cierra la transacción."""
    db = get_db()
    cursor = db.execute(sql, params)
    if commit:
        db.commit()
    return cursor


def commit():
    get_db().commit()


def rollback():
    get_db().rollback()