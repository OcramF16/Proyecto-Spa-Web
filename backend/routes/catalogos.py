"""Endpoints para poblar selects y autocompletado del frontend."""
from flask import Blueprint, jsonify, request

from db import query_all
from routes.auth import requiere_rol

bp = Blueprint("catalogos", __name__, url_prefix="/api/catalogos")


def _filtro_q(sql_base, order_by, columnas_busqueda):
    q = request.args.get("q", "").strip()
    if q:
        condiciones = " OR ".join(f"{c} LIKE ?" for c in columnas_busqueda)
        params = tuple(f"%{q}%" for _ in columnas_busqueda)
        return f"{sql_base} WHERE {condiciones} ORDER BY {order_by}", params
    return f"{sql_base} ORDER BY {order_by}", ()


@bp.get("/clientes")
@requiere_rol()
def clientes():
    sql, params = _filtro_q(
        "SELECT idcliente AS id, nombreCliente AS texto, dni FROM cliente",
        "nombreCliente", ["nombreCliente", "dni"],
    )
    return jsonify(query_all(sql, params))


@bp.get("/tratamientos")
@requiere_rol()
def tratamientos():
    sql, params = _filtro_q(
        """SELECT t.idtratamiento AS id, t.nombreTratamiento AS texto,
                  t.precio, t.duracionMinutos, t.categoria_codCategoria AS categoria
           FROM tratamiento t""",
        "t.nombreTratamiento", ["t.nombreTratamiento"],
    )
    return jsonify(query_all(sql, params))


@bp.get("/paquetes")
@requiere_rol()
def paquetes():
    return jsonify(query_all(
        """SELECT idpaquete AS id, nombrePaquete AS texto, precio, duracionTotalMinutos
           FROM paquete ORDER BY nombrePaquete"""
    ))


@bp.get("/ventas")
@requiere_rol()
def ventas():
    return jsonify(query_all(
        """SELECT v.idventa_paquete AS id,
                  v.cliente_idcliente, c.nombreCliente,
                  v.paquete_idpaquete, p.nombrePaquete,
                  v.precioVenta,
                  (SELECT dp.tratamiento_idtratamiento
                   FROM detalle_paquete dp
                   WHERE dp.paquete_idpaquete = v.paquete_idpaquete
                   ORDER BY dp.orden LIMIT 1) AS tratamiento_principal,
                  (c.nombreCliente || ' - ' || p.nombrePaquete || ' #' || v.idventa_paquete) AS texto
           FROM venta_paquete v
           JOIN cliente c ON v.cliente_idcliente = c.idcliente
           JOIN paquete p ON v.paquete_idpaquete = p.idpaquete
           ORDER BY v.fechaCompra DESC"""
    ))


@bp.get("/materiales")
@requiere_rol()
def materiales():
    return jsonify(query_all(
        "SELECT idmaterial AS id, nombreMaterial AS texto, unidad, stock, precioUnidad "
        "FROM material ORDER BY nombreMaterial"
    ))


@bp.get("/categorias")
@requiere_rol()
def categorias():
    return jsonify(query_all(
        "SELECT codCategoria AS id, nombreCategoria AS texto FROM categoria ORDER BY nombreCategoria"
    ))


@bp.get("/areas")
@requiere_rol()
def areas():
    return jsonify(query_all(
        "SELECT idarea AS id, nombreArea AS texto, cantPersonalFijo FROM area ORDER BY nombreArea"
    ))


@bp.get("/distritos")
@requiere_rol()
def distritos():
    return jsonify(query_all(
        "SELECT codDistrito AS id, nombreDistrito AS texto FROM distrito ORDER BY nombreDistrito"
    ))


@bp.get("/personal")
@requiere_rol()
def personal():
    return jsonify(query_all(
        "SELECT idEmpleado AS id, nombreEmpleado AS texto, especialidad FROM personal ORDER BY nombreEmpleado"
    ))


@bp.get("/detalle_paquete/<int:idpaquete>")
@requiere_rol()
def detalle_paquete(idpaquete):
    return jsonify(query_all(
        """SELECT t.idtratamiento AS id, t.nombreTratamiento AS texto, t.precio
           FROM detalle_paquete dp
           JOIN tratamiento t ON dp.tratamiento_idtratamiento = t.idtratamiento
           WHERE dp.paquete_idpaquete = ?
           ORDER BY dp.orden""",
        (idpaquete,),
    ))