from typing import List, Dict
from GestionBD.Database import Database

class TratamientoPersonal:
    def __init__(self, db: Database):
        self.db = db

    def asignar(self, id_empleado: int, id_tratamiento: int) -> bool:
        query = "INSERT INTO tratamiento_personal (personal_idEmpleado, tratamiento_idtratamiento) VALUES (?, ?)"
        return self.db.execute_query(query, (id_empleado, id_tratamiento))

    def eliminar_asignacion(self, id_empleado: int, id_tratamiento: int) -> bool:
        query = "DELETE FROM tratamiento_personal WHERE personal_idEmpleado = ? AND tratamiento_idtratamiento = ?"
        return self.db.execute_query(query, (id_empleado, id_tratamiento))

    def listar_por_tratamiento(self, id_tratamiento: int) -> List[Dict]:
        query = """SELECT p.* FROM personal p
                    JOIN tratamiento_personal tp ON p.idEmpleado = tp.personal_idEmpleado
                    WHERE tp.tratamiento_idtratamiento = ?"""
        return self.db.fetch_all(query, (id_tratamiento,))

    def eliminar_todas_por_tratamiento(self, id_tratamiento: int) -> bool:
        query = "DELETE FROM tratamiento_personal WHERE tratamiento_idtratamiento = ?"
        return self.db.execute_query(query, (id_tratamiento,))

class AreaSuplente:
    def __init__(self, db: Database):
        self.db = db

    def asignar(self, id_area: int, id_empleado: int, observaciones: str = None) -> bool:
        query = "INSERT INTO area_suplente (idarea, idEmpleado, observaciones) VALUES (?, ?, ?)"
        return self.db.execute_query(query, (id_area, id_empleado, observaciones))

    def eliminar_asignacion(self, id_area: int, id_empleado: int) -> bool:
        query = "DELETE FROM area_suplente WHERE idarea = ? AND idEmpleado = ?"
        return self.db.execute_query(query, (id_area, id_empleado))

    def listar_por_area(self, id_area: int) -> List[Dict]:
        query = """SELECT p.*, a.observaciones FROM personal p
                    JOIN area_suplente a ON p.idEmpleado = a.idEmpleado
                    WHERE a.idarea = ?"""
        return self.db.fetch_all(query, (id_area,))

class MaterialTratamiento:
    def __init__(self, db: Database):
        self.db = db

    def asignar(self, id_tratamiento: int, id_material: int, cantidad: float) -> bool:
        if cantidad <= 0:
            raise ValueError("Cantidad debe ser mayor a 0")
        query = "INSERT INTO material_tratamiento (cantidadNecesaria, tratamiento_idtratamiento, material_idmaterial) VALUES (?, ?, ?)"
        return self.db.execute_query(query, (cantidad, id_tratamiento, id_material))

    def eliminar_asignacion(self, id_tratamiento: int, id_material: int) -> bool:
        query = "DELETE FROM material_tratamiento WHERE tratamiento_idtratamiento = ? AND material_idmaterial = ?"
        return self.db.execute_query(query, (id_tratamiento, id_material))

    def listar_por_tratamiento(self, id_tratamiento: int) -> List[Dict]:
        query = """SELECT m.*, mt.cantidadNecesaria FROM material m
                    JOIN material_tratamiento mt ON m.idmaterial = mt.material_idmaterial
                    WHERE mt.tratamiento_idtratamiento = ?"""
        return self.db.fetch_all(query, (id_tratamiento,))

    def obtener_materiales_por_tratamiento(self, id_tratamiento: int) -> List[Dict]:
        query = """SELECT m.idmaterial, m.nombreMaterial, mt.cantidadNecesaria, m.stock 
                   FROM material_tratamiento mt
                   JOIN material m ON mt.material_idmaterial = m.idmaterial
                   WHERE mt.tratamiento_idtratamiento = ?"""
        return self.db.fetch_all(query, (id_tratamiento,))

    def eliminar_todas_por_tratamiento(self, id_tratamiento: int) -> bool:
        query = "DELETE FROM material_tratamiento WHERE tratamiento_idtratamiento = ?"
        return self.db.execute_query(query, (id_tratamiento,))

