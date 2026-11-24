"""Autenticación, sesión y control de acceso por roles."""
from functools import wraps

from flask import Blueprint, jsonify, request, session
from werkzeug.security import check_password_hash

from db import query_one

bp = Blueprint("auth", __name__, url_prefix="/api/auth")


def requiere_rol(*roles_permitidos):
    """Exige sesión iniciada y, si se indican, uno de los roles permitidos."""

    def decorador(funcion):
        @wraps(funcion)
        def envoltorio(*args, **kwargs):
            if not session.get("usuario"):
                return jsonify(error="Debes iniciar sesión."), 401
            if roles_permitidos and session.get("rol") not in roles_permitidos:
                return jsonify(error="No tienes permiso para realizar esta acción."), 403
            return funcion(*args, **kwargs)

        return envoltorio

    return decorador


@bp.post("/login")
def login():
    datos = request.get_json(silent=True) or {}
    username = str(datos.get("username", "")).strip()
    password = str(datos.get("password", ""))

    if not username or not password:
        return jsonify(error="Ingrese usuario y contraseña."), 400

    usuario = query_one(
        "SELECT * FROM usuario WHERE username = ? AND activo = 1", (username,)
    )
    if not usuario or not check_password_hash(usuario["password_hash"], password):
        return jsonify(error="Usuario o contraseña incorrectos."), 401

    session.clear()
    session["idusuario"] = usuario["idusuario"]
    session["usuario"] = usuario["username"]
    session["rol"] = usuario["rol"]

    return jsonify(usuario=usuario["username"], rol=usuario["rol"])


@bp.post("/logout")
def logout():
    session.clear()
    return jsonify(mensaje="Sesión cerrada correctamente.")


@bp.get("/me")
def me():
    if not session.get("usuario"):
        return jsonify(error="Sin sesión activa."), 401
    return jsonify(usuario=session["usuario"], rol=session["rol"])
