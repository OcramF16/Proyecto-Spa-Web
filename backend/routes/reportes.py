"""Reportes de la BD (≥2 tablas) y exportación PDF."""
from datetime import date

from flask import Blueprint, Response, jsonify, request

from db import query_all, query_one
from modelos.reportes import Reportes
from pdf import generar_pdf
from routes.auth import requiere_rol

bp = Blueprint("reportes", __name__, url_prefix="/api/reportes")

REPORTES = {
    "discrepancias": {"nombre": "Discrepancias de materiales", "params": ["anio", "mes"]},
    "paquetes": {"nombre": "Paquetes vendidos", "params": []},
    "ingresos": {"nombre": "Ingresos por mes", "params": ["anio", "mes"]},
    "personal": {"nombre": "Personal por área/distrito", "params": []},
    "top": {"nombre": "Top 3 tratamientos", "params": []},
    "historial": {"nombre": "Historial de cliente", "params": ["idcliente", "fecha_inicio", "fecha_fin"]},
    "empleados": {"nombre": "Empleados que atendieron a un cliente", "params": ["idcliente"]},
}


class _AdaptadorDB:
    def fetch_all(self, sql, params=()):
        return query_all(sql, params)

    def fetch_one(self, sql, params=()):
        return query_one(sql, params)


def _entero(nombre, defecto=None, args=None):
    args = request.args if args is None else args
    valor = args.get(nombre, "")
    if not valor and defecto is not None:
        return defecto
    try:
        return int(valor)
    except (TypeError, ValueError):
        raise ValueError(f"{nombre} debe ser un número entero")


def _fecha(nombre, defecto=None, args=None):
    args = request.args if args is None else args
    valor = args.get(nombre, "")
    if not valor and defecto is not None:
        return defecto
    try:
        return date.fromisoformat(str(valor))
    except (TypeError, ValueError):
        raise ValueError(f"{nombre} debe tener formato AAAA-MM-DD")


def _ejecutar(clave, args=None):
    if clave not in REPORTES:
        return None, (jsonify(error="Reporte no encontrado. Vea GET /api/reportes."), 404)

    reportes = Reportes(_AdaptadorDB())
    hoy = date.today()

    try:
        if clave == "discrepancias":
            datos = reportes.informe_discrepancias(
                _entero("anio", hoy.year, args), _entero("mes", hoy.month, args)
            )
        elif clave == "paquetes":
            datos = reportes.listado_paquetes_vendidos()
        elif clave == "ingresos":
            datos = reportes.informe_ingresos(
                _entero("anio", hoy.year, args), _entero("mes", hoy.month, args)
            )
        elif clave == "personal":
            datos = reportes.localizacion_personal()
        elif clave == "top":
            datos = reportes.top_3_tratamientos()
        elif clave == "historial":
            datos = reportes.historial_cliente(
                _entero("idcliente", None, args),
                _fecha("fecha_inicio", date(hoy.year, 1, 1), args),
                _fecha("fecha_fin", hoy, args),
            )
        else:
            datos = reportes.empleados_que_atendieron_cliente(
                _entero("idcliente", None, args)
            )
    except ValueError as error:
        return None, (jsonify(error=str(error)), 400)

    return datos, None


def _tabular(datos):
    if isinstance(datos, dict):
        if all(not isinstance(v, (list, dict)) for v in datos.values()):
            return ["Indicador", "Valor"], [[k, v] for k, v in datos.items()]
        return ["Sección", "Detalle"], [[k, str(v)[:120]] for k, v in datos.items()]

    if not datos:
        return ["Resultado"], [["Sin datos para los filtros elegidos"]]

    columnas = [c for c in datos[0] if not isinstance(datos[0][c], (list, dict))]
    filas = [[registro.get(c, "") for c in columnas] for registro in datos]
    return columnas, filas


def generar_pdf_reporte(clave, parametros=None):
    """Genera el PDF de un reporte sin depender de `request.args`.

    Devuelve (bytes_pdf, None) o (None, respuesta_de_error).
    """
    datos, error = _ejecutar(clave, parametros)
    if error:
        return None, error
    columnas, filas = _tabular(datos)
    titulo = f"Clínica SPA - {REPORTES[clave]['nombre']}"
    return generar_pdf(titulo, columnas, filas), None


@bp.get("")
@requiere_rol()
def indice():
    return jsonify(REPORTES)


@bp.get("/<clave>")
@requiere_rol()
def obtener(clave):
    datos, error = _ejecutar(clave)
    return error if error else jsonify(datos)


@bp.get("/<clave>/pdf")
@requiere_rol()
def descargar_pdf(clave):
    archivo, error = generar_pdf_reporte(clave)
    if error:
        return error

    return Response(
        archivo,
        mimetype="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="reporte_{clave}.pdf"'},
    )