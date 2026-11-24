from typing import List, Tuple, Optional, Dict
from contratos.categoria_dao import CategoriaDAO
from GestionBD.Database import Database
import unicodedata

class Categoria(CategoriaDAO):
    def __init__(self, db: Database) -> None:
        self.db = db

    def _normalizar(self, nombre: str) -> str:
        nombre = unicodedata.normalize('NFKD', nombre).encode('ascii', 'ignore').decode('utf-8')
        nombre = nombre.lower()
        nombre = ''.join(c for c in nombre if c.isalnum())
        return nombre

    def insertar(self, nombre_categoria: str) -> Optional[int]:
        nombre_categoria = nombre_categoria.strip().title()
        normalizado = self._normalizar(nombre_categoria)
        existentes = self.db.fetch_all("SELECT nombreCategoria FROM categoria")
        for e in existentes:
            if self._normalizar(e['nombreCategoria']) == normalizado:
                raise ValueError("Ya existe una categoría con un nombre similar.")
        query = "INSERT INTO categoria (nombreCategoria) VALUES (?)"
        if self.db.execute_query(query, (nombre_categoria,)):
            return self.db.get_last_insert_id()
        return None

    def listar(self) -> List[Tuple[int, str]]:
        registros = self.db.fetch_all("SELECT * FROM categoria ORDER BY nombreCategoria")
        resultado = []
        for r in registros:
            resultado.append((r['codCategoria'], r['nombreCategoria']))
        return resultado

    def actualizar(self, cod_categoria: int, nombre_categoria: str) -> bool:
        nombre_categoria = nombre_categoria.strip().title()
        normalizado = self._normalizar(nombre_categoria)
        existentes = self.db.fetch_all(
            "SELECT nombreCategoria FROM categoria WHERE codCategoria != ?",
            (cod_categoria,)
        )
        for e in existentes:
            if self._normalizar(e['nombreCategoria']) == normalizado:
                raise ValueError("Ya existe otra categoría con un nombre similar.")
        return self.db.execute_query(
            "UPDATE categoria SET nombreCategoria = ? WHERE codCategoria = ?",
            (nombre_categoria, cod_categoria)
        )

    def eliminar(self, cod_categoria: int) -> bool:
        resultado = self.db.execute_query("DELETE FROM categoria WHERE codCategoria = ?", (cod_categoria,))
        if not resultado:
            raise ValueError("No se puede eliminar la categoría porque tiene tratamientos asociados.")
        return True

    def eliminar_con_dependencias(self, cod_categoria: int) -> bool:
        self.db.execute_query("DELETE FROM tratamiento WHERE categoria_codCategoria = ?", (cod_categoria,))
        return self.db.execute_query("DELETE FROM categoria WHERE codCategoria = ?", (cod_categoria,))
    
    def obtener_por_id(self, cod_categoria: int) -> Optional[Dict]:
        return self.db.fetch_one("SELECT * FROM categoria WHERE codCategoria = ?", (cod_categoria,))