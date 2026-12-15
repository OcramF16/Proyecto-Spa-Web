"""CRUD de citas. Reutiliza el modelo Cita (ya maneja precio y stock)."""
import sqlite3
from datetime import date, datetime

from flask import Blueprint, jsonify, request

from db import execute, query_all, query_one
from modelos.cita import Cita
from routes.auth import requiere_csrf, requiere_rol
from utils.adaptadores import AdaptadorFlask

bp = Blueprint("citas", __name__, url_prefix="/api/citas")

ESTADOS = ("planificada", "realizada", "cancelada", "no_asistio")


def _validar(datos, crear=True):
    if not isinstance(datos, dict):
        return {"body": "Se esperaba un objeto JSON."}, {}
    errores, valores = {}, {}

    def _ent(nombre, minimo=None):
        try:
            v = int(datos[nombre])
            if minimo is not None and v < minimo:
                raise ValueError
            return v
        except (KeyError, TypeError, ValueError):
            return None

    if crear or "cliente_idcliente" in datos:
        cli = _ent("cliente_idcliente", 1)
        if not cli:
            errores["cliente_idcliente"] = "Cliente inválido."
        else:
            valores["cliente_idcliente"] = cli

    if crear or "tratamiento_idtratamiento" in datos:
        trat = _ent("tratamiento_idtratamiento", 1)
        if not trat:
            errores["tratamiento_idtratamiento"] = "Tratamiento inválido."
        else:
            valores["tratamiento_idtratamiento"] = trat

    if crear or "fecha" in datos:
        try:
            valores["fecha"] = date.fromisoformat(str(datos.get("fecha", "")).strip())
        except (TypeError, ValueError):
            errores["fecha"] = "Formato esperado AAAA-MM-DD."

    if crear or "horaCita" in datos:
        try:
            valores["horaCita"] = datetime.fromisoformat(str(datos.get("horaCita", "")).strip())
        except (TypeError, ValueError):
            errores["horaCita"] = "Formato esperado AAAA-MM-DDTHH:MM."

    if crear or "estado" in datos:
        est = str(datos.get("estado", "")).strip()
        if est not in ESTADOS:
            errores["estado"] = f"Debe ser uno de: {', '.join(ESTADOS)}."
        else:
            valores["estado"] = est

    if crear or "precioRegistrado" in datos:
        try:
            v = float(datos.get("precioRegistrado", 0))
            if v < 0:
                raise ValueError
            valores["precioRegistrado"] = v
        except (TypeError, ValueError):
            errores["precioRegistrado"] = "Debe ser un número mayor o igual a 0."

    if "observaciones" in datos:
        valores["observaciones"] = (str(datos["observaciones"]).strip() or None)
    elif crear:
        valores["observaciones"] = None

    if "idventa_paquete" in datos:
        v = datos.get("idventa_paquete")
        if v in (None, ""):
            valores["idventa_paquete"] = None
        else:
            try:
                valores["idventa_paquete"] = int(v)
            except (TypeError, ValueError):
                errores["idventa_paquete"] = "Debe ser un entero o null."
    elif crear:
        valores["idventa_paquete"] = None

    return errores, valores


