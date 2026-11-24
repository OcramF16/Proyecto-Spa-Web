from typing import List, Tuple, Optional, Dict
from contratos.paquete_dao import PaqueteDAO
from GestionBD.Database import Database
import unicodedata

class Paquete(PaqueteDAO):
    def __init__(self, db: Database) -> None:
        self.db = db

    def _normalizar(self, nombre: str) -> str:
        nombre = unicodedata.normalize('NFKD', nombre).encode('ascii', 'ignore').decode('utf-8')
        nombre = nombre.lower()
        nombre = ''.join(c for c in nombre if c.isalnum())
        return nombre

    def insertar(self, nombre: str, duracion: int,
                 descripcion: Optional[str] = None) -> Optional[int]:
        nombre = nombre.strip().title()
        normalizado = self._normalizar(nombre)
        existentes = self.db.fetch_all("SELECT nombrePaquete FROM paquete")
        for e in existentes:
            if self._normalizar(e['nombrePaquete']) == normalizado:
                raise ValueError("Ya existe un paquete con un nombre similar.")
        if duracion < 0:   # Acepta 0 como temporal
            raise ValueError("Duracion no puede ser negativa")
        query = """INSERT INTO paquete (nombrePaquete, duracionTotalMinutos, descripcion)
                   VALUES (?, ?, ?)"""
        if self.db.execute_query(query, (nombre, duracion, descripcion)):
            return self.db.get_last_insert_id()
        return None

    def listar(self) -> List[Tuple[int, str, float, int, Optional[str]]]:
        registros = self.db.fetch_all("SELECT * FROM paquete ORDER BY nombrePaquete")
        resultado = []
        for r in registros:
            resultado.append((r['idpaquete'], r['nombrePaquete'], r['precio'],
                              r['duracionTotalMinutos'], r['descripcion']))
        return resultado

    def actualizar(self, idpaquete: int, nombre: str,
                   duracion: int, descripcion: Optional[str]) -> bool:
        nombre = nombre.strip().title()
        normalizado = self._normalizar(nombre)
        existentes = self.db.fetch_all(
            "SELECT nombrePaquete FROM paquete WHERE idpaquete != ?",
            (idpaquete,)
        )
        for e in existentes:
            if self._normalizar(e['nombrePaquete']) == normalizado:
                raise ValueError("Ya existe otro paquete con un nombre similar.")
        if duracion < 0:
            raise ValueError("Duracion no puede ser negativa")
        query = """UPDATE paquete
                   SET nombrePaquete = ?, duracionTotalMinutos = ?, descripcion = ?
                   WHERE idpaquete = ?"""
        return self.db.execute_query(query, (nombre, duracion, descripcion, idpaquete))

    def eliminar(self, idpaquete: int) -> bool:
        resultado = self.db.execute_query("DELETE FROM paquete WHERE idpaquete = ?", (idpaquete,))
        if not resultado:
            raise ValueError("No se puede eliminar el paquete porque tiene ventas asociadas.")
        return True

    def eliminar_con_dependencias(self, idpaquete: int) -> bool:
        self.db.execute_query("DELETE FROM detalle_paquete WHERE paquete_idpaquete = ?", (idpaquete,))
        self.db.execute_query("DELETE FROM venta_paquete WHERE paquete_idpaquete = ?", (idpaquete,))
        return self.db.execute_query("DELETE FROM paquete WHERE idpaquete = ?", (idpaquete,))

    def obtener_por_id(self, idpaquete: int) -> Optional[Dict]:
        return self.db.fetch_one("SELECT * FROM paquete WHERE idPaquete = ?", (idpaquete,))

    def calcular_duracion_total(self, idpaquete: int) -> int:
        query = """
            SELECT COALESCE(SUM(dp.cantidad * t.duracionMinutos), 0) as total
            FROM detalle_paquete dp
            JOIN tratamiento t ON dp.tratamiento_idtratamiento = t.idtratamiento
            WHERE dp.paquete_idpaquete = ?
        """
        row = self.db.fetch_one(query, (idpaquete,))
        return row['total'] if row else 0