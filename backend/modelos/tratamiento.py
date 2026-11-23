from typing import List, Tuple, Optional, Dict
from contratos.tratamiento_dao import TratamientoDAO
from GestionBD.Database import Database
import unicodedata

class Tratamiento(TratamientoDAO):
    def __init__(self, db: Database) -> None:
        self.db = db

    def _normalizar(self, nombre: str) -> str:
        nombre = unicodedata.normalize('NFKD', nombre).encode('ascii', 'ignore').decode('utf-8')
        nombre = nombre.lower()
        nombre = ''.join(c for c in nombre if c.isalnum())
        return nombre

    def insertar(self, nombre: str, descripcion: Optional[str], duracion: int,
                 frecuencia_mensual: int, cod_categoria: int) -> Optional[int]:
        nombre = nombre.strip().title()
        normalizado = self._normalizar(nombre)
        existentes = self.db.fetch_all("SELECT nombreTratamiento FROM tratamiento")
        for e in existentes:
            if self._normalizar(e['nombreTratamiento']) == normalizado:
                raise ValueError("Ya existe un tratamiento con un nombre similar.")
        if duracion < 1:
            raise ValueError("Duracion debe ser mayor a 1")
        query = """INSERT INTO tratamiento
                    (nombreTratamiento, descripcion, duracionMinutos,
                     frecuenciaMensual, categoria_codCategoria)
                   VALUES (?, ?, ?, ?, ?)"""
        if self.db.execute_query(query, (nombre, descripcion, duracion,
                                         frecuencia_mensual, cod_categoria)):
            return self.db.get_last_insert_id()
        return None

    def listar(self) -> List[Tuple[int, str, Optional[str], int, float, int, int, str]]:
        query = """SELECT t.idtratamiento, t.nombreTratamiento, t.descripcion,
                          t.duracionMinutos, t.precio, t.frecuenciaMensual,
                          t.categoria_codCategoria, c.nombreCategoria
                   FROM tratamiento t
                   JOIN categoria c ON t.categoria_codCategoria = c.codCategoria
                   ORDER BY t.nombreTratamiento"""
        registros = self.db.fetch_all(query)
        resultado = []
        for r in registros:
            resultado.append((r['idtratamiento'], r['nombreTratamiento'],
                              r['descripcion'], r['duracionMinutos'], r['precio'],
                              r['frecuenciaMensual'], r['categoria_codCategoria'],
                              r['nombreCategoria']))
        return resultado

    def actualizar(self, idtratamiento: int, nombre: str, descripcion: Optional[str],
                   duracion: int, frecuencia_mensual: int, cod_categoria: int) -> bool:
        nombre = nombre.strip().title()
        normalizado = self._normalizar(nombre)
        existentes = self.db.fetch_all(
            "SELECT nombreTratamiento FROM tratamiento WHERE idtratamiento != ?",
            (idtratamiento,)
        )
        for e in existentes:
            if self._normalizar(e['nombreTratamiento']) == normalizado:
                raise ValueError("Ya existe otro tratamiento con un nombre similar.")
        if duracion < 1:
            raise ValueError("Duracion debe ser mayor a 1")
        query = """UPDATE tratamiento
                   SET nombreTratamiento = ?, descripcion = ?, duracionMinutos = ?,
                       frecuenciaMensual = ?, categoria_codCategoria = ?
                   WHERE idtratamiento = ?"""
        return self.db.execute_query(query, (nombre, descripcion, duracion,
                                             frecuencia_mensual, cod_categoria, idtratamiento))

    def eliminar(self, idtratamiento: int) -> bool:
        resultado = self.db.execute_query("DELETE FROM tratamiento WHERE idtratamiento = ?", (idtratamiento,))
        if not resultado:
            raise ValueError("No se puede eliminar el tratamiento porque tiene materiales, personal, paquetes o citas asociados.")
        return True

    def eliminar_con_dependencias(self, idtratamiento: int) -> bool:
        self.db.execute_query("DELETE FROM material_tratamiento WHERE tratamiento_idtratamiento = ?", (idtratamiento,))
        self.db.execute_query("DELETE FROM tratamiento_personal WHERE tratamiento_idtratamiento = ?", (idtratamiento,))
        self.db.execute_query("DELETE FROM detalle_paquete WHERE tratamiento_idtratamiento = ?", (idtratamiento,))
        self.db.execute_query("DELETE FROM cita WHERE tratamiento_idtratamiento = ?", (idtratamiento,))
        return self.db.execute_query("DELETE FROM tratamiento WHERE idtratamiento = ?", (idtratamiento,))
    
    def obtener_por_id(self, idtratamiento: int) -> Optional[Dict]:
        return self.db.fetch_one("SELECT * FROM tratamiento WHERE idtratamiento = ?",
                                 (idtratamiento,))

    def asignar_personal(self, idtratamiento: int, idempleado:int) -> bool:
        emp = self.db.fetch_one("SELECT tipoEmpleado FROM personal WHERE idEmpleado = ?", (idempleado,))
        if not emp or emp['tipoEmpleado'] != 'fijo':
            raise ValueError("El personal debe ser fijo")
        query = "INSERT INTO tratamiento_personal (personal_idEmpleado, tratamiento_idtratamiento) VALUES (?, ?)"
        return self.db.execute_query(query, (idempleado, idtratamiento))

    def eliminar_personal_asignado(self, idtratamiento: int, idempleado:int) -> bool:
        query = "DELETE FROM tratamiento_personal WHERE personal_idEmpleado = ? AND tratamiento_idtratamiento = ?"
        return self.db.execute_query(query, (idempleado, idtratamiento))

    def listar_personal_asignado(self, idtratamiento: int) -> List[Dict]:
        query = """SELECT p.* FROM personal p
                    JOIN tratamiento_personal tp ON p.idEmpleado = tp.personal_idEmpleado
                    WHERE tp.tratamiento_idtratamiento = ? AND p.tipoEmpleado = 'fijo'
                    ORDER BY p.nombreEmpleado"""
        return self.db.fetch_all(query, (idtratamiento,))

    def actualizar_precio(self, idtratamiento: int) -> None:
        query = """
            UPDATE tratamiento
            SET precio = (
                SELECT COALESCE(SUM(mt.cantidadNecesaria * m.precioUnidad), 0)
                FROM material_tratamiento mt
                JOIN material m ON mt.material_idmaterial = m.idmaterial
                WHERE mt.tratamiento_idtratamiento = ?
            )
            WHERE idtratamiento = ?
        """
        self.db.execute_query(query, (idtratamiento, idtratamiento))