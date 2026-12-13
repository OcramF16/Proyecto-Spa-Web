"""Envío de correo: usa SMTP si está configurado, si no simula en desarrollo."""
import os
import smtplib
from email.message import EmailMessage


def enviar(destinatario, asunto, mensaje, adjuntos=None):
    """
    Envía un correo. Si SMTP no está configurado, devuelve simulado=True.
    adjuntos: lista de tuplas (nombre, contenido_bytes, mime_type).
    """
    host = os.environ.get("SMTP_HOST")
    if not host:
        return {
            "enviado": False,
            "simulado": True,
            "detalle": f"Sin SMTP configurado. Simulado para {destinatario}: {asunto}",
        }

    puerto = int(os.environ.get("SMTP_PORT", "587"))
    usuario = os.environ.get("SMTP_USER", "")
    clave = os.environ.get("SMTP_PASSWORD", "")
    remitente = os.environ.get("SMTP_FROM", usuario)

    correo = EmailMessage()
    correo["From"] = remitente
    correo["To"] = destinatario
    correo["Subject"] = asunto
    correo.set_content(mensaje)

    for nombre, contenido, mime in adjuntos or []:
        principal, _, subtipo = mime.partition("/")
        correo.add_attachment(
            contenido,
            maintype=principal or "application",
            subtype=subtipo or "octet-stream",
            filename=nombre,
        )

    try:
        with smtplib.SMTP(host, puerto, timeout=10) as servidor:
            servidor.starttls()
            if usuario:
                servidor.login(usuario, clave)
            servidor.send_message(correo)
        return {"enviado": True, "simulado": False,
                "detalle": f"Correo enviado a {destinatario}"}
    except Exception as exc:
        return {"enviado": False, "simulado": False,
                "detalle": f"Error SMTP: {exc}"}