class DetallePaquete:
    def __init__(self, db: Database):
        self.db = db

    def agregar_detalle(self, id_paquete: int, id_tratamiento: int, orden: int, cantidad: int = 1) -> bool:
        if orden < 1:
            raise ValueError("Orden debe ser mayor a 1")
        if cantidad < 1:
            raise ValueError("Cantidad debe ser mayor a 0")
        query = """INSERT INTO detalle_paquete (orden, cantidad, paquete_idpaquete, tratamiento_idtratamiento)
                    VALUES (?, ?, ?, ?)"""
        return self.db.execute_query(query, (orden, cantidad, id_paquete, id_tratamiento))

    def eliminar_detalle(self, id_paquete: int, id_tratamiento: int) -> bool:
        query = "DELETE FROM detalle_paquete WHERE paquete_idpaquete = ? AND tratamiento_idtratamiento = ?"
        return self.db.execute_query(query, (id_paquete, id_tratamiento))

    def listar_por_paquete(self, id_paquete: int) -> List[Dict]:
        query = """SELECT t.*, dp.orden, dp.cantidad FROM tratamiento t
                    JOIN detalle_paquete dp ON t.idtratamiento = dp.tratamiento_idtratamiento
                    WHERE dp.paquete_idpaquete = ? ORDER BY dp.orden"""
        return self.db.fetch_all(query, (id_paquete,))

    def obtener_materiales_por_paquete(self, id_paquete: int) -> List[Dict]:
        query = """SELECT m.idmaterial, m.nombreMaterial,
                          SUM(dp.cantidad * mt.cantidadNecesaria) as cantidadTotal,
                          m.stock
                   FROM detalle_paquete dp
                   JOIN tratamiento t ON dp.tratamiento_idtratamiento = t.idtratamiento
                   JOIN material_tratamiento mt ON t.idtratamiento = mt.tratamiento_idtratamiento
                   JOIN material m ON mt.material_idmaterial = m.idmaterial
                   WHERE dp.paquete_idpaquete = ? 
                   GROUP BY m.idmaterial"""
        return self.db.fetch_all(query, (id_paquete,))

class AsignacionCitaPersonal:
    def __init__(self, db: Database):
        self.db = db

    def asignar(self, id_cita: int, id_empleado: int, rol: str = None, observaciones: str = None) -> bool:
        query = "INSERT INTO asignacion_cita_personal (rol, observaciones, cita_idSolicitud, personal_idEmpleado) VALUES (?, ?, ?, ?)"
        return self.db.execute_query(query, (rol, observaciones, id_cita, id_empleado))

    def eliminar_asignacion(self, id_cita: int, id_empleado: int) -> bool:
        query = "DELETE FROM asignacion_cita_personal WHERE cita_idSolicitud = ? AND personal_idEmpleado = ?"
        return self.db.execute_query(query, (id_cita, id_empleado))

    def listar_por_cita(self, id_cita: int) -> List[Dict]:
        query = """SELECT p.*, acp.rol, acp.observaciones FROM personal p
                    JOIN asignacion_cita_personal acp ON p.idEmpleado = acp.personal_idEmpleado
                    WHERE acp.cita_idSolicitud = ?"""
        return self.db.fetch_all(query, (id_cita,))

class MaterialCita:
    def __init__(self, db: Database):
        self.db = db

    def registrar_uso(self, id_cita: int, id_material: int, cantidad: float) -> bool:
        if cantidad < 0:
            raise ValueError("Cantidad debe ser mayor a 0")
        query = "INSERT INTO material_cita (cantidadUsada, cita_idSolicitud, material_idmaterial) VALUES (?, ?, ?)"
        return self.db.execute_query(query, (cantidad, id_cita, id_material))

    def eliminar_registro(self, id_cita: int, id_material: int) -> bool:
        query = "DELETE FROM material_cita WHERE cita_idSolicitud = ? AND material_idmaterial = ?"
        return self.db.execute_query(query, (id_cita, id_material))

    def listar_por_cita(self, id_cita: int) -> List[Dict]:
        query = """SELECT m.* , mc.cantidadUsada FROM material m
                    JOIN material_cita mc ON m.idmaterial = mc.material_idmaterial
                    WHERE mc.cita_idSolicitud = ?"""
        return self.db.fetch_all(query, (id_cita,))