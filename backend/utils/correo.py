"""Envío de correo: usa SMTP si está configurado, si no simula en desarrollo."""
import os
import smtplib
from email.message import EmailMessage


def enviar(destinatario, asunto, mensaje):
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

    with smtplib.SMTP(host, puerto, timeout=10) as servidor:
        servidor.starttls()
        if usuario:
            servidor.login(usuario, clave)
        servidor.send_message(correo)

    return {"enviado": True, "simulado": False, "detalle": f"Correo enviado a {destinatario}"}
