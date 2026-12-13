"""CRUD de ventas de paquete (relación m:n compleja)."""
import sqlite3
from datetime import date

from flask import Blueprint, jsonify, request

from db import execute, query_all, query_one
from modelos.venta_paquete import VentaPaquete
from routes.auth import requiere_csrf, requiere_rol
from utils.adaptadores import AdaptadorFlask

bp = Blueprint("venta_paquete", __name__, url_prefix="/api/venta_paquete")


def _validar(datos, crear=True):
    if not isinstance(datos, dict):
        return {"body": "Se esperaba un objeto JSON."}, {}
    errores, valores = {}, {}

    def _fecha(nombre):
        try:
            return date.fromisoformat(str(datos.get(nombre, "")).strip())
        except (TypeError, ValueError):
            errores[nombre] = "Formato esperado AAAA-MM-DD."
            return None

    def _ent(nombre, minimo=None):
        try:
            v = int(datos[nombre])
            if minimo is not None and v < minimo:
                raise ValueError
            return v
        except (KeyError, TypeError, ValueError):
            errores[nombre] = "Debe ser un entero."
            return None

    if crear or "fechaCompra" in datos:
        valores["fechaCompra"] = _fecha("fechaCompra")
    if crear or "fechaInicio" in datos:
        valores["fechaInicio"] = _fecha("fechaInicio")
    if crear or "fechaFin" in datos:
        valores["fechaFin"] = _fecha("fechaFin")
    if crear or "precioVenta" in datos:
        try:
            v = float(datos.get("precioVenta", 0))
            if v < 0:
                raise ValueError
            valores["precioVenta"] = v
        except (TypeError, ValueError):
            errores["precioVenta"] = "Debe ser un número mayor o igual a 0."
    if crear or "cliente_idcliente" in datos:
        valores["cliente_idcliente"] = _ent("cliente_idcliente", 1)
    if crear or "paquete_idpaquete" in datos:
        valores["paquete_idpaquete"] = _ent("paquete_idpaquete", 1)

    return errores, valores


@bp.get("")
@requiere_rol()
def listar():
    return jsonify(query_all(
        """SELECT v.idventa_paquete, v.fechaCompra, v.fechaInicio, v.fechaFin,
                  v.precioVenta, v.cliente_idcliente, c.nombreCliente,
                  v.paquete_idpaquete, p.nombrePaquete
           FROM venta_paquete v
           JOIN cliente c ON v.cliente_idcliente = c.idcliente
           JOIN paquete p ON v.paquete_idpaquete = p.idpaquete
           ORDER BY v.fechaCompra DESC"""
    ))


@bp.get("/<int:idventa>")
@requiere_rol()
def obtener(idventa):
    fila = query_one("SELECT * FROM venta_paquete WHERE idventa_paquete = ?", (idventa,))
    if fila is None:
        return jsonify(error="Venta no encontrada."), 404
    return jsonify(fila)


@bp.post("")
@requiere_rol()
@requiere_csrf
def crear():
    errores, valores = _validar(request.get_json(silent=True), crear=True)
    if errores:
        return jsonify(error="Datos inválidos.", campos=errores), 400

    modelo = VentaPaquete(AdaptadorFlask())
    try:
        id_venta = modelo.insertar(
            valores["fechaCompra"], valores["fechaInicio"], valores["fechaFin"],
            valores["precioVenta"], valores["cliente_idcliente"], valores["paquete_idpaquete"],
        )
    except ValueError as e:
        return jsonify(error=str(e)), 400
    except sqlite3.IntegrityError as e:
        return jsonify(error=f"Error de integridad: {e}"), 409
    return jsonify(mensaje="Venta creada.", idventa_paquete=id_venta), 201


@bp.put("/<int:idventa>")
@requiere_rol()
@requiere_csrf
def actualizar(idventa):
    actual = query_one("SELECT * FROM venta_paquete WHERE idventa_paquete = ?", (idventa,))
    if actual is None:
        return jsonify(error="Venta no encontrada."), 404

    errores, valores = _validar(request.get_json(silent=True), crear=False)
    if errores:
        return jsonify(error="Datos inválidos.", campos=errores), 400

    fc = valores.get("fechaCompra") or date.fromisoformat(actual["fechaCompra"])
    fi = valores.get("fechaInicio") or date.fromisoformat(actual["fechaInicio"])
    ff = valores.get("fechaFin") or date.fromisoformat(actual["fechaFin"])
    pv = valores.get("precioVenta", actual["precioVenta"])
    cli = valores.get("cliente_idcliente", actual["cliente_idcliente"])
    pq = valores.get("paquete_idpaquete", actual["paquete_idpaquete"])

    modelo = VentaPaquete(AdaptadorFlask())
    try:
        modelo.actualizar(idventa, fc, fi, ff, pv, cli, pq)
    except ValueError as e:
        return jsonify(error=str(e)), 400
    return jsonify(mensaje="Venta actualizada.")


@bp.delete("/<int:idventa>")
@requiere_rol("administrador")
@requiere_csrf
def eliminar(idventa):
    if query_one("SELECT idventa_paquete FROM venta_paquete WHERE idventa_paquete = ?", (idventa,)) is None:
        return jsonify(error="Venta no encontrada."), 404
    execute("DELETE FROM material_cita WHERE cita_idSolicitud IN "
            "(SELECT idSolicitud FROM cita WHERE idventa_paquete = ?)", (idventa,))
    execute("DELETE FROM asignacion_cita_personal WHERE cita_idSolicitud IN "
            "(SELECT idSolicitud FROM cita WHERE idventa_paquete = ?)", (idventa,))
    execute("DELETE FROM cita WHERE idventa_paquete = ?", (idventa,))
    execute("DELETE FROM venta_paquete WHERE idventa_paquete = ?", (idventa,))
    return jsonify(mensaje="Venta eliminada.")