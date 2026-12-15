"""Validadores reutilizables del backend."""
import re
from datetime import date, datetime

NOMBRE_RE = re.compile(r"^[A-Za-zÁÉÍÓÚáéíóúÑñ\s]+$")
DNI_RE = re.compile(r"^\d{11}$")
TELEFONO_RE = re.compile(r"^\d{7,15}$")
EMAIL_RE = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")

PRECIO_MAX = 1_000_000
HORAS_SEMANA_MAX = 60
TARIFA_HORA_MAX = 10_000
CANT_PERSONAL_MAX = 500
DURACION_MIN_MAX = 1440
STOCK_MAX = 1_000_000
CANTIDAD_MAX = 100_000
NOMBRE_MAX_LEN = 80


def es_nombre_valido(texto) -> bool:
    return (isinstance(texto, str)
            and 2 <= len(texto.strip()) <= NOMBRE_MAX_LEN
            and bool(NOMBRE_RE.fullmatch(texto.strip())))


def es_dni_valido(texto) -> bool:
    return isinstance(texto, str) and bool(DNI_RE.fullmatch(texto))


def es_telefono_valido(texto) -> bool:
    if not isinstance(texto, str):
        return False
    return bool(TELEFONO_RE.fullmatch(texto)) and not texto.startswith("0")


def es_email_valido(texto) -> bool:
    return isinstance(texto, str) and bool(EMAIL_RE.fullmatch(texto))


def normalizar_nombre(texto: str) -> str:
    return texto.strip().title()


def en_rango(valor, minimo, maximo) -> bool:
    try:
        v = float(valor)
    except (TypeError, ValueError):
        return False
    return minimo <= v <= maximo


def fecha_no_pasada(fecha_iso: str) -> bool:
    try:
        return date.fromisoformat(fecha_iso) >= date.today()
    except (TypeError, ValueError):
        return False


def fecha_hoy_o_antes(fecha_iso: str) -> bool:
    try:
        return date.fromisoformat(fecha_iso) <= date.today()
    except (TypeError, ValueError):
        return False