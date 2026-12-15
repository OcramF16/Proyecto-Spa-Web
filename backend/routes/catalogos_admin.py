"""CRUD de los catálogos de administración (áreas, categorías, distritos,
materiales, personal, tratamientos y paquetes).

Las lecturas usan `db.py`, igual que el resto de la API. Las escrituras exigen
rol de administrador y token CSRF.
"""
import sqlite3

from flask import Blueprint, jsonify, request

from db import commit, execute, query_all, query_one, rollback
from routes.auth import requiere_csrf, requiere_rol

UNIDADES_VALIDAS = {"ml", "l", "gota", "g", "kg", "unidad", "par", "caja", "frasco", "sobre"}
MAX_NUM = 1_000_000

bp = Blueprint("catalogos_admin", __name__)


# --------------------------------------------------------------------------
# Utilidades de validación
# --------------------------------------------------------------------------
def _datos():
    datos = request.get_json(silent=True)
    return datos if isinstance(datos, dict) else None


def _error(mensaje, campos=None, estado=400):
    cuerpo = {"error": mensaje}
    if campos:
        cuerpo["campos"] = campos
    return jsonify(cuerpo), estado


def _texto(datos, campo, minimo=2, maximo=120, obligatorio=True):
    valor = str(datos.get(campo, "")).strip()
    if not valor and not obligatorio:
        return None
    if len(valor) < minimo or len(valor) > maximo:
        return None
    return valor


def _entero(datos, campo, minimo=0):
    try:
        valor = int(datos.get(campo))
    except (TypeError, ValueError):
        return None
    return valor if valor >= minimo else None


def _decimal(datos, campo, minimo=0):
    try:
        valor = float(datos.get(campo))
    except (TypeError, ValueError):
        return None
    return valor if valor >= minimo else None


def _existe(tabla, columna_id, valor):
    return query_one(
        f"SELECT {columna_id} FROM {tabla} WHERE {columna_id} = ?", (valor,)
    ) is not None


def _nombre_duplicado():
    return _error("Ya existe un registro con ese nombre.", estado=409)


# --------------------------------------------------------------------------
# Áreas
# --------------------------------------------------------------------------
def _validar_area(datos):
    errores, valores = {}, {}
    nombre = _texto(datos, "nombreArea")
    if nombre is None:
        errores["nombreArea"] = "Use un nombre de 2 a 120 caracteres."
    else:
        valores["nombreArea"] = nombre
    cantidad = _entero(datos, "cantPersonalFijo", 1)
    if cantidad is None or cantidad > 500:
        errores["cantPersonalFijo"] = "Debe ser un entero entre 1 y 500."
    else:
        valores["cantPersonalFijo"] = cantidad
    return errores, valores


@bp.get("/api/areas")
@requiere_rol()
def listar_areas():
    return jsonify(query_all("SELECT * FROM area ORDER BY nombreArea"))


@bp.post("/api/areas")
@requiere_rol("administrador")
@requiere_csrf
def crear_area():
    datos = _datos()
    if datos is None:
        return _error("Se esperaba un objeto JSON.")
    errores, valores = _validar_area(datos)
    if errores:
        return _error("Datos inválidos.", errores)
    try:
        cursor = execute(
            "INSERT INTO area (nombreArea, cantPersonalFijo) VALUES (?, ?)",
            (valores["nombreArea"], valores["cantPersonalFijo"]),
        )
    except sqlite3.IntegrityError:
        return _nombre_duplicado()
    return jsonify(mensaje="Área creada correctamente.", idarea=cursor.lastrowid), 201


@bp.put("/api/areas/<int:idarea>")
@requiere_rol("administrador")
@requiere_csrf
def actualizar_area(idarea):
    if not _existe("area", "idarea", idarea):
        return _error("Área no encontrada.", estado=404)
    datos = _datos()
    if datos is None:
        return _error("Se esperaba un objeto JSON.")
    errores, valores = _validar_area(datos)
    if errores:
        return _error("Datos inválidos.", errores)

    fijos = query_one(
        "SELECT COUNT(*) AS total FROM personal "
        "WHERE area_idarea = ? AND tipoEmpleado = 'fijo'", (idarea,)
    )["total"]
    if valores["cantPersonalFijo"] < fijos:
        return _error(
            f"No puede reducir el límite: el área ya tiene {fijos} empleados fijos."
        )

    try:
        execute(
            "UPDATE area SET nombreArea = ?, cantPersonalFijo = ? WHERE idarea = ?",
            (valores["nombreArea"], valores["cantPersonalFijo"], idarea),
        )
    except sqlite3.IntegrityError:
        return _nombre_duplicado()
    return jsonify(mensaje="Área actualizada correctamente.")


