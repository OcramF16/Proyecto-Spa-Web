"""Administración de cuentas: solo el rol administrador puede gestionarlas."""
import sqlite3

from flask import Blueprint, jsonify, request, session
from werkzeug.security import generate_password_hash

from db import execute, query_all, query_one
from routes.auth import requiere_csrf, requiere_rol

bp = Blueprint("usuarios", __name__, url_prefix="/api/usuarios")
ROLES = ("administrador", "dependiente")


def _validar(datos, crear=True):
    errores = {}
    valores = {}
    if not isinstance(datos, dict):
        return {"body": "Se esperaba un objeto JSON."}, {}

    if crear or "username" in datos:
        username = str(datos.get("username", "")).strip()
        if len(username) < 3:
            errores["username"] = "Mínimo 3 caracteres."
        else:
            valores["username"] = username

    if crear or "password" in datos:
        password = str(datos.get("password", ""))
        if len(password) < 6:
            errores["password"] = "Mínimo 6 caracteres."
        else:
            valores["password_hash"] = generate_password_hash(password)

    if crear or "rol" in datos:
        rol = str(datos.get("rol", ""))
        if rol not in ROLES:
            errores["rol"] = "Debe ser administrador o dependiente."
        else:
            valores["rol"] = rol

    return errores, valores


@bp.get("")
@requiere_rol("administrador")
def listar():
    return jsonify(query_all(
        "SELECT idusuario, username, rol, activo FROM usuario ORDER BY username"
    ))


@bp.get("/<int:idusuario>")
@requiere_rol("administrador")
def obtener(idusuario):
    fila = query_one(
        "SELECT idusuario, username, rol, activo FROM usuario WHERE idusuario = ?",
        (idusuario,),
    )
    if fila is None:
        return jsonify(error="Usuario no encontrado."), 404
    return jsonify(fila)


@bp.post("")
@requiere_rol("administrador")
@requiere_csrf
def crear():
    errores, valores = _validar(request.get_json(silent=True))
    if errores:
        return jsonify(error="Datos inválidos.", campos=errores), 400
    try:
        cursor = execute(
            "INSERT INTO usuario (username, password_hash, rol) VALUES (?, ?, ?)",
            (valores["username"], valores["password_hash"], valores["rol"]),
        )
    except sqlite3.IntegrityError:
        return jsonify(error="Ese nombre de usuario ya existe."), 409
    return jsonify(mensaje="Usuario creado.", idusuario=cursor.lastrowid), 201


@bp.put("/<int:idusuario>")
@requiere_rol("administrador")
@requiere_csrf
def actualizar(idusuario):
    if query_one("SELECT idusuario FROM usuario WHERE idusuario = ?", (idusuario,)) is None:
        return jsonify(error="Usuario no encontrado."), 404

    errores, valores = _validar(request.get_json(silent=True), crear=False)
    if errores:
        return jsonify(error="Datos inválidos.", campos=errores), 400
    if not valores:
        return jsonify(error="No se enviaron campos para actualizar."), 400

    columnas = list(valores)
    sql = "UPDATE usuario SET " + ", ".join(f"{c} = ?" for c in columnas) + " WHERE idusuario = ?"
    try:
        execute(sql, tuple(valores[c] for c in columnas) + (idusuario,))
    except sqlite3.IntegrityError:
        return jsonify(error="Ese nombre de usuario ya existe."), 409
    return jsonify(mensaje="Usuario actualizado.")


@bp.delete("/<int:idusuario>")
@requiere_rol("administrador")
@requiere_csrf
def eliminar(idusuario):
    if query_one("SELECT idusuario FROM usuario WHERE idusuario = ?", (idusuario,)) is None:
        return jsonify(error="Usuario no encontrado."), 404
    if session.get("idusuario") == idusuario:
        return jsonify(error="No puedes eliminar tu propia cuenta."), 400
    execute("DELETE FROM usuario WHERE idusuario = ?", (idusuario,))
    return jsonify(mensaje="Usuario eliminado.")