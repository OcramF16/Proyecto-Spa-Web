from typing import List, Tuple, Optional, Dict
from contratos.personal_dao import PersonalDAO
from GestionBD.Database import Database
import unicodedata

class Personal(PersonalDAO):
    def __init__(self, db: Database) -> None:
        self.db = db

    def _normalizar(self, nombre: str) -> str:
        nombre = unicodedata.normalize('NFKD', nombre).encode('ascii', 'ignore').decode('utf-8')
        nombre = nombre.lower()
        nombre = ''.join(c for c in nombre if c.isalnum())
        return nombre

    def insertar(self, nombre: str, especialidad: str, horas_semanales: int,
                 dni: str, telefono: Optional[str], direccion: Optional[str],
                 area_id: int, distrito_cod: int, tipo_empleado: str) -> Optional[int]:
        nombre = nombre.strip().title()
        especialidad = especialidad.strip().title()
        dni = dni.strip()
        telefono = telefono.strip() if telefono else None
        direccion = direccion.strip() if direccion else None

        if len(dni) != 11 or not dni.isdigit():
            raise ValueError("DNI debe tener 11 dígitos numéricos.")
        if horas_semanales < 1:
            raise ValueError("Horas semanales inválidas.")
        if tipo_empleado not in ('fijo', 'suplente'):
            raise ValueError("Tipo de empleado inválido.")

        # Validar cupo si es fijo
        if tipo_empleado == 'fijo':
            area = self.db.fetch_one("SELECT cantPersonalFijo FROM area WHERE idarea = ?", (area_id,))
            if not area:
                raise ValueError("Área no existe.")
            fijos_actuales = self.db.fetch_one(
                "SELECT COUNT(*) as total FROM personal WHERE area_idarea = ? AND tipoEmpleado = 'fijo'",
                (area_id,)
            )
            if fijos_actuales and fijos_actuales['total'] >= area['cantPersonalFijo']:
                raise ValueError(f"El área ya tiene el máximo de {area['cantPersonalFijo']} empleados fijos.")

        query = """INSERT INTO personal
                    (nombreEmpleado, especialidad, horasSemanales, dni, telefono,
                     direccion, area_idarea, distrito_codDistrito, tipoEmpleado)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)"""
        if self.db.execute_query(query, (nombre, especialidad, horas_semanales, dni,
                                         telefono, direccion, area_id, distrito_cod,
                                         tipo_empleado)):
            return self.db.get_last_insert_id()
        return None

    def listar(self) -> List[Tuple[int, str, str, int, str, Optional[str], Optional[str], int, str, int, str, str]]:
        query = """SELECT p.idEmpleado, p.nombreEmpleado, p.especialidad, p.horasSemanales,
                          p.dni, p.telefono, p.direccion,
                          p.area_idarea, a.nombreArea,
                          p.distrito_codDistrito, d.nombreDistrito, p.tipoEmpleado
                   FROM personal p
                   JOIN area a ON p.area_idarea = a.idarea
                   JOIN distrito d ON p.distrito_codDistrito = d.codDistrito
                   ORDER BY p.nombreEmpleado"""
        registros = self.db.fetch_all(query)
        resultado = []
        for r in registros:
            resultado.append((r['idEmpleado'], r['nombreEmpleado'], r['especialidad'],
                              r['horasSemanales'], r['dni'], r['telefono'],
                              r['direccion'], r['area_idarea'], r['nombreArea'],
                              r['distrito_codDistrito'], r['nombreDistrito'],
                              r['tipoEmpleado']))
        return resultado

    def actualizar(self, idempleado: int, nombre: str, especialidad: str,
                   horas_semanales: int, dni: str, telefono: Optional[str],
                   direccion: Optional[str], area_id: int, distrito_cod: int,
                   tipo_empleado: str) -> bool:
        nombre = nombre.strip().title()
        especialidad = especialidad.strip().title()
        dni = dni.strip()
        telefono = telefono.strip() if telefono else None
        direccion = direccion.strip() if direccion else None

        if len(dni) != 11 or not dni.isdigit():
            raise ValueError("DNI debe tener 11 dígitos numéricos.")
        if horas_semanales < 1:
            raise ValueError("Horas semanales inválidas.")
        if tipo_empleado not in ('fijo', 'suplente'):
            raise ValueError("Tipo de empleado inválido.")

        if tipo_empleado == 'fijo':
            area = self.db.fetch_one("SELECT cantPersonalFijo FROM area WHERE idarea = ?", (area_id,))
            if not area:
                raise ValueError("Área no existe.")
            fijos_actuales = self.db.fetch_one(
                "SELECT COUNT(*) as total FROM personal WHERE area_idarea = ? AND tipoEmpleado = 'fijo' AND idEmpleado != ?",
                (area_id, idempleado)
            )
            if fijos_actuales and fijos_actuales['total'] >= area['cantPersonalFijo']:
                raise ValueError(f"El área ya tiene el máximo de {area['cantPersonalFijo']} empleados fijos.")

        query = """UPDATE personal
                   SET nombreEmpleado = ?, especialidad = ?, horasSemanales = ?,
                       dni = ?, telefono = ?, direccion = ?,
                       area_idarea = ?, distrito_codDistrito = ?, tipoEmpleado = ?
                   WHERE idEmpleado = ?"""
        return self.db.execute_query(query, (nombre, especialidad, horas_semanales, dni,
                                             telefono, direccion, area_id, distrito_cod,
                                             tipo_empleado, idempleado))

    def eliminar(self, idempleado: int) -> bool:
        try:
            return self.db.execute_query("DELETE FROM personal WHERE idEmpleado = ?", (idempleado,))
        except Exception as e:
            raise ValueError("No se puede eliminar el empleado porque tiene asignaciones a tratamientos o áreas.")

    def eliminar_con_dependencias(self, idempleado: int) -> bool:
        self.db.execute_query("DELETE FROM tratamiento_personal WHERE personal_idEmpleado = ?", (idempleado,))
        self.db.execute_query("DELETE FROM area_suplente WHERE idEmpleado = ?", (idempleado,))
        self.db.execute_query("DELETE FROM asignacion_cita_personal WHERE personal_idEmpleado = ?", (idempleado,))
        return self.db.execute_query("DELETE FROM personal WHERE idEmpleado = ?", (idempleado,))

    def obtener_por_id(self, idempleado: int) -> Optional[Dict]:
        return self.db.fetch_one("SELECT * FROM personal WHERE idEmpleado = ?", (idempleado,))