@bp.delete("/api/areas/<int:idarea>")
@requiere_rol("administrador")
@requiere_csrf
def eliminar_area(idarea):
    if not _existe("area", "idarea", idarea):
        return _error("Área no encontrada.", estado=404)
    try:
        execute("DELETE FROM area WHERE idarea = ?", (idarea,))
    except sqlite3.IntegrityError:
        return _error("No se puede eliminar: el área tiene personal asignado.", estado=409)
    return jsonify(mensaje="Área eliminada correctamente.")


# --------------------------------------------------------------------------
# Categorías
# --------------------------------------------------------------------------
def _validar_nombre(datos, campo):
    nombre = _texto(datos, campo)
    return ({}, {campo: nombre}) if nombre else ({campo: "Use de 2 a 120 caracteres."}, {})


@bp.get("/api/categorias")
@requiere_rol()
def listar_categorias():
    return jsonify(query_all("SELECT * FROM categoria ORDER BY nombreCategoria"))


@bp.post("/api/categorias")
@requiere_rol("administrador")
@requiere_csrf
def crear_categoria():
    datos = _datos()
    if datos is None:
        return _error("Se esperaba un objeto JSON.")
    errores, valores = _validar_nombre(datos, "nombreCategoria")
    if errores:
        return _error("Datos inválidos.", errores)
    try:
        cursor = execute(
            "INSERT INTO categoria (nombreCategoria) VALUES (?)",
            (valores["nombreCategoria"],),
        )
    except sqlite3.IntegrityError:
        return _nombre_duplicado()
    return jsonify(mensaje="Categoría creada correctamente.",
                   codCategoria=cursor.lastrowid), 201


@bp.put("/api/categorias/<int:codcategoria>")
@requiere_rol("administrador")
@requiere_csrf
def actualizar_categoria(codcategoria):
    if not _existe("categoria", "codCategoria", codcategoria):
        return _error("Categoría no encontrada.", estado=404)
    datos = _datos()
    if datos is None:
        return _error("Se esperaba un objeto JSON.")
    errores, valores = _validar_nombre(datos, "nombreCategoria")
    if errores:
        return _error("Datos inválidos.", errores)
    try:
        execute(
            "UPDATE categoria SET nombreCategoria = ? WHERE codCategoria = ?",
            (valores["nombreCategoria"], codcategoria),
        )
    except sqlite3.IntegrityError:
        return _nombre_duplicado()
    return jsonify(mensaje="Categoría actualizada correctamente.")


@bp.delete("/api/categorias/<int:codcategoria>")
@requiere_rol("administrador")
@requiere_csrf
def eliminar_categoria(codcategoria):
    if not _existe("categoria", "codCategoria", codcategoria):
        return _error("Categoría no encontrada.", estado=404)
    try:
        execute("DELETE FROM categoria WHERE codCategoria = ?", (codcategoria,))
    except sqlite3.IntegrityError:
        return _error("No se puede eliminar: la categoría tiene tratamientos.", estado=409)
    return jsonify(mensaje="Categoría eliminada correctamente.")


# --------------------------------------------------------------------------
# Distritos
# --------------------------------------------------------------------------
@bp.get("/api/distritos")
@requiere_rol()
def listar_distritos():
    return jsonify(query_all("SELECT * FROM distrito ORDER BY nombreDistrito"))


@bp.post("/api/distritos")
@requiere_rol("administrador")
@requiere_csrf
def crear_distrito():
    datos = _datos()
    if datos is None:
        return _error("Se esperaba un objeto JSON.")
    errores, valores = _validar_nombre(datos, "nombreDistrito")
    if errores:
        return _error("Datos inválidos.", errores)
    try:
        cursor = execute(
            "INSERT INTO distrito (nombreDistrito) VALUES (?)",
            (valores["nombreDistrito"],),
        )
    except sqlite3.IntegrityError:
        return _nombre_duplicado()
    return jsonify(mensaje="Distrito creado correctamente.",
                   codDistrito=cursor.lastrowid), 201


