from typing import List, Tuple, Optional, Dict
from datetime import date, datetime
from contratos.cita_dao import CitaDAO
from GestionBD.Database import Database
from modelos.TablasIntermedias import MaterialTratamiento, MaterialCita

class Cita(CitaDAO):
    def __init__(self, db: Database) -> None:
        self.db = db

    def _obtener_paquete_id_de_venta(self, venta_paquete_id: int) -> Optional[int]:
        venta = self.db.fetch_one(
            "SELECT paquete_idpaquete FROM venta_paquete WHERE idventa_paquete = ?",
            (venta_paquete_id,)
        )
        return venta['paquete_idpaquete'] if venta else None

    def _tratamiento_en_paquete(self, id_paquete: int, id_tratamiento: int) -> bool:
        query = """SELECT COUNT(*) as total FROM detalle_paquete
                   WHERE paquete_idpaquete = ? AND tratamiento_idtratamiento = ?"""
        row = self.db.fetch_one(query, (id_paquete, id_tratamiento))
        return row['total'] > 0 if row else False

    def insertar(self, fecha: date, hora_cita: datetime, precio_registrado: float,
                 estado: str, observaciones: Optional[str],
                 tratamiento_id: int, cliente_id: int,
                 venta_paquete_id: Optional[int]) -> Optional[int]:
        # Calcular precio automático si es 0
        if precio_registrado == 0:
            if venta_paquete_id is not None:
                paquete_id = self._obtener_paquete_id_de_venta(venta_paquete_id)
                if paquete_id:
                    paq = self.db.fetch_one("SELECT precio FROM paquete WHERE idpaquete = ?", (paquete_id,))
                    if paq:
                        precio_registrado = paq['precio']
            else:
                trat = self.db.fetch_one("SELECT precio FROM tratamiento WHERE idtratamiento = ?", (tratamiento_id,))
                if trat:
                    precio_registrado = trat['precio']

        if precio_registrado <= 0:
            raise ValueError("No se pudo calcular el precio automáticamente. Verifique que el tratamiento o paquete tenga precio válido.")
        if estado not in ('planificada', 'realizada', 'cancelada', 'no_asistio'):
            raise ValueError("Estado no valido")

        if venta_paquete_id is not None:
            paquete_id = self._obtener_paquete_id_de_venta(venta_paquete_id)
            if not paquete_id:
                raise ValueError("Venta de paquete no encontrada.")
            if not self._tratamiento_en_paquete(paquete_id, tratamiento_id):
                raise ValueError("El tratamiento no pertenece al paquete seleccionado.")

        self.db.begin_transaction()
        try:
            # Validar stock y descontar si es cita individual (sin importar estado)
            if venta_paquete_id is None:
                mt = MaterialTratamiento(self.db)
                materiales = mt.obtener_materiales_por_tratamiento(tratamiento_id)
                for mat in materiales:
                    if mat['stock'] < mat['cantidadNecesaria']:
                        raise ValueError(f"Stock insuficiente del material {mat['nombreMaterial']}. Disponible: {mat['stock']}, requerido: {mat['cantidadNecesaria']}")
                    update_query = "UPDATE material SET stock = stock - ? WHERE idmaterial = ?"
                    self.db.cursor.execute(update_query, (mat['cantidadNecesaria'], mat['idmaterial']))

            # Insertar cita
            query = """INSERT INTO cita
                        (fecha, horaCita, precioRegistrado, estado, observaciones,
                         tratamiento_idtratamiento, cliente_idcliente, idventa_paquete)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?)"""
            if not self.db.execute_query(query, (fecha.isoformat(), hora_cita.isoformat(),
                                             precio_registrado, estado, observaciones,
                                             tratamiento_id, cliente_id, venta_paquete_id),
                                         commit=False):
                raise Exception("Error al insertar cita")
            id_cita = self.db.get_last_insert_id()

            # Si la cita es realizada, registrar uso de materiales
            if estado == 'realizada':
                mc = MaterialCita(self.db)
                mt = MaterialTratamiento(self.db)
                materiales = mt.obtener_materiales_por_tratamiento(tratamiento_id)
                for mat in materiales:
                    mc.registrar_uso(id_cita, mat['idmaterial'], mat['cantidadNecesaria'])

            self.db.commit_transaction()
            return id_cita
        except Exception as e:
            self.db.rollback_transaction()
            raise e

    def listar(self) -> List[Tuple[int, date, datetime, float, str, Optional[str],
                                   int, str, int, str, Optional[int], Optional[str]]]:
        query = """SELECT c.idSolicitud, c.fecha, c.horaCita, c.precioRegistrado,
                          c.estado, c.observaciones,
                          c.tratamiento_idtratamiento, t.nombreTratamiento,
                          c.cliente_idcliente, cli.nombreCliente,
                          c.idventa_paquete, p.nombrePaquete
                   FROM cita c
                   JOIN tratamiento t ON c.tratamiento_idtratamiento = t.idtratamiento
                   JOIN cliente cli ON c.cliente_idcliente = cli.idcliente
                   LEFT JOIN venta_paquete v ON c.idventa_paquete = v.idventa_paquete
                   LEFT JOIN paquete p ON v.paquete_idpaquete = p.idpaquete
                   ORDER BY c.fecha DESC, c.horaCita DESC"""
        registros = self.db.fetch_all(query)
        resultado = []
        for r in registros:
            fecha = date.fromisoformat(r['fecha']) if isinstance(r['fecha'], str) else r['fecha']
            hora = datetime.fromisoformat(r['horaCita']) if isinstance(r['horaCita'], str) else r['horaCita']
            resultado.append((r['idSolicitud'], fecha, hora, r['precioRegistrado'],
                              r['estado'], r['observaciones'],
                              r['tratamiento_idtratamiento'], r['nombreTratamiento'],
                              r['cliente_idcliente'], r['nombreCliente'],
                              r['idventa_paquete'], r['nombrePaquete']))
        return resultado

    def actualizar(self, idsolicitud: int, fecha: date, hora_cita: datetime,
                   precio_registrado: float, estado: str,
                   observaciones: Optional[str], tratamiento_id: int,
                   cliente_id: int, venta_paquete_id: Optional[int]) -> bool:
        if precio_registrado <= 0:
            raise ValueError("Precio debe ser mayor a 0")
        if estado not in ('planificada', 'realizada', 'cancelada', 'no_asistio'):
            raise ValueError("Estado no valido")
        query = """UPDATE cita
                   SET fecha = ?, horaCita = ?, precioRegistrado = ?, estado = ?,
                       observaciones = ?, tratamiento_idtratamiento = ?,
                       cliente_idcliente = ?, idventa_paquete = ?
                   WHERE idSolicitud = ?"""
        return self.db.execute_query(query, (fecha.isoformat(), hora_cita.isoformat(),
                                             precio_registrado, estado, observaciones,
                                             tratamiento_id, cliente_id,
                                             venta_paquete_id, idsolicitud))

    def eliminar(self, idsolicitud: int) -> bool:
        return self.db.execute_query("DELETE FROM cita WHERE idSolicitud = ?",
                                     (idsolicitud,))

    def obtener_por_id(self, idsolicitud: int) -> Optional[Dict]:
        return self.db.fetch_one("SELECT * FROM cita WHERE idSolicitud = ?",
                                 (idsolicitud,))