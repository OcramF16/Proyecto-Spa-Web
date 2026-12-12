from typing import List, Optional, Dict
from datetime import date, datetime, time
from contratos.venta_paquete_dao import VentaPaqueteDAO
from GestionBD.Database import Database


class VentaPaquete(VentaPaqueteDAO):
    def __init__(self, db: Database) -> None:
        self.db = db

    def _materiales_del_paquete(self, paquete_id: int) -> List[Dict]:
        return self.db.fetch_all(
            """SELECT m.idmaterial, m.nombreMaterial, m.stock,
                      SUM(mt.cantidadNecesaria * dp.cantidad) AS cantidadTotal
               FROM detalle_paquete dp
               JOIN material_tratamiento mt
                 ON mt.tratamiento_idtratamiento = dp.tratamiento_idtratamiento
               JOIN material m ON mt.material_idmaterial = m.idmaterial
               WHERE dp.paquete_idpaquete = ?
               GROUP BY m.idmaterial""",
            (paquete_id,)
        )

    def _detalles_con_precio(self, paquete_id: int) -> List[Dict]:
        return self.db.fetch_all(
            """SELECT dp.tratamiento_idtratamiento, dp.cantidad, dp.orden, t.precio
               FROM detalle_paquete dp
               JOIN tratamiento t ON dp.tratamiento_idtratamiento = t.idtratamiento
               WHERE dp.paquete_idpaquete = ?
               ORDER BY dp.orden""",
            (paquete_id,)
        )

    def insertar(self, fecha_compra, fecha_inicio, fecha_fin,
                 precio_venta, cliente_id, paquete_id):
        if precio_venta == 0:
            paq = self.db.fetch_one("SELECT precio FROM paquete WHERE idpaquete = ?", (paquete_id,))
            precio_venta = paq['precio'] if paq else 0
        if precio_venta <= 0:
            raise ValueError("Precio debe ser mayor que 0.")

        # 1) Pre-validaciones (fuera de transacción para fallar rápido)
        materiales = self._materiales_del_paquete(paquete_id)
        for mat in materiales:
            if mat['stock'] < mat['cantidadTotal']:
                raise ValueError(f"Stock insuficiente del material {mat['nombreMaterial']}.")

        detalles = self._detalles_con_precio(paquete_id)
        if not detalles:
            raise ValueError("El paquete no tiene tratamientos configurados.")

        # 2) Transacción atómica
        self.db.begin_transaction()
        try:
            self.db.execute_query(
                """INSERT INTO venta_paquete
                   (fechaCompra, fechaInicio, fechaFin, precioVenta,
                    cliente_idcliente, paquete_idpaquete)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (fecha_compra.isoformat(), fecha_inicio.isoformat(),
                 fecha_fin.isoformat(), precio_venta, cliente_id, paquete_id),
                commit=False, raise_on_error=True,
            )
            id_venta = self.db.get_last_insert_id()

            # 3) Descontar stock (una sola vez, sin commits intermedios)
            for mat in materiales:
                self.db.execute_query(
                    "UPDATE material SET stock = stock - ? WHERE idmaterial = ?",
                    (mat['cantidadTotal'], mat['idmaterial']),
                    commit=False, raise_on_error=True,
                )

            # 4) Citas planificadas (inline para no anidar transacción)
            hora_base = time(10, 0)
            for i, det in enumerate(detalles):
                for _ in range(det['cantidad']):
                    fecha_cita = fecha_inicio.fromordinal(fecha_inicio.toordinal() + i)
                    self.db.execute_query(
                        """INSERT INTO cita
                           (fecha, horaCita, precioRegistrado, estado, observaciones,
                            tratamiento_idtratamiento, cliente_idcliente, idventa_paquete)
                           VALUES (?, ?, ?, 'planificada', ?, ?, ?, ?)""",
                        (fecha_cita.isoformat(),
                         datetime.combine(fecha_cita, hora_base).isoformat(),
                         det['precio'],
                         f"Venta de paquete ID {id_venta}",
                         det['tratamiento_idtratamiento'],
                         cliente_id, id_venta),
                        commit=False, raise_on_error=True,
                    )

            self.db.commit_transaction()
            return id_venta
        except Exception:
            self.db.rollback_transaction()
            raise

    def listar(self) -> List:
        query = """SELECT v.idventa_paquete, v.fechaCompra, v.fechaInicio, v.fechaFin,
                          v.precioVenta, v.cliente_idcliente, c.nombreCliente,
                          v.paquete_idpaquete, p.nombrePaquete
                   FROM venta_paquete v
                   JOIN cliente c ON v.cliente_idcliente = c.idcliente
                   JOIN paquete p ON v.paquete_idpaquete = p.idpaquete
                   ORDER BY v.fechaCompra DESC"""
        registros = self.db.fetch_all(query)
        resultado = []
        for r in registros:
            fc = date.fromisoformat(r['fechaCompra']) if isinstance(r['fechaCompra'], str) else r['fechaCompra']
            fi = date.fromisoformat(r['fechaInicio']) if isinstance(r['fechaInicio'], str) else r['fechaInicio']
            ff = date.fromisoformat(r['fechaFin']) if isinstance(r['fechaFin'], str) else r['fechaFin']
            resultado.append((
                r['idventa_paquete'], fc, fi, ff, r['precioVenta'],
                r['cliente_idcliente'], r['nombreCliente'],
                r['paquete_idpaquete'], r['nombrePaquete'],
            ))
        return resultado

    def actualizar(self, idventa, fecha_compra, fecha_inicio, fecha_fin,
                   precio_venta, cliente_id, paquete_id):
        if precio_venta == 0:
            paq = self.db.fetch_one("SELECT precio FROM paquete WHERE idpaquete = ?", (paquete_id,))
            precio_venta = paq['precio'] if paq else 0
        if precio_venta <= 0:
            raise ValueError("Precio debe ser mayor que 0.")
        return self.db.execute_query(
            """UPDATE venta_paquete
               SET fechaCompra=?, fechaInicio=?, fechaFin=?, precioVenta=?,
                   cliente_idcliente=?, paquete_idpaquete=?
               WHERE idventa_paquete=?""",
            (fecha_compra.isoformat(), fecha_inicio.isoformat(), fecha_fin.isoformat(),
             precio_venta, cliente_id, paquete_id, idventa),
            raise_on_error=True,
        )

    def eliminar(self, idventa: int) -> bool:
        return self.db.execute_query(
            "DELETE FROM venta_paquete WHERE idventa_paquete = ?",
            (idventa,), raise_on_error=True,
        )

    def obtener_por_id(self, idventa: int) -> Optional[Dict]:
        return self.db.fetch_one(
            "SELECT * FROM venta_paquete WHERE idventa_paquete = ?", (idventa,)
        )