@bp.put("/api/distritos/<int:codistrito>")
@requiere_rol("administrador")
@requiere_csrf
def actualizar_distrito(codistrito):
    if not _existe("distrito", "codDistrito", codistrito):
        return _error("Distrito no encontrado.", estado=404)
    datos = _datos()
    if datos is None:
        return _error("Se esperaba un objeto JSON.")
    errores, valores = _validar_nombre(datos, "nombreDistrito")
    if errores:
        return _error("Datos inválidos.", errores)
    try:
        execute(
            "UPDATE distrito SET nombreDistrito = ? WHERE codDistrito = ?",
            (valores["nombreDistrito"], codistrito),
        )
    except sqlite3.IntegrityError:
        return _nombre_duplicado()
    return jsonify(mensaje="Distrito actualizado correctamente.")


@bp.delete("/api/distritos/<int:codistrito>")
@requiere_rol("administrador")
@requiere_csrf
def eliminar_distrito(codistrito):
    if not _existe("distrito", "codDistrito", codistrito):
        return _error("Distrito no encontrado.", estado=404)
    try:
        execute("DELETE FROM distrito WHERE codDistrito = ?", (codistrito,))
    except sqlite3.IntegrityError:
        return _error("No se puede eliminar: el distrito tiene personal asignado.", estado=409)
    return jsonify(mensaje="Distrito eliminado correctamente.")


# --------------------------------------------------------------------------
# Materiales
# --------------------------------------------------------------------------
def _validar_material(datos):
    errores, valores = {}, {}
    nombre = _texto(datos, "nombreMaterial")
    if nombre is None:
        errores["nombreMaterial"] = "Use un nombre de 2 a 120 caracteres."
    else:
        valores["nombreMaterial"] = nombre
    unidad = str(datos.get("unidad", "")).strip()
    if unidad not in UNIDADES_VALIDAS:
        errores["unidad"] = "Unidad inválida. Use: " + ", ".join(sorted(UNIDADES_VALIDAS)) + "."
    else:
        valores["unidad"] = unidad
    stock = _decimal(datos, "stock", 0)
    if stock is None or stock > MAX_NUM:
        errores["stock"] = f"Debe ser un número entre 0 y {MAX_NUM}."
    else:
        valores["stock"] = stock
    precio = _decimal(datos, "precioUnidad", 0)
    if precio is None or precio > MAX_NUM:
        errores["precioUnidad"] = f"Debe ser un número entre 0 y {MAX_NUM}."
    else:
        valores["precioUnidad"] = precio
    return errores, valores


@bp.get("/api/materiales")
@requiere_rol()
def listar_materiales():
    return jsonify(query_all("SELECT * FROM material ORDER BY nombreMaterial"))


@bp.post("/api/materiales")
@requiere_rol("administrador")
@requiere_csrf
def crear_material():
    datos = _datos()
    if datos is None:
        return _error("Se esperaba un objeto JSON.")
    errores, valores = _validar_material(datos)
    if errores:
        return _error("Datos inválidos.", errores)
    try:
        cursor = execute(
            """INSERT INTO material (nombreMaterial, unidad, stock, precioUnidad)
               VALUES (?, ?, ?, ?)""",
            (valores["nombreMaterial"], valores["unidad"],
             valores["stock"], valores["precioUnidad"]),
        )
    except sqlite3.IntegrityError:
        return _nombre_duplicado()
    return jsonify(mensaje="Material creado correctamente.",
                   idmaterial=cursor.lastrowid), 201


@bp.put("/api/materiales/<int:idmaterial>")
@requiere_rol("administrador")
@requiere_csrf
def actualizar_material(idmaterial):
    if not _existe("material", "idmaterial", idmaterial):
        return _error("Material no encontrado.", estado=404)
    datos = _datos()
    if datos is None:
        return _error("Se esperaba un objeto JSON.")
    errores, valores = _validar_material(datos)
    if errores:
        return _error("Datos inválidos.", errores)
    try:
        execute(
            """UPDATE material SET nombreMaterial = ?, unidad = ?,
                      stock = ?, precioUnidad = ?
               WHERE idmaterial = ?""",
            (valores["nombreMaterial"], valores["unidad"], valores["stock"],
             valores["precioUnidad"], idmaterial),
        )
    except sqlite3.IntegrityError:
        return _nombre_duplicado()
    return jsonify(mensaje="Material actualizado correctamente.")