@bp.get("")
@requiere_rol()
def listar():
    return jsonify(query_all(
        """SELECT c.idSolicitud, c.fecha, c.horaCita, c.precioRegistrado,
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
    ))


@bp.get("/<int:idcita>")
@requiere_rol()
def obtener(idcita):
    fila = query_one("SELECT * FROM cita WHERE idSolicitud = ?", (idcita,))
    if fila is None:
        return jsonify(error="Cita no encontrada."), 404
    return jsonify(fila)


@bp.post("")
@requiere_rol()
@requiere_csrf
def crear():
    errores, valores = _validar(request.get_json(silent=True), crear=True)
    if errores:
        return jsonify(error="Datos inválidos.", campos=errores), 400
    if valores.get("idventa_paquete") is not None:
        return jsonify(
            error="Las citas de paquete se crean desde Ventas, no desde Citas."
        ), 400

    # No se puede agendar en el pasado
    if valores["fecha"] < date.today():
        return jsonify(
            error="No se puede agendar una cita en una fecha pasada.",
            campos={"fecha": "Debe ser hoy o posterior."}
        ), 400

    # No se puede crear directa como realizada si es futura
    if valores["estado"] == "realizada" and valores["fecha"] > date.today():
        return jsonify(
            error="No se puede marcar como realizada una cita futura.",
            campos={"estado": "Solo citas de hoy o anteriores pueden estar realizadas."}
        ), 400

    modelo = Cita(AdaptadorFlask())
    try:
        id_cita = modelo.insertar(
            fecha=valores["fecha"], hora_cita=valores["horaCita"],
            precio_registrado=valores["precioRegistrado"], estado=valores["estado"],
            observaciones=valores["observaciones"],
            tratamiento_id=valores["tratamiento_idtratamiento"],
            cliente_id=valores["cliente_idcliente"],
            venta_paquete_id=valores["idventa_paquete"],
        )
    except ValueError as e:
        return jsonify(error=str(e)), 400
    except sqlite3.IntegrityError as e:
        return jsonify(error=f"Error de integridad: {e}"), 409
    return jsonify(mensaje="Cita creada.", idSolicitud=id_cita), 201


@bp.put("/<int:idcita>")
@requiere_rol()
@requiere_csrf
def actualizar(idcita):
    actual = query_one("SELECT * FROM cita WHERE idSolicitud = ?", (idcita,))
    if actual is None:
        return jsonify(error="Cita no encontrada."), 404

    errores, valores = _validar(request.get_json(silent=True), crear=False)
    if errores:
        return jsonify(error="Datos inválidos.", campos=errores), 400

    combinados = {
        "fecha": valores.get("fecha", date.fromisoformat(actual["fecha"])),
        "horaCita": valores.get("horaCita", datetime.fromisoformat(actual["horaCita"])),
        "precioRegistrado": valores.get("precioRegistrado", actual["precioRegistrado"]),
        "estado": valores.get("estado", actual["estado"]),
        "observaciones": valores.get("observaciones", actual["observaciones"]),
        "tratamiento_idtratamiento": valores.get("tratamiento_idtratamiento", actual["tratamiento_idtratamiento"]),
        "cliente_idcliente": valores.get("cliente_idcliente", actual["cliente_idcliente"]),
        "idventa_paquete": valores.get("idventa_paquete", actual["idventa_paquete"]),
    }

    # Una cita de paquete no puede desvincularse ni cambiar de tratamiento
    combinados["idventa_paquete"] = actual["idventa_paquete"]
    if actual["idventa_paquete"] is not None:
        combinados["tratamiento_idtratamiento"] = actual["tratamiento_idtratamiento"]

    # --- Validaciones de negocio ---

    # 1) No se puede cambiar la fecha a una pasada
    if "fecha" in valores and combinados["fecha"] < date.today():
        return jsonify(
            error="No se puede agendar una cita en una fecha pasada.",
            campos={"fecha": "Debe ser hoy o posterior."}
        ), 400

    # 2) No se puede marcar como realizada si la fecha es futura
    if combinados["estado"] == "realizada" and combinados["fecha"] > date.today():
        return jsonify(
            error="No se puede marcar como realizada una cita futura.",
            campos={"estado": "Solo citas de hoy o anteriores pueden estar realizadas."}
        ), 400

    # 3) Una cita ya realizada no se puede revertir
    if actual["estado"] == "realizada" and combinados["estado"] != "realizada":
        return jsonify(
            error="Una cita ya realizada no se puede revertir a otro estado.",
            campos={"estado": "Debe permanecer como 'realizada'."}
        ), 400

    modelo = Cita(AdaptadorFlask())
    try:
        modelo.actualizar(
            idcita, combinados["fecha"], combinados["horaCita"],
            combinados["precioRegistrado"], combinados["estado"],
            combinados["observaciones"],
            combinados["tratamiento_idtratamiento"], combinados["cliente_idcliente"],
            combinados["idventa_paquete"],
        )
    except ValueError as e:
        return jsonify(error=str(e)), 400
    return jsonify(mensaje="Cita actualizada.")


@bp.delete("/<int:idcita>")
@requiere_rol("administrador")
@requiere_csrf
def eliminar(idcita):
    if query_one("SELECT idSolicitud FROM cita WHERE idSolicitud = ?", (idcita,)) is None:
        return jsonify(error="Cita no encontrada."), 404
    execute("DELETE FROM material_cita WHERE cita_idSolicitud = ?", (idcita,))
    execute("DELETE FROM asignacion_cita_personal WHERE cita_idSolicitud = ?", (idcita,))
    execute("DELETE FROM cita WHERE idSolicitud = ?", (idcita,))
    return jsonify(mensaje="Cita eliminada.")