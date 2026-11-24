from typing import List, Tuple, Optional, Dict
from datetime import date, datetime, time
from contratos.venta_paquete_dao import VentaPaqueteDAO
from GestionBD.Database import Database
from modelos.TablasIntermedias import DetallePaquete
from modelos.cita import Cita


class VentaPaquete(VentaPaqueteDAO):
    def __init__(self, db: Database) -> None:
        self.db = db

    def insertar(self, fecha_compra: date, fecha_inicio: date, fecha_fin: date,
                 precio_venta: float, cliente_id: int, paquete_id: int) -> Optional[int]:
        if precio_venta == 0:
            paq = self.db.fetch_one("SELECT precio FROM paquete WHERE idpaquete = ?", (paquete_id,))
            if paq:
                precio_venta = paq['precio']
        if precio_venta < 0:
            raise ValueError("Precio debe ser mayor que 0")

        id_venta = None
        try:
            # 1. Insertar la venta
            query = """INSERT INTO venta_paquete
                                (fechaCompra, fechaInicio, fechaFin, precioVenta, cliente_idcliente, paquete_idpaquete)
                               VALUES (?, ?, ?, ?, ?, ?)"""
            if not self.db.execute_query(query, (fecha_compra.isoformat(), fecha_inicio.isoformat(),
                                         fecha_fin.isoformat(), precio_venta, cliente_id, paquete_id)):
                raise Exception("Error al insertar venta")
            id_venta = self.db.get_last_insert_id()

            # 2. Descontar materiales del stock
            detalle_paq = DetallePaquete(self.db)
            materiales = detalle_paq.obtener_materiales_por_paquete(paquete_id)
            for mat in materiales:
                if mat['stock'] < mat['cantidadTotal']:
                    raise ValueError(f"Stock insuficiente para el material {mat['nombreMaterial']}")
            for mat in materiales:
                update_query = "UPDATE material SET stock = stock - ? WHERE idmaterial = ?"
                self.db.cursor.execute(update_query, (mat['cantidadTotal'], mat['idmaterial']))
                self.db.connection.commit()  # commit individual

            # 3. Crear citas automáticas
            cita_dao = Cita(self.db)
            detalles = detalle_paq.listar_por_paquete(paquete_id)
            if not detalles:
                raise ValueError("El paquete no tiene tratamientos configurados.")

            hora_base = time(10, 0)
            for i, detalle in enumerate(detalles):
                fecha_cita = fecha_inicio.fromordinal(fecha_inicio.toordinal() + i)
                hora_cita = datetime.combine(fecha_cita, hora_base)
                # Usar el precio del tratamiento para la cita
                precio_cita = detalle['precio'] if 'precio' in detalle else 0
                cita_dao.insertar(
                    fecha_cita,
                    hora_cita,
                    precio_cita,
                    "planificada",
                    f"Venta de paquete ID {id_venta}",
                    detalle['idtratamiento'],
                    cliente_id,
                    id_venta
                )

            return id_venta

        except Exception as e:
            # Si se insertó la venta y luego falló algo, intentar eliminarla
            if id_venta is not None:
                self.db.execute_query("DELETE FROM venta_paquete WHERE idventa_paquete = ?", (id_venta,))
            raise e

    # ... resto de métodos sin cambios ...
    def listar(self) -> List[Tuple[int, date, date, date, float, int, str, int, str]]:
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
            resultado.append((r['idventa_paquete'], fc, fi, ff, r['precioVenta'],
                              r['cliente_idcliente'], r['nombreCliente'],
                              r['paquete_idpaquete'], r['nombrePaquete']))
        return resultado

    def actualizar(self, idventa: int, fecha_compra: date, fecha_inicio: date,
                   fecha_fin: date, precio_venta: float, cliente_id: int,
                   paquete_id: int) -> bool:
        if precio_venta == 0:
            paq = self.db.fetch_one("SELECT precio FROM paquete WHERE idpaquete = ?", (paquete_id,))
            if paq:
                precio_venta = paq['precio']
        if precio_venta < 0:
            raise ValueError("Precio debe ser mayor que 0")
        query = """UPDATE venta_paquete
                   SET fechaCompra = ?, fechaInicio = ?, fechaFin = ?,
                       precioVenta = ?, cliente_idcliente = ?, paquete_idpaquete = ?
                   WHERE idventa_paquete = ?"""
        return self.db.execute_query(query, (fecha_compra.isoformat(), fecha_inicio.isoformat(),
                                             fecha_fin.isoformat(), precio_venta,
                                             cliente_id, paquete_id, idventa))

    def eliminar(self, idventa: int) -> bool:
        return self.db.execute_query("DELETE FROM venta_paquete WHERE idventa_paquete = ?", (idventa,))

    def obtener_por_id(self, idventa: int) -> Optional[Dict]:
        return self.db.fetch_one("SELECT * FROM venta_paquete WHERE idventa_paquete = ?", (idventa,))