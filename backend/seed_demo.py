"""Datos de demostración para que los reportes tengan contenido.

Idempotente: si ya hay ventas de paquete, no vuelve a sembrar.
Ejecutar desde `backend/` después de `seed_datos.py`:

    python3 seed_demo.py

Crea:
- Una venta del primer paquete al primer cliente (genera citas planificadas).
- Una de esas citas marcada como `realizada`.
- Una cita individual `realizada` (descuenta stock y crea `material_cita`).
- Asignaciones de personal para el reporte "empleados que atendieron".
"""
from datetime import date, datetime, time, timedelta

from config import DB_PATH
from GestionBD.Database import Database
from modelos.cita import Cita
from modelos.venta_paquete import VentaPaquete


def _primero(base, sql, params=()):
    return base.fetch_one(sql, params)


def _asignar_personal(base, id_cita, id_tratamiento, rol):
    fila = _primero(
        base,
        """SELECT personal_idEmpleado FROM tratamiento_personal
           WHERE tratamiento_idtratamiento = ?
           ORDER BY personal_idEmpleado LIMIT 1""",
        (id_tratamiento,),
    )
    if fila is None:
        return
    base.execute_query(
        """INSERT INTO asignacion_cita_personal
               (rol, observaciones, cita_idSolicitud, personal_idEmpleado)
           VALUES (?, ?, ?, ?)""",
        (rol, "Asignación de demostración", id_cita, fila["personal_idEmpleado"]),
        raise_on_error=True,
    )


def sembrar_demo():
    base = Database(str(DB_PATH))
    if not base.connect():
        raise RuntimeError("No se pudo conectar con SPA.db")

    try:
        if _primero(base, "SELECT COUNT(*) AS total FROM venta_paquete")["total"] > 0:
            print("Ya existen ventas de demostración. No se siembra de nuevo.")
            return

        cliente = _primero(base, "SELECT idcliente FROM cliente ORDER BY idcliente LIMIT 1")
        paquete = _primero(base, "SELECT idpaquete FROM paquete ORDER BY idpaquete LIMIT 1")
        tratamiento = _primero(
            base, "SELECT idtratamiento FROM tratamiento ORDER BY idtratamiento LIMIT 1"
        )
        if not cliente or not paquete or not tratamiento:
            print("Faltan datos base (cliente, paquete o tratamiento). "
                  "Ejecute antes seed_datos.py.")
            return

        hoy = date.today()

        # 1) Venta del paquete: descuenta stock y crea citas planificadas.
        venta = VentaPaquete(base)
        id_venta = venta.insertar(
            hoy, hoy, hoy + timedelta(days=7), 0,
            cliente["idcliente"], paquete["idpaquete"],
        )

        citas_paquete = base.fetch_all(
            "SELECT * FROM cita WHERE idventa_paquete = ? ORDER BY fecha, horaCita",
            (id_venta,),
        )

        # 2) Marcar la primera cita del paquete como realizada.
        cita_modelo = Cita(base)
        if citas_paquete:
            c = citas_paquete[0]
            cita_modelo.actualizar(
                c["idSolicitud"],
                date.fromisoformat(c["fecha"]),
                datetime.fromisoformat(c["horaCita"]),
                c["precioRegistrado"],
                "realizada",
                c["observaciones"],
                c["tratamiento_idtratamiento"],
                c["cliente_idcliente"],
                c["idventa_paquete"],
            )
            _asignar_personal(
                base, c["idSolicitud"], c["tratamiento_idtratamiento"], "principal"
            )

        # 3) Cita individual realizada: descuenta stock y crea material_cita.
        #    Se usa el tratamiento que quedó planificado en el paquete para que
        #    el reporte de discrepancias (planificado vs utilizado) cuadre.
        if len(citas_paquete) > 1:
            id_tratamiento_demo = citas_paquete[1]["tratamiento_idtratamiento"]
        else:
            id_tratamiento_demo = tratamiento["idtratamiento"]

        ayer = hoy - timedelta(days=1)
        id_cita = cita_modelo.insertar(
            fecha=ayer,
            hora_cita=datetime.combine(ayer, time(11, 0)),
            precio_registrado=0,
            estado="realizada",
            observaciones="Cita individual de demostración",
            tratamiento_id=id_tratamiento_demo,
            cliente_id=cliente["idcliente"],
            venta_paquete_id=None,
        )
        _asignar_personal(base, id_cita, id_tratamiento_demo, "principal")

        print(f"Demo sembrada: venta #{id_venta}, cita individual #{id_cita}.")
    finally:
        base.close()


if __name__ == "__main__":
    sembrar_demo()
