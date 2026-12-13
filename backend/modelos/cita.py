from typing import List, Optional, Dict
from datetime import date, datetime
from contratos.cita_dao import CitaDAO
from GestionBD.Database import Database
from modelos.TablasIntermedias import MaterialTratamiento


class Cita(CitaDAO):
    ESTADOS = ('planificada', 'realizada', 'cancelada', 'no_asistio')

    def __init__(self, db: Database) -> None:
        self.db = db

    def _obtener_paquete_id_de_venta(self, venta_paquete_id: int) -> Optional[int]:
        venta = self.db.fetch_one(
            "SELECT paquete_idpaquete FROM venta_paquete WHERE idventa_paquete = ?",
            (venta_paquete_id,)
        )
        return venta['paquete_idpaquete'] if venta else None

    def _tratamiento_en_paquete(self, id_paquete: int, id_tratamiento: int) -> bool:
        row = self.db.fetch_one(
            """SELECT COUNT(*) AS total FROM detalle_paquete
               WHERE paquete_idpaquete = ? AND tratamiento_idtratamiento = ?""",
            (id_paquete, id_tratamiento)
        )
        return (row['total'] > 0) if row else False

    def _precio_tratamiento_en_paquete(self, id_paquete: int, id_tratamiento: int) -> Optional[float]:
        row = self.db.fetch_one(
            """SELECT t.precio FROM tratamiento t
               JOIN detalle_paquete dp ON dp.tratamiento_idtratamiento = t.idtratamiento
               WHERE dp.paquete_idpaquete = ? AND t.idtratamiento = ?""",
            (id_paquete, id_tratamiento)
        )
        return row['precio'] if row else None

    def _calcular_precio(self, paquete_id: Optional[int], tratamiento_id: int) -> float:
        if paquete_id is not None:
            return self._precio_tratamiento_en_paquete(paquete_id, tratamiento_id) or 0
        trat = self.db.fetch_one(
            "SELECT precio FROM tratamiento WHERE idtratamiento = ?",
            (tratamiento_id,)
        )
        return trat['precio'] if trat else 0

    def _descontar_stock(self, tratamiento_id: int, id_cita: int) -> None:
        mt = MaterialTratamiento(self.db)
        materiales = mt.obtener_materiales_por_tratamiento(tratamiento_id)
        for mat in materiales:
            if mat['stock'] < mat['cantidadNecesaria']:
                raise ValueError(
                    f"Stock insuficiente del material {mat['nombreMaterial']}. "
                    f"Disponible: {mat['stock']}, requerido: {mat['cantidadNecesaria']}"
                )
        for mat in materiales:
            self.db.execute_query(
                "UPDATE material SET stock = stock - ? WHERE idmaterial = ?",
                (mat['cantidadNecesaria'], mat['idmaterial']),
                commit=False, raise_on_error=True,
            )
            self.db.execute_query(
                """INSERT INTO material_cita (cantidadUsada, cita_idSolicitud, material_idmaterial)
                   VALUES (?, ?, ?)""",
                (mat['cantidadNecesaria'], id_cita, mat['idmaterial']),
                commit=False, raise_on_error=True,
            )

    def _devolver_stock(self, id_cita: int) -> None:
        usados = self.db.fetch_all(
            "SELECT material_idmaterial, cantidadUsada FROM material_cita WHERE cita_idSolicitud = ?",
            (id_cita,)
        )
        for u in usados:
            self.db.execute_query(
                "UPDATE material SET stock = stock + ? WHERE idmaterial = ?",
                (u['cantidadUsada'], u['material_idmaterial']),
                commit=False, raise_on_error=True,
            )
        self.db.execute_query(
            "DELETE FROM material_cita WHERE cita_idSolicitud = ?",
            (id_cita,), commit=False, raise_on_error=True,
        )

    def insertar(self, fecha, hora_cita, precio_registrado, estado,
                 observaciones, tratamiento_id, cliente_id, venta_paquete_id):
        if estado not in self.ESTADOS:
            raise ValueError("Estado no válido.")

        paquete_id = None
        if venta_paquete_id is not None:
            paquete_id = self._obtener_paquete_id_de_venta(venta_paquete_id)
            if not paquete_id:
                raise ValueError("Venta de paquete no encontrada.")
            if not self._tratamiento_en_paquete(paquete_id, tratamiento_id):
                raise ValueError("El tratamiento no pertenece al paquete seleccionado.")

        if precio_registrado == 0:
            precio_registrado = self._calcular_precio(paquete_id, tratamiento_id)
        if precio_registrado <= 0:
            raise ValueError("No se pudo calcular el precio automáticamente.")

        self.db.begin_transaction()
        try:
            self.db.execute_query(
                """INSERT INTO cita
                   (fecha, horaCita, precioRegistrado, estado, observaciones,
                    tratamiento_idtratamiento, cliente_idcliente, idventa_paquete)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (fecha.isoformat(), hora_cita.isoformat(), precio_registrado,
                 estado, observaciones, tratamiento_id, cliente_id, venta_paquete_id),
                commit=False, raise_on_error=True,
            )
            id_cita = self.db.get_last_insert_id()

            # Solo descontar stock si la cita es individual Y está realizada.
            # Las citas de paquete ya descontaron stock al vender el paquete.
            if estado == 'realizada' and venta_paquete_id is None:
                self._descontar_stock(tratamiento_id, id_cita)

            self.db.commit_transaction()
            return id_cita
        except Exception:
            self.db.rollback_transaction()
            raise

    def listar(self) -> List:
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
            resultado.append((
                r['idSolicitud'], fecha, hora, r['precioRegistrado'],
                r['estado'], r['observaciones'],
                r['tratamiento_idtratamiento'], r['nombreTratamiento'],
                r['cliente_idcliente'], r['nombreCliente'],
                r['idventa_paquete'], r['nombrePaquete'],
            ))
        return resultado

    def actualizar(self, idsolicitud, fecha, hora_cita, precio_registrado,
                   estado, observaciones, tratamiento_id, cliente_id, venta_paquete_id):
        if estado not in self.ESTADOS:
            raise ValueError("Estado no válido.")

        anterior = self.db.fetch_one(
            """SELECT estado, idventa_paquete FROM cita WHERE idSolicitud = ?""",
            (idsolicitud,)
        )
        if not anterior:
            raise ValueError("Cita no encontrada.")

        paquete_id = None
        if venta_paquete_id is not None:
            paquete_id = self._obtener_paquete_id_de_venta(venta_paquete_id)
            if not paquete_id:
                raise ValueError("Venta de paquete no encontrada.")
            if not self._tratamiento_en_paquete(paquete_id, tratamiento_id):
                raise ValueError("El tratamiento no pertenece al paquete seleccionado.")

        if precio_registrado == 0:
            precio_registrado = self._calcular_precio(paquete_id, tratamiento_id)
        if precio_registrado <= 0:
            raise ValueError("No se pudo calcular el precio automáticamente.")

        self.db.begin_transaction()
        try:
            self.db.execute_query(
                """UPDATE cita
                   SET fecha=?, horaCita=?, precioRegistrado=?, estado=?,
                       observaciones=?, tratamiento_idtratamiento=?,
                       cliente_idcliente=?, idventa_paquete=?
                   WHERE idSolicitud=?""",
                (fecha.isoformat(), hora_cita.isoformat(), precio_registrado,
                 estado, observaciones, tratamiento_id, cliente_id,
                 venta_paquete_id, idsolicitud),
                commit=False, raise_on_error=True,
            )

            era_realizada = anterior['estado'] == 'realizada'
            era_individual = anterior['idventa_paquete'] is None
            es_realizada = estado == 'realizada'
            es_individual = venta_paquete_id is None

            if es_realizada and not era_realizada and es_individual:
                self._descontar_stock(tratamiento_id, idsolicitud)
            elif era_realizada and not es_realizada and era_individual:
                self._devolver_stock(idsolicitud)

            self.db.commit_transaction()
            return True
        except Exception:
            self.db.rollback_transaction()
            raise

    def eliminar(self, idsolicitud: int) -> bool:
        return self.db.execute_query(
            "DELETE FROM cita WHERE idSolicitud = ?", (idsolicitud,), raise_on_error=True
        )

    def obtener_por_id(self, idsolicitud: int) -> Optional[Dict]:
        return self.db.fetch_one("SELECT * FROM cita WHERE idSolicitud = ?", (idsolicitud,))