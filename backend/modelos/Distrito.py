from typing import List, Tuple, Optional, Dict
from contratos.distrito_dao import DistritoDAO
from GestionBD.Database import Database
import unicodedata

class Distrito(DistritoDAO):
    def __init__(self, db: Database) -> None:
        self.db = db

    def _normalizar(self, nombre: str) -> str:
        nombre = unicodedata.normalize('NFKD', nombre).encode('ascii', 'ignore').decode('utf-8')
        nombre = nombre.lower()
        nombre = ''.join(c for c in nombre if c.isalnum())
        return nombre

    def insertar(self, nombre_distrito: str) -> Optional[int]:
        nombre_distrito = nombre_distrito.strip().title()
        normalizado = self._normalizar(nombre_distrito)
        existentes = self.db.fetch_all("SELECT nombreDistrito FROM distrito")
        for e in existentes:
            if self._normalizar(e['nombreDistrito']) == normalizado:
                raise ValueError("Ya existe un distrito con un nombre similar.")
        query = "INSERT INTO distrito (nombreDistrito) VALUES (?)"
        if self.db.execute_query(query, (nombre_distrito,)):
            return self.db.get_last_insert_id()
        return None

    def listar(self) -> List[Tuple[int, str]]:
        registros = self.db.fetch_all("SELECT * FROM distrito ORDER BY nombreDistrito")
        resultado = []
        for r in registros:
            resultado.append((r['codDistrito'], r['nombreDistrito']))
        return resultado

    def actualizar(self, cod_distrito: int, nombre_distrito: str) -> bool:
        nombre_distrito = nombre_distrito.strip().title()
        normalizado = self._normalizar(nombre_distrito)
        existentes = self.db.fetch_all(
            "SELECT nombreDistrito FROM distrito WHERE codDistrito != ?",
            (cod_distrito,)
        )
        for e in existentes:
            if self._normalizar(e['nombreDistrito']) == normalizado:
                raise ValueError("Ya existe otro distrito con un nombre similar.")
        return self.db.execute_query(
            "UPDATE distrito SET nombreDistrito = ? WHERE codDistrito = ?",
            (nombre_distrito, cod_distrito)
        )

    def eliminar(self, cod_distrito: int) -> bool:
        resultado = self.db.execute_query("DELETE FROM distrito WHERE codDistrito = ?", (cod_distrito,))
        if not resultado:
            raise ValueError("No se puede eliminar el distrito porque tiene personal asociado.")
        return True

    def eliminar_con_dependencias(self, cod_distrito: int) -> bool:
        self.db.execute_query("DELETE FROM personal WHERE distrito_codDistrito = ?", (cod_distrito,))
        return self.db.execute_query("DELETE FROM distrito WHERE codDistrito = ?", (cod_distrito,))
    
    def obtener_por_id(self, cod_distrito: int) -> Optional[Dict]:
        return self.db.fetch_one("SELECT * FROM distrito WHERE codDistrito = ?", (cod_distrito,))