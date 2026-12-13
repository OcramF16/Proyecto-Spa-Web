"""Datos demo (solo si la BD está vacía). Ejecutar después de seed_usuarios.py."""
import sqlite3

from config import DB_PATH
from migrate import migrar


def sembrar():
    migrar()
    con = sqlite3.connect(DB_PATH)
    con.execute("PRAGMA foreign_keys = ON")

    if con.execute("SELECT COUNT(*) FROM cliente").fetchone()[0] > 0:
        print("La base ya tiene clientes. No se siembra de nuevo.")
        con.close()
        return

    con.executemany("INSERT INTO area (nombreArea, cantPersonalFijo) VALUES (?, ?)", [
        ("Masajes", 2), ("Faciales", 1), ("Manicura y Pedicura", 1),
    ])
    con.executemany("INSERT INTO categoria (nombreCategoria) VALUES (?)", [
        ("Masajes",), ("Faciales",), ("Hidroterapia",),
    ])
    con.executemany("INSERT INTO distrito (nombreDistrito) VALUES (?)", [
        ("Centro",), ("Norte",), ("Sur",),
    ])
    con.executemany(
        "INSERT INTO material (nombreMaterial, unidad, stock, precioUnidad) VALUES (?, ?, ?, ?)",
        [("Aceite Esencial", "ml", 1000, 2.5),
         ("Crema Hidratante", "ml", 500, 1.8),
         ("Vendas", "unidad", 200, 0.5)],
    )
    con.executemany(
        """INSERT INTO personal (nombreEmpleado, especialidad, horasSemanales, dni,
           telefono, direccion, area_idarea, distrito_codDistrito, tipoEmpleado)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        [("Ana Pérez", "Masajista", 40, "11111111111", "76984534", "Calle 1", 1, 1, "fijo"),
         ("Carlos Gómez", "Esteticista", 35, "22222222222", "76123456", "Calle 2", 2, 2, "fijo"),
         ("Luisa Martínez", "Manicurista", 30, "33333333333", "76543210", "Calle 3", 3, 3, "fijo"),
         ("Pedro Sánchez", "Masajista", 20, "44444444444", "76459812", "Calle 4", 1, 1, "suplente")],
    )
    con.executemany(
        """INSERT INTO tratamiento (nombreTratamiento, descripcion, duracionMinutos,
           precio, frecuenciaMensual, categoria_codCategoria)
           VALUES (?, ?, ?, ?, ?, ?)""",
        [("Masaje Relajante", "Masaje con aceites", 60, 0, 2, 1),
         ("Limpieza Facial", "Limpieza profunda", 45, 0, 1, 2)],
    )
    con.executemany(
        "INSERT INTO material_tratamiento (cantidadNecesaria, tratamiento_idtratamiento, material_idmaterial) "
        "VALUES (?, ?, ?)",
        [(50, 1, 1), (2, 1, 3), (20, 2, 2)],
    )
    con.executemany(
        "INSERT INTO tratamiento_personal (personal_idEmpleado, tratamiento_idtratamiento) VALUES (?, ?)",
        [(1, 1), (4, 1), (2, 2)],
    )
    con.execute(
        "INSERT INTO paquete (nombrePaquete, precio, duracionTotalMinutos, descripcion) VALUES (?, ?, ?, ?)",
        ("Spa Relax", 0, 105, "Masaje + Facial"),
    )
    con.executemany(
        "INSERT INTO detalle_paquete (orden, cantidad, paquete_idpaquete, tratamiento_idtratamiento) "
        "VALUES (?, ?, ?, ?)",
        [(1, 1, 1, 1), (2, 1, 1, 2)],
    )
    con.executemany(
        "INSERT INTO cliente (nombreCliente, dni, telefono, email) VALUES (?, ?, ?, ?)",
        [("María López", "44444444444", "76458912", "maria@example.com"),
         ("Juan García", "55555555555", "76321654", "juan@example.com"),
         ("Elena Torres", "66666666666", "76123498", "elena@example.com")],
    )
    con.commit()
    con.close()
    print("Datos demo cargados.")


if __name__ == "__main__":
    sembrar()