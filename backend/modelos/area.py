from typing import List, Tuple, Optional, Dict
from contratos.area_dao import AreaDAO
from GestionBD.Database import Database

class Area(AreaDAO):
    def __init__(self, db: Database):
        self.db = db

    def insertar(self, nombre_area: str, cant_personal_fijo: int) -> Optional[int]:
        if cant_personal_fijo < 1:
            raise ValueError("Cantidad de personal fijo debe ser al menos 1")
        query = "INSERT INTO area (nombreArea, cantPersonalFijo) VALUES (?, ?)"
        if self.db.execute_query(query, (nombre_area, cant_personal_fijo)):
            return self.db.get_last_insert_id()
        return None

    def listar(self) -> List[Tuple[int, str, int]]:
        registros = self.db.fetch_all("SELECT * FROM area ORDER BY nombreArea")
        resultado = []
        for r in registros:
            resultado.append((r['idarea'], r['nombreArea'], r['cantPersonalFijo']))
        return resultado

    def actualizar(self, idarea: int, nombre_area: str, cant_personal_fijo: int) -> bool:
        if cant_personal_fijo < 1:
            raise ValueError("Cantidad de personal fijo debe ser al menos 1")
        fijos_actuales = self.db.fetch_one(
            "SELECT COUNT(*) as total FROM personal WHERE area_idarea = ? AND tipoEmpleado = 'fijo'",
            (idarea,)
        )
        total_fijos = fijos_actuales['total'] if fijos_actuales else 0
        if total_fijos > cant_personal_fijo:
            raise ValueError(
                f"No se puede reducir el límite a {cant_personal_fijo} porque actualmente hay {total_fijos} empleados fijos. "
                "Elimine o reasigne empleados antes de bajar el límite."
            )
        query = "UPDATE area SET nombreArea=?, cantPersonalFijo=? WHERE idarea=?"
        return self.db.execute_query(query, (nombre_area, cant_personal_fijo, idarea))

    def eliminar(self, idarea: int) -> bool:
        resultado = self.db.execute_query("DELETE FROM area WHERE idarea = ?", (idarea,))
        if not resultado:
            raise ValueError("No se puede eliminar el área porque tiene personal asociado.")
        return True

    def eliminar_con_dependencias(self, idarea: int) -> bool:
        self.db.execute_query("DELETE FROM personal WHERE area_idarea = ?", (idarea,))
        self.db.execute_query("DELETE FROM area_suplente WHERE idarea = ?", (idarea,))
        return self.db.execute_query("DELETE FROM area WHERE idarea = ?", (idarea,))

    def obtener_por_id(self, idarea: int) -> Optional[Dict]:
        return self.db.fetch_one("SELECT * FROM area WHERE idarea = ?", (idarea,))

    def obtener_personal_fijo(self, idarea: int) -> List[Dict]:
        query = """SELECT p.* FROM personal p
                    WHERE p.area_idarea = ? AND p.tipoEmpleado = 'fijo'
                    ORDER BY p.nombreEmpleado"""
        return self.db.fetch_all(query, (idarea,))

    def obtener_suplentes(self, idarea: int) -> List[Dict]:
        query = """SELECT p.*, a.observaciones FROM personal p
                    JOIN area_suplente a ON p.idEmpleado = a.idEmpleado
                    WHERE a.idarea = ? AND p.tipoEmpleado = 'suplente'
                    ORDER BY p.nombreEmpleado"""
        return self.db.fetch_all(query, (idarea,))

    def contar_personal_fijo(self, idarea: int) -> int:
        query = "SELECT COUNT(*) as total FROM personal WHERE area_idarea = ? AND tipoEmpleado = 'fijo'"
        row = self.db.fetch_one(query, (idarea,))
        return row['total'] if row else 0