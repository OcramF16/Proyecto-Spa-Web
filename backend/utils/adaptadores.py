"""Adaptadores para usar los modelos (que esperan GestionBD.Database) con la conexión de Flask."""
from db import get_db


class AdaptadorFlask:
    """
    Expone la interfaz mínima que esperan los modelos (Cita, VentaPaquete, ...):
    fetch_all, fetch_one, execute_query, get_last_insert_id,
    begin_transaction, commit_transaction, rollback_transaction, cursor.
    """

    def __init__(self):
        self.conn = get_db()
        self.cursor = self.conn.cursor()

    def fetch_all(self, sql, params=None):
        cur = self.conn.execute(sql, params or ())
        return [dict(r) for r in cur.fetchall()]

    def fetch_one(self, sql, params=None):
        cur = self.conn.execute(sql, params or ())
        row = cur.fetchone()
        return dict(row) if row else None

    def execute_query(self, sql, params=None, commit=True, raise_on_error=False):
        try:
            self.cursor.execute(sql, params or ())
            if commit:
                self.conn.commit()
            return True
        except Exception:
            if raise_on_error:
                raise
            return False

    def get_last_insert_id(self):
        return self.conn.execute("SELECT last_insert_rowid()").fetchone()[0]

    def begin_transaction(self):
        # SQLite en Python autocomienza al primer DML.
        pass

    def commit_transaction(self):
        self.conn.commit()

    def rollback_transaction(self):
        self.conn.rollback()