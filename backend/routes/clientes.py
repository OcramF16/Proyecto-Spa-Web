"""CRUD de clientes con autenticación, CSRF y validación centralizada."""
import sqlite3

from flask import Blueprint, jsonify, request

from db import execute, query_all, query_one
from routes.auth import requiere_csrf, requiere_rol
from utils import validadores as v

bp = Blueprint("clientes", __name__)


def validar(datos, crear=True):
    if not isinstance(datos, dict):
        return {"body": "Se esperaba un objeto JSON."}, {}

    errores = {}
    valores = {}

    def texto(campo):
        return str(datos.get(campo, "")).strip()

    nombre = texto("nombreCliente")
    if nombre or crear:
        if not v.es_nombre_valido(nombre):
            errores["nombreCliente"] = "Use letras y espacios (2-80 caracteres)."
        else:
            valores["nombreCliente"] = v.normalizar_nombre(nombre)

    dni = texto("dni")
    if dni or crear:
        if not v.es_dni_valido(dni):
            errores["dni"] = "El DNI debe tener 11 dígitos."
        else:
            valores["dni"] = dni

    telefono = texto("telefono")
    if telefono:
        if not v.es_telefono_valido(telefono):
            errores["telefono"] = "Teléfono inválido: 7-15 dígitos, sin empezar por 0."
        else:
            valores["telefono"] = telefono
    elif "telefono" in datos:
        valores["telefono"] = None

    email = texto("email")
    if email or crear:
        if not v.es_email_valido(email):
            errores["email"] = "Correo inválido. Ejemplo: nombre@example.com"
        else:
            valores["email"] = email.lower()

    return errores, valores


@bp.get("")
@requiere_rol()
def listar():
    q = request.args.get("q", "").strip()
    if q:
        sql = """SELECT * FROM cliente
                 WHERE nombreCliente LIKE ? OR dni LIKE ? OR email LIKE ?
                 ORDER BY nombreCliente"""
        parametros = (f"%{q}%", f"%{q}%", f"%{q}%")
    else:
        sql = "SELECT * FROM cliente ORDER BY nombreCliente"
        parametros = ()
    return jsonify(query_all(sql, parametros))


@bp.get("/<int:idcliente>")
@requiere_rol()
def obtener(idcliente):
    cliente = query_one("SELECT * FROM cliente WHERE idcliente = ?", (idcliente,))
    if cliente is None:
        return jsonify(error="Cliente no encontrado."), 404
    return jsonify(cliente)


@bp.post("")
@requiere_rol()
@requiere_csrf
def crear():
    errores, valores = validar(request.get_json(silent=True), crear=True)
    if errores:
        return jsonify(error="Datos inválidos.", campos=errores), 400

    valores.setdefault("telefono", None)
    try:
        cursor = execute(
            """INSERT INTO cliente (nombreCliente, dni, telefono, email)
               VALUES (?, ?, ?, ?)""",
            (valores["nombreCliente"], valores["dni"],
             valores["telefono"], valores["email"]),
        )
    except sqlite3.IntegrityError:
        return jsonify(error="Ya existe un cliente con ese DNI."), 409

    return jsonify(mensaje="Cliente creado correctamente.",
                   idcliente=cursor.lastrowid), 201


@bp.put("/<int:idcliente>")
@requiere_rol()
@requiere_csrf
def actualizar(idcliente):
    if query_one("SELECT idcliente FROM cliente WHERE idcliente = ?", (idcliente,)) is None:
        return jsonify(error="Cliente no encontrado."), 404

    errores, valores = validar(request.get_json(silent=True), crear=False)
    if errores:
        return jsonify(error="Datos inválidos.", campos=errores), 400
    if not valores:
        return jsonify(error="No se enviaron campos para actualizar."), 400

    columnas = [c for c in ("nombreCliente", "dni", "telefono", "email") if c in valores]
    sql = "UPDATE cliente SET " + ", ".join(f"{c} = ?" for c in columnas) + " WHERE idcliente = ?"
    parametros = tuple(valores[c] for c in columnas) + (idcliente,)

    try:
        execute(sql, parametros)
    except sqlite3.IntegrityError:
        return jsonify(error="Ya existe un cliente con ese DNI."), 409

    return jsonify(mensaje="Cliente actualizado correctamente.")


@bp.delete("/<int:idcliente>")
@requiere_rol("administrador")
@requiere_csrf
def eliminar(idcliente):
    if query_one("SELECT idcliente FROM cliente WHERE idcliente = ?", (idcliente,)) is None:
        return jsonify(error="Cliente no encontrado."), 404
    try:
        execute("DELETE FROM cliente WHERE idcliente = ?", (idcliente,))
    except sqlite3.IntegrityError:
        return jsonify(error="No se puede eliminar: el cliente tiene citas o ventas asociadas."), 409
    return jsonify(mensaje="Cliente eliminado correctamente.")