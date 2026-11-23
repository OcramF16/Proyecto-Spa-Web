"""CRUD de clientes: primer endpoint real para probar Flask + ThunderClient."""
import re
import sqlite3

from flask import Blueprint, jsonify, request

from db import execute, query_all, query_one
from routes.auth import requiere_rol

bp = Blueprint("clientes", __name__)

# Mismas reglas que el frontend (validación en servidor = la que realmente manda).
NOMBRE_RE = re.compile(r"^[A-Za-zÁÉÍÓÚáéíóúÑñ\s]+$")
DNI_RE = re.compile(r"^\d{11}$")
TELEFONO_RE = re.compile(r"^\d{7,}$")
EMAIL_RE = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")


def validar(datos, crear=True):
    """Devuelve (errores, valores limpios). En PUT solo valida lo que se envió."""
    if not isinstance(datos, dict):
        return {"body": "Se esperaba un objeto JSON."}, {}

    errores = {}
    valores = {}

    def texto(campo):
        return str(datos.get(campo, "")).strip()

    nombre = texto("nombreCliente")
    if nombre or crear:
        if len(nombre) < 2 or not NOMBRE_RE.fullmatch(nombre):
            errores["nombreCliente"] = "Use letras y espacios (mínimo 2 caracteres)."
        else:
            valores["nombreCliente"] = nombre.title()

    dni = texto("dni")
    if dni or crear:
        if not DNI_RE.fullmatch(dni):
            errores["dni"] = "El DNI debe tener 11 dígitos."
        else:
            valores["dni"] = dni

    telefono = texto("telefono")
    if telefono:
        if not TELEFONO_RE.fullmatch(telefono) or telefono.startswith("0"):
            errores["telefono"] = "Debe tener 7 o más dígitos y no empezar por 0."
        else:
            valores["telefono"] = telefono
    elif "telefono" in datos:
        valores["telefono"] = None

    email = texto("email")
    if email or crear:
        if not EMAIL_RE.fullmatch(email):
            errores["email"] = "Escriba un correo válido."
        else:
            valores["email"] = email.lower()

    return errores, valores


@bp.get("")
def listar():
    """GET /api/clientes?q=texto (el buscar es opcional)."""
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
def obtener(idcliente):
    cliente = query_one("SELECT * FROM cliente WHERE idcliente = ?", (idcliente,))
    if cliente is None:
        return jsonify(error="Cliente no encontrado."), 404
    return jsonify(cliente)


@bp.post("")
def crear():
    errores, valores = validar(request.get_json(silent=True), crear=True)
    if errores:
        return jsonify(error="Datos inválidos.", campos=errores), 400

    valores.setdefault("telefono", None)
    try:
        cursor = execute(
            """INSERT INTO cliente (nombreCliente, dni, telefono, email)
               VALUES (?, ?, ?, ?)""",
            (valores["nombreCliente"], valores["dni"], valores["telefono"], valores["email"]),
        )
    except sqlite3.IntegrityError:
        return jsonify(error="Ya existe un cliente con ese DNI."), 409

    return jsonify(mensaje="Cliente creado correctamente.", idcliente=cursor.lastrowid), 201


@bp.put("/<int:idcliente>")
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
def eliminar(idcliente):
    if query_one("SELECT idcliente FROM cliente WHERE idcliente = ?", (idcliente,)) is None:
        return jsonify(error="Cliente no encontrado."), 404

    try:
        execute("DELETE FROM cliente WHERE idcliente = ?", (idcliente,))
    except sqlite3.IntegrityError:
        return jsonify(
            error="No se puede eliminar: el cliente tiene citas o ventas asociadas."
        ), 409

    return jsonify(mensaje="Cliente eliminado correctamente.")
