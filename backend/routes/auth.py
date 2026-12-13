"""Autenticación, sesión, CSRF y control de acceso por roles."""
import secrets
import time
from functools import wraps

from flask import Blueprint, jsonify, request, session
from werkzeug.security import check_password_hash

from db import query_one

bp = Blueprint("auth", __name__, url_prefix="/api/auth")

# ---------- Rate limit simple en memoria para el login ----------
_intentos_login = {}
MAX_INTENTOS = 5
VENTANA_SEGUNDOS = 60


def _login_permitido(ip):
    ahora = time.time()
    intentos, inicio = _intentos_login.get(ip, (0, ahora))
    if ahora - inicio > VENTANA_SEGUNDOS:
        intentos, inicio = 0, ahora
    intentos += 1
    _intentos_login[ip] = (intentos, inicio)
    return intentos <= MAX_INTENTOS


# ---------- CSRF ----------
def generar_csrf():
    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_urlsafe(32)
    return session["csrf_token"]


def requiere_csrf(funcion):
    @wraps(funcion)
    def envoltorio(*args, **kwargs):
        if request.method in ("GET", "HEAD", "OPTIONS"):
            return funcion(*args, **kwargs)
        token = request.headers.get("X-CSRF-Token", "")
        esperado = session.get("csrf_token", "")
        if not token or not esperado or not secrets.compare_digest(token, esperado):
            return jsonify(error="Token CSRF inválido o ausente."), 403
        return funcion(*args, **kwargs)
    return envoltorio


# ---------- Sesión / roles ----------
def requiere_rol(*roles_permitidos):
    """Sin argumentos = cualquier usuario autenticado."""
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


# ---------- Endpoints ----------
@bp.post("/login")
def login():
    ip = request.remote_addr or "desconocida"
    if not _login_permitido(ip):
        return jsonify(error="Demasiados intentos. Espere un minuto."), 429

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

    # Un login correcto no debe contar para el límite de intentos.
    _intentos_login.pop(ip, None)
    session.clear()
    session["idusuario"] = usuario["idusuario"]
    session["usuario"] = usuario["username"]
    session["rol"] = usuario["rol"]
    token = generar_csrf()

    return jsonify(usuario=usuario["username"], rol=usuario["rol"], csrf_token=token)


@bp.post("/logout")
def logout():
    session.clear()
    return jsonify(mensaje="Sesión cerrada correctamente.")


@bp.get("/me")
def me():
    if not session.get("usuario"):
        return jsonify(error="Sin sesión activa."), 401
    return jsonify(
        usuario=session["usuario"],
        rol=session["rol"],
        csrf_token=generar_csrf(),
    )