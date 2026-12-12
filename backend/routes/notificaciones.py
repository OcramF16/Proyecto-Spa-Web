"""Notificación por correo (requisito de envío de documento/notificación)."""
import re

from flask import Blueprint, jsonify, request

from routes.auth import requiere_csrf, requiere_rol
from utils.correo import enviar

bp = Blueprint("notificaciones", __name__, url_prefix="/api/notificaciones")
EMAIL_RE = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")


@bp.post("/correo")
@requiere_rol()
@requiere_csrf
def correo():
    datos = request.get_json(silent=True) or {}
    destinatario = str(datos.get("destinatario", "")).strip()
    asunto = str(datos.get("asunto", "")).strip() or "Notificación Clínica SPA"
    mensaje = str(datos.get("mensaje", "")).strip()

    if not EMAIL_RE.fullmatch(destinatario):
        return jsonify(error="Destinatario inválido."), 400
    if not mensaje:
        return jsonify(error="El mensaje no puede estar vacío."), 400

    return jsonify(enviar(destinatario, asunto, mensaje))