@bp.delete("/api/materiales/<int:idmaterial>")
@requiere_rol("administrador")
@requiere_csrf
def eliminar_material(idmaterial):
    if not _existe("material", "idmaterial", idmaterial):
        return _error("Material no encontrado.", estado=404)
    try:
        execute("DELETE FROM material WHERE idmaterial = ?", (idmaterial,))
    except sqlite3.IntegrityError:
        return _error("No se puede eliminar: el material se usa en tratamientos o citas.",
                      estado=409)
    return jsonify(mensaje="Material eliminado correctamente.")


# --------------------------------------------------------------------------
# Personal
# --------------------------------------------------------------------------
def _validar_personal(datos):
    errores, valores = {}, {}

    nombre = _texto(datos, "nombreEmpleado")
    if nombre is None:
        errores["nombreEmpleado"] = "Use un nombre de 2 a 120 caracteres."
    else:
        valores["nombreEmpleado"] = nombre

    especialidad = _texto(datos, "especialidad")
    if especialidad is None:
        errores["especialidad"] = "Use una especialidad de 2 a 120 caracteres."
    else:
        valores["especialidad"] = especialidad

    horas = _entero(datos, "horasSemanales", 1)
    if horas is None or horas > 60:
        errores["horasSemanales"] = "Debe ser un entero entre 1 y 60 (máximo semanal)."
    else:
        valores["horasSemanales"] = horas

    dni = str(datos.get("dni", "")).strip()
    if len(dni) != 11 or not dni.isdigit():
        errores["dni"] = "El DNI debe tener 11 dígitos."
    else:
        valores["dni"] = dni

    valores["telefono"] = str(datos.get("telefono", "") or "").strip() or None
    valores["direccion"] = str(datos.get("direccion", "") or "").strip() or None

    area = _entero(datos, "area_idarea", 1)
    if area is None or not _existe("area", "idarea", area):
        errores["area_idarea"] = "Seleccione un área válida."
    else:
        valores["area_idarea"] = area

    distrito = _entero(datos, "distrito_codDistrito", 1)
    if distrito is None or not _existe("distrito", "codDistrito", distrito):
        errores["distrito_codDistrito"] = "Seleccione un distrito válido."
    else:
        valores["distrito_codDistrito"] = distrito

    tipo = str(datos.get("tipoEmpleado", "")).strip()
    if tipo not in ("fijo", "suplente"):
        errores["tipoEmpleado"] = "Debe ser 'fijo' o 'suplente'."
    else:
        valores["tipoEmpleado"] = tipo

    return errores, valores


def _cupo_disponible(valores, idempleado=None):
    if valores["tipoEmpleado"] != "fijo":
        return None
    area = query_one("SELECT cantPersonalFijo FROM area WHERE idarea = ?",
                     (valores["area_idarea"],))
    if area is None:
        return "El área seleccionada no existe."
    sql = ("SELECT COUNT(*) AS total FROM personal "
           "WHERE area_idarea = ? AND tipoEmpleado = 'fijo'")
    parametros = [valores["area_idarea"]]
    if idempleado is not None:
        sql += " AND idEmpleado != ?"
        parametros.append(idempleado)
    fijos = query_one(sql, tuple(parametros))["total"]
    if fijos >= area["cantPersonalFijo"]:
        return (f"El área ya tiene el máximo de {area['cantPersonalFijo']} "
                "empleados fijos.")
    return None


@bp.get("/api/personal")
@requiere_rol()
def listar_personal():
    return jsonify(query_all(
        """SELECT p.*, a.nombreArea, d.nombreDistrito
           FROM personal p
           JOIN area a ON p.area_idarea = a.idarea
           JOIN distrito d ON p.distrito_codDistrito = d.codDistrito
           ORDER BY p.nombreEmpleado"""
    ))


