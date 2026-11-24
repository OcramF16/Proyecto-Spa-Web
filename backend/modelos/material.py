from typing import List, Tuple, Optional, Dict
from contratos.material_dao import MaterialDAO
from GestionBD.Database import Database
import unicodedata

class Material(MaterialDAO):
    def __init__(self, db: Database) -> None:
        self.db = db

    def _normalizar(self, nombre: str) -> str:
        nombre = unicodedata.normalize('NFKD', nombre).encode('ascii', 'ignore').decode('utf-8')
        nombre = nombre.lower()
        nombre = ''.join(c for c in nombre if c.isalnum())
        return nombre

    def insertar(self, nombre_material: str, unidad: str, stock: float, precio_unidad: float) -> Optional[int]:
        nombre_material = nombre_material.strip().title()
        normalizado = self._normalizar(nombre_material)
        existentes = self.db.fetch_all("SELECT nombreMaterial FROM material")
        for e in existentes:
            if self._normalizar(e['nombreMaterial']) == normalizado:
                raise ValueError("Ya existe un material con un nombre similar.")
        if stock < 0:
            raise ValueError("El stock no puede ser menor que 0")
        if precio_unidad < 0:
            raise ValueError("El precio no puede ser menor que 0")
        query = "INSERT INTO material (nombreMaterial, unidad, stock, precioUnidad) VALUES (?, ?, ?, ?)"
        if self.db.execute_query(query, (nombre_material, unidad, stock, precio_unidad)):
            return self.db.get_last_insert_id()
        return None

    def listar(self) -> List[Tuple[int, str, str, float, float]]:
        registros = self.db.fetch_all("SELECT * FROM material ORDER BY nombreMaterial")
        resultado = []
        for r in registros:
            resultado.append((r['idmaterial'], r['nombreMaterial'], r['unidad'], r['stock'], r['precioUnidad']))
        return resultado

    def actualizar(self, idmaterial: int, nombre_material: str, unidad: str, stock: float, precio_unidad: float) -> bool:
        nombre_material = nombre_material.strip().title()
        normalizado = self._normalizar(nombre_material)
        existentes = self.db.fetch_all(
            "SELECT nombreMaterial FROM material WHERE idmaterial != ?",
            (idmaterial,)
        )
        for e in existentes:
            if self._normalizar(e['nombreMaterial']) == normalizado:
                raise ValueError("Ya existe otro material con un nombre similar.")
        if stock < 0:
            raise ValueError("El stock no puede ser menor que 0")
        if precio_unidad < 0:
            raise ValueError("El precio no puede ser menor que 0")
        query = "UPDATE material SET nombreMaterial = ?, unidad = ?, stock = ?, precioUnidad = ? WHERE idmaterial = ?"
        return self.db.execute_query(query, (nombre_material, unidad, stock, precio_unidad, idmaterial))

    def eliminar(self, idmaterial: int) -> bool:
        resultado = self.db.execute_query("DELETE FROM material WHERE idmaterial = ?", (idmaterial,))
        if not resultado:
            raise ValueError("No se puede eliminar el material porque está asignado a tratamientos o citas.")
        return True

    def eliminar_con_dependencias(self, idmaterial: int) -> bool:
        self.db.execute_query("DELETE FROM material_tratamiento WHERE material_idmaterial = ?", (idmaterial,))
        self.db.execute_query("DELETE FROM material_cita WHERE material_idmaterial = ?", (idmaterial,))
        return self.db.execute_query("DELETE FROM material WHERE idmaterial = ?", (idmaterial,))
    
    def obtener_por_id(self, idmaterial: int) -> Optional[Dict]:
        return self.db.fetch_one("SELECT * FROM material WHERE idmaterial = ?", (idmaterial,))
    
    def aumentar_stock(self, idmaterial: int, cantidad: float) -> bool:
        if cantidad <= 0:
            raise ValueError("La cantidad a aumentar debe ser mayor que 0.")
        query = "UPDATE material SET stock = stock + ? WHERE idmaterial = ?"
        return self.db.execute_query(query, (cantidad, idmaterial))