@bp.post("/api/personal")
@requiere_rol("administrador")
@requiere_csrf
def crear_personal():
    datos = _datos()
    if datos is None:
        return _error("Se esperaba un objeto JSON.")
    errores, valores = _validar_personal(datos)
    if errores:
        return _error("Datos inválidos.", errores)
    cupo = _cupo_disponible(valores)
    if cupo:
        return _error(cupo, estado=409)
    try:
        cursor = execute(
            """INSERT INTO personal (nombreEmpleado, especialidad, horasSemanales,
                      dni, telefono, direccion, area_idarea, distrito_codDistrito,
                      tipoEmpleado)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (valores["nombreEmpleado"], valores["especialidad"],
             valores["horasSemanales"], valores["dni"], valores["telefono"],
             valores["direccion"], valores["area_idarea"],
             valores["distrito_codDistrito"], valores["tipoEmpleado"]),
        )
    except sqlite3.IntegrityError:
        return _error("Ya existe un empleado con ese DNI.", estado=409)
    return jsonify(mensaje="Empleado creado correctamente.",
                   idEmpleado=cursor.lastrowid), 201


@bp.put("/api/personal/<int:idempleado>")
@requiere_rol("administrador")
@requiere_csrf
def actualizar_personal(idempleado):
    if not _existe("personal", "idEmpleado", idempleado):
        return _error("Empleado no encontrado.", estado=404)
    datos = _datos()
    if datos is None:
        return _error("Se esperaba un objeto JSON.")
    errores, valores = _validar_personal(datos)
    if errores:
        return _error("Datos inválidos.", errores)
    cupo = _cupo_disponible(valores, idempleado)
    if cupo:
        return _error(cupo, estado=409)
    try:
        execute(
            """UPDATE personal SET nombreEmpleado = ?, especialidad = ?,
                      horasSemanales = ?, dni = ?, telefono = ?, direccion = ?,
                      area_idarea = ?, distrito_codDistrito = ?, tipoEmpleado = ?
               WHERE idEmpleado = ?""",
            (valores["nombreEmpleado"], valores["especialidad"],
             valores["horasSemanales"], valores["dni"], valores["telefono"],
             valores["direccion"], valores["area_idarea"],
             valores["distrito_codDistrito"], valores["tipoEmpleado"], idempleado),
        )
    except sqlite3.IntegrityError:
        return _error("Ya existe un empleado con ese DNI.", estado=409)
    return jsonify(mensaje="Empleado actualizado correctamente.")


@bp.delete("/api/personal/<int:idempleado>")
@requiere_rol("administrador")
@requiere_csrf
def eliminar_personal(idempleado):
    if not _existe("personal", "idEmpleado", idempleado):
        return _error("Empleado no encontrado.", estado=404)
    try:
        execute("DELETE FROM personal WHERE idEmpleado = ?", (idempleado,))
    except sqlite3.IntegrityError:
        return _error("No se puede eliminar: el empleado tiene tratamientos o citas.",
                      estado=409)
    return jsonify(mensaje="Empleado eliminado correctamente.")


# --------------------------------------------------------------------------
# Tratamientos
# --------------------------------------------------------------------------
def _materiales_de_tratamiento(idtratamiento):
    return query_all(
        """SELECT m.idmaterial, m.nombreMaterial, mt.cantidadNecesaria
           FROM material_tratamiento mt
           JOIN material m ON mt.material_idmaterial = m.idmaterial
           WHERE mt.tratamiento_idtratamiento = ?
           ORDER BY m.nombreMaterial""", (idtratamiento,),
    )


def _personal_de_tratamiento(idtratamiento):
    return query_all(
        """SELECT p.idEmpleado, p.nombreEmpleado
           FROM tratamiento_personal tp
           JOIN personal p ON tp.personal_idEmpleado = p.idEmpleado
           WHERE tp.tratamiento_idtratamiento = ?
           ORDER BY p.nombreEmpleado""", (idtratamiento,),
    )


@bp.get("/api/tratamientos")
@requiere_rol()
def listar_tratamientos():
    filas = query_all(
        """SELECT t.*, c.nombreCategoria
           FROM tratamiento t
           JOIN categoria c ON t.categoria_codCategoria = c.codCategoria
           ORDER BY t.nombreTratamiento"""
    )
    for fila in filas:
        fila["materiales"] = _materiales_de_tratamiento(fila["idtratamiento"])
        fila["personal"] = _personal_de_tratamiento(fila["idtratamiento"])
    return jsonify(filas)


def _validar_tratamiento(datos):
    errores, valores = {}, {}

    nombre = _texto(datos, "nombreTratamiento")
    if nombre is None:
        errores["nombreTratamiento"] = "Use un nombre de 2 a 120 caracteres."
    else:
        valores["nombreTratamiento"] = nombre

    valores["descripcion"] = str(datos.get("descripcion", "") or "").strip() or None

    duracion = _entero(datos, "duracionMinutos", 1)
    if duracion is None or duracion > 1440:
        errores["duracionMinutos"] = "Debe ser un entero entre 1 y 1440 (24h)."
    else:
        valores["duracionMinutos"] = duracion

    frecuencia = _entero(datos, "frecuenciaMensual", 0)
    if frecuencia is None or frecuencia > 31:
        errores["frecuenciaMensual"] = "Debe ser un entero entre 0 y 31."
    else:
        valores["frecuenciaMensual"] = frecuencia

    categoria = _entero(datos, "categoria_codCategoria", 1)
    if categoria is None or not _existe("categoria", "codCategoria", categoria):
        errores["categoria_codCategoria"] = "Seleccione una categoría válida."
    else:
        valores["categoria_codCategoria"] = categoria

    materiales = datos.get("materiales", [])
    limpios_materiales = []
    if not isinstance(materiales, list):
        errores["materiales"] = "Debe ser una lista."
    else:
        vistos = set()
        for item in materiales:
            if not isinstance(item, dict):
                errores["materiales"] = "Cada material debe ser un objeto."
                break
            material_id = _entero(item, "idmaterial", 1)
            cantidad = _decimal(
                {"cantidad": item.get("cantidadNecesaria", item.get("cantidad"))},
                "cantidad", 0.001,
            )
            if material_id is None or not _existe("material", "idmaterial", material_id):
                errores["materiales"] = "Hay un material inválido."
                break
            if cantidad is None:
                errores["materiales"] = "Las cantidades deben ser mayores que 0."
                break
            if material_id in vistos:
                errores["materiales"] = "No repita el mismo material."
                break
            vistos.add(material_id)
            limpios_materiales.append((material_id, cantidad))
    valores["materiales"] = limpios_materiales

    personal = datos.get("personal", [])
    limpios_personal = []
    if not isinstance(personal, list):
        errores["personal"] = "Debe ser una lista."
    else:
        vistos = set()
        for item in personal:
            empleado_id = _entero({"idEmpleado": item}, "idEmpleado", 1)
            if empleado_id is None or not _existe("personal", "idEmpleado", empleado_id):
                errores["personal"] = "Hay un empleado inválido."
                break
            fila = query_one("SELECT tipoEmpleado FROM personal WHERE idEmpleado = ?",
                             (empleado_id,))
            if fila is None or fila["tipoEmpleado"] != "fijo":
                errores["personal"] = "Solo se puede asignar personal fijo."
                break
            if empleado_id in vistos:
                errores["personal"] = "No repita el mismo empleado."
                break
            vistos.add(empleado_id)
            limpios_personal.append(empleado_id)
    valores["personal"] = limpios_personal

    return errores, valores


def _guardar_asignaciones(idtratamiento, valores):
    execute("DELETE FROM material_tratamiento WHERE tratamiento_idtratamiento = ?",
            (idtratamiento,), commit=False)
    execute("DELETE FROM tratamiento_personal WHERE tratamiento_idtratamiento = ?",
            (idtratamiento,), commit=False)
    for material_id, cantidad in valores["materiales"]:
        execute(
            """INSERT INTO material_tratamiento
                   (cantidadNecesaria, tratamiento_idtratamiento, material_idmaterial)
               VALUES (?, ?, ?)""",
            (cantidad, idtratamiento, material_id), commit=False,
        )
    for empleado_id in valores["personal"]:
        execute(
            """INSERT INTO tratamiento_personal
                   (personal_idEmpleado, tratamiento_idtratamiento)
               VALUES (?, ?)""",
            (empleado_id, idtratamiento), commit=False,
        )


@bp.post("/api/tratamientos")
@requiere_rol("administrador")
@requiere_csrf
def crear_tratamiento():
    datos = _datos()
    if datos is None:
        return _error("Se esperaba un objeto JSON.")
    errores, valores = _validar_tratamiento(datos)
    if errores:
        return _error("Datos inválidos.", errores)
    try:
        cursor = execute(
            """INSERT INTO tratamiento
                   (nombreTratamiento, descripcion, duracionMinutos, precio,
                    frecuenciaMensual, categoria_codCategoria)
               VALUES (?, ?, ?, 0, ?, ?)""",
            (valores["nombreTratamiento"], valores["descripcion"],
             valores["duracionMinutos"], valores["frecuenciaMensual"],
             valores["categoria_codCategoria"]), commit=False,
        )
        idtratamiento = cursor.lastrowid
        _guardar_asignaciones(idtratamiento, valores)
        commit()
    except sqlite3.IntegrityError:
        rollback()
        return _nombre_duplicado()
    return jsonify(mensaje="Tratamiento creado correctamente.",
                   idtratamiento=idtratamiento), 201


@bp.put("/api/tratamientos/<int:idtratamiento>")
@requiere_rol("administrador")
@requiere_csrf
def actualizar_tratamiento(idtratamiento):
    if not _existe("tratamiento", "idtratamiento", idtratamiento):
        return _error("Tratamiento no encontrado.", estado=404)
    datos = _datos()
    if datos is None:
        return _error("Se esperaba un objeto JSON.")
    errores, valores = _validar_tratamiento(datos)
    if errores:
        return _error("Datos inválidos.", errores)
    try:
        execute(
            """UPDATE tratamiento SET nombreTratamiento = ?, descripcion = ?,
                      duracionMinutos = ?, frecuenciaMensual = ?,
                      categoria_codCategoria = ?
               WHERE idtratamiento = ?""",
            (valores["nombreTratamiento"], valores["descripcion"],
             valores["duracionMinutos"], valores["frecuenciaMensual"],
             valores["categoria_codCategoria"], idtratamiento), commit=False,
        )
        _guardar_asignaciones(idtratamiento, valores)
        commit()
    except sqlite3.IntegrityError:
        rollback()
        return _nombre_duplicado()
    return jsonify(mensaje="Tratamiento actualizado correctamente.")


@bp.delete("/api/tratamientos/<int:idtratamiento>")
@requiere_rol("administrador")
@requiere_csrf
def eliminar_tratamiento(idtratamiento):
    if not _existe("tratamiento", "idtratamiento", idtratamiento):
        return _error("Tratamiento no encontrado.", estado=404)
    try:
        execute("DELETE FROM material_tratamiento WHERE tratamiento_idtratamiento = ?",
                (idtratamiento,), commit=False)
        execute("DELETE FROM tratamiento_personal WHERE tratamiento_idtratamiento = ?",
                (idtratamiento,), commit=False)
        execute("DELETE FROM tratamiento WHERE idtratamiento = ?",
                (idtratamiento,), commit=False)
        commit()
    except sqlite3.IntegrityError:
        rollback()
        return _error("No se puede eliminar: el tratamiento está en paquetes o citas.",
                      estado=409)
    return jsonify(mensaje="Tratamiento eliminado correctamente.")


# --------------------------------------------------------------------------
# Paquetes
# --------------------------------------------------------------------------
def _detalle_paquete(idpaquete):
    return query_all(
        """SELECT dp.orden, dp.cantidad, t.idtratamiento, t.nombreTratamiento,
                  t.duracionMinutos, t.precio
           FROM detalle_paquete dp
           JOIN tratamiento t ON dp.tratamiento_idtratamiento = t.idtratamiento
           WHERE dp.paquete_idpaquete = ?
           ORDER BY dp.orden""", (idpaquete,),
    )


@bp.get("/api/paquetes")
@requiere_rol()
def listar_paquetes():
    filas = query_all("SELECT * FROM paquete ORDER BY nombrePaquete")
    for fila in filas:
        fila["tratamientos"] = _detalle_paquete(fila["idpaquete"])
    return jsonify(filas)


def _validar_paquete(datos):
    errores, valores = {}, {}
    nombre = _texto(datos, "nombrePaquete")
    if nombre is None:
        errores["nombrePaquete"] = "Use un nombre de 2 a 120 caracteres."
    else:
        valores["nombrePaquete"] = nombre

    valores["descripcion"] = str(datos.get("descripcion", "") or "").strip() or None

    tratamientos = datos.get("tratamientos", [])
    if not isinstance(tratamientos, list) or not tratamientos:
        errores["tratamientos"] = "Seleccione al menos un tratamiento."
        return errores, valores

    limpios, vistos = [], set()
    for item in tratamientos:
        tratamiento_id = _entero({"idtratamiento": item}, "idtratamiento", 1)
        if tratamiento_id is None or not _existe(
            "tratamiento", "idtratamiento", tratamiento_id
        ):
            errores["tratamientos"] = "Hay un tratamiento inválido."
            return errores, valores
        if tratamiento_id in vistos:
            errores["tratamientos"] = "No repita el mismo tratamiento."
            return errores, valores
        vistos.add(tratamiento_id)
        limpios.append(tratamiento_id)
    valores["tratamientos"] = limpios
    return errores, valores


def _totales_paquete(ids_tratamientos):
    marcas = ", ".join("?" for _ in ids_tratamientos)
    fila = query_one(
        f"""SELECT COALESCE(SUM(duracionMinutos), 0) AS duracion,
                   COALESCE(SUM(precio), 0) AS precio
            FROM tratamiento WHERE idtratamiento IN ({marcas})""",
        tuple(ids_tratamientos),
    )
    return fila["duracion"], fila["precio"]


def _guardar_detalle(idpaquete, ids_tratamientos):
    execute("DELETE FROM detalle_paquete WHERE paquete_idpaquete = ?",
            (idpaquete,), commit=False)
    for orden, tratamiento_id in enumerate(ids_tratamientos, start=1):
        execute(
            """INSERT INTO detalle_paquete
                   (orden, cantidad, paquete_idpaquete, tratamiento_idtratamiento)
               VALUES (?, 1, ?, ?)""",
            (orden, idpaquete, tratamiento_id), commit=False,
        )


@bp.post("/api/paquetes")
@requiere_rol("administrador")
@requiere_csrf
def crear_paquete():
    datos = _datos()
    if datos is None:
        return _error("Se esperaba un objeto JSON.")
    errores, valores = _validar_paquete(datos)
    if errores:
        return _error("Datos inválidos.", errores)
    duracion, precio = _totales_paquete(valores["tratamientos"])
    try:
        cursor = execute(
            """INSERT INTO paquete (nombrePaquete, precio, duracionTotalMinutos,
                      descripcion)
               VALUES (?, ?, ?, ?)""",
            (valores["nombrePaquete"], precio, duracion,
             valores["descripcion"]), commit=False,
        )
        idpaquete = cursor.lastrowid
        _guardar_detalle(idpaquete, valores["tratamientos"])
        commit()
    except sqlite3.IntegrityError:
        rollback()
        return _nombre_duplicado()
    return jsonify(mensaje="Paquete creado correctamente.",
                   idpaquete=idpaquete), 201


@bp.put("/api/paquetes/<int:idpaquete>")
@requiere_rol("administrador")
@requiere_csrf
def actualizar_paquete(idpaquete):
    if not _existe("paquete", "idpaquete", idpaquete):
        return _error("Paquete no encontrado.", estado=404)
    datos = _datos()
    if datos is None:
        return _error("Se esperaba un objeto JSON.")
    errores, valores = _validar_paquete(datos)
    if errores:
        return _error("Datos inválidos.", errores)
    duracion, precio = _totales_paquete(valores["tratamientos"])
    try:
        execute(
            """UPDATE paquete SET nombrePaquete = ?, precio = ?,
                      duracionTotalMinutos = ?, descripcion = ?
               WHERE idpaquete = ?""",
            (valores["nombrePaquete"], precio, duracion,
             valores["descripcion"], idpaquete), commit=False,
        )
        _guardar_detalle(idpaquete, valores["tratamientos"])
        commit()
    except sqlite3.IntegrityError:
        rollback()
        return _nombre_duplicado()
    return jsonify(mensaje="Paquete actualizado correctamente.")


@bp.delete("/api/paquetes/<int:idpaquete>")
@requiere_rol("administrador")
@requiere_csrf
def eliminar_paquete(idpaquete):
    if not _existe("paquete", "idpaquete", idpaquete):
        return _error("Paquete no encontrado.", estado=404)
    try:
        execute("DELETE FROM detalle_paquete WHERE paquete_idpaquete = ?",
                (idpaquete,), commit=False)
        execute("DELETE FROM paquete WHERE idpaquete = ?",
                (idpaquete,), commit=False)
        commit()
    except sqlite3.IntegrityError:
        rollback()
        return _error("No se puede eliminar: el paquete tiene ventas asociadas.",
                      estado=409)
    return jsonify(mensaje="Paquete eliminado correctamente.")
