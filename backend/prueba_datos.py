import os
from datetime import date, datetime, timedelta
from GestionBD.Database import Database
from modelos.Categoria import Categoria
from modelos.Distrito import Distrito
from modelos.area import Area
from modelos.material import Material
from modelos.tratamiento import Tratamiento
from modelos.TablasIntermedias import (
    MaterialTratamiento,
    DetallePaquete,
    AreaSuplente,
    AsignacionCitaPersonal,
    TratamientoPersonal
)
from modelos.personal import Personal
from modelos.cliente import Cliente
from modelos.paquete import Paquete
from modelos.venta_paquete import VentaPaquete
from modelos.cita import Cita


def crear_datos_prueba():
    # Eliminar la base de datos existente para empezar desde cero
    db_path = 'SPA.db'
    if os.path.exists(db_path):
        os.remove(db_path)

    db = Database(db_path)
    if not db.connect():
        print("Error al conectar")
        return

    # Categorías (5)
    cat_dao = Categoria(db)
    id_cat1 = cat_dao.insertar("Masajes")
    id_cat2 = cat_dao.insertar("Faciales")
    id_cat3 = cat_dao.insertar("Hidroterapia")
    id_cat4 = cat_dao.insertar("Manicura")
    id_cat5 = cat_dao.insertar("Pedicura")

    # Distritos (3)
    dist_dao = Distrito(db)
    id_dist1 = dist_dao.insertar("Centro")
    id_dist2 = dist_dao.insertar("Norte")
    id_dist3 = dist_dao.insertar("Sur")

    # Áreas (3)
    area_dao = Area(db)
    id_area1 = area_dao.insertar("Masajes", 4)
    id_area2 = area_dao.insertar("Faciales", 3)
    id_area3 = area_dao.insertar("Manicura y Pedicura", 3)

    # Materiales (6)
    mat_dao = Material(db)
    id_mat1 = mat_dao.insertar("Aceite Esencial", "ml", 1000, 2.5)
    id_mat2 = mat_dao.insertar("Crema Hidratante", "ml", 500, 1.8)
    id_mat3 = mat_dao.insertar("Vendas", "unidad", 200, 0.5)
    id_mat4 = mat_dao.insertar("Esmalte", "unidad", 150, 1.2)
    id_mat5 = mat_dao.insertar("Gel Frío", "gramo", 3000, 0.3)
    id_mat6 = mat_dao.insertar("Exfoliante", "gramo", 800, 0.7)

    # Tratamientos (5)
    trat_dao = Tratamiento(db)
    id_trat1 = trat_dao.insertar("Masaje Relajante", "Masaje con aceites esenciales", 60, 2, id_cat1)
    id_trat2 = trat_dao.insertar("Limpieza Facial", "Limpieza profunda con vapor", 45, 1, id_cat2)
    id_trat3 = trat_dao.insertar("Vendaje Neuromuscular", "Aplicación de vendas", 30, 3, id_cat3)
    id_trat4 = trat_dao.insertar("Manicura Spa", "Manicura completa con esmalte", 40, 1, id_cat4)
    id_trat5 = trat_dao.insertar("Pedicura Spa", "Pedicura completa con exfoliación", 50, 1, id_cat5)

    # Asignar materiales a tratamientos
    mt = MaterialTratamiento(db)
    mt.asignar(id_trat1, id_mat1, 50)
    mt.asignar(id_trat1, id_mat5, 30)
    mt.asignar(id_trat2, id_mat2, 20)
    mt.asignar(id_trat2, id_mat6, 10)
    mt.asignar(id_trat3, id_mat3, 4)
    mt.asignar(id_trat4, id_mat4, 1)
    mt.asignar(id_trat5, id_mat6, 15)
    mt.asignar(id_trat5, id_mat4, 1)

    # Actualizar precios de tratamientos
    trat_dao.actualizar_precio(id_trat1)
    trat_dao.actualizar_precio(id_trat2)
    trat_dao.actualizar_precio(id_trat3)
    trat_dao.actualizar_precio(id_trat4)
    trat_dao.actualizar_precio(id_trat5)

    # Personal fijo y suplente (6)
    per_dao = Personal(db)
    id_per1 = per_dao.insertar("Ana Pérez", "Masajista", 40, "11111111111", "76984534", "Calle 1", id_area1, id_dist1, "fijo")
    id_per2 = per_dao.insertar("Carlos Gómez", "Esteticista", 35, "22222222222", "76123456", "Calle 2", id_area2, id_dist2, "fijo")
    id_per3 = per_dao.insertar("Luisa Martínez", "Manicurista", 30, "33333333333", "76543210", "Calle 3", id_area3, id_dist3, "fijo")
    id_per4 = per_dao.insertar("Pedro Sánchez", "Masajista", 20, "44444444444", "76459812", "Calle 4", id_area1, id_dist1, "suplente")
    id_per5 = per_dao.insertar("Marta Rodríguez", "Esteticista", 25, "55555555555", "76321456", "Calle 5", id_area2, id_dist2, "suplente")
    id_per6 = per_dao.insertar("Jorge Ramírez", "Pedicurista", 20, "66666666666", "76234567", "Calle 6", id_area3, id_dist3, "suplente")

    # Asignar personal fijo a tratamientos
    tp_dao = TratamientoPersonal(db)
    tp_dao.asignar(id_per1, id_trat1)
    tp_dao.asignar(id_per2, id_trat2)
    tp_dao.asignar(id_per3, id_trat4)  # ejemplo con manicurista

    # Asignar suplentes a áreas
    area_suplente_dao = AreaSuplente(db)
    area_suplente_dao.asignar(id_area1, id_per4, "Cubre fines de semana")
    area_suplente_dao.asignar(id_area2, id_per5, "Cubre feriados")
    area_suplente_dao.asignar(id_area3, id_per6, "Cubre turnos extra")

    # Paquetes (3)
    paq_dao = Paquete(db)
    id_paq1 = paq_dao.insertar("Spa Relax", 0, "Masaje + Facial")
    id_paq2 = paq_dao.insertar("Deportivo", 0, "Vendaje + Masaje")
    id_paq3 = paq_dao.insertar("Manos y Pies", 0, "Manicura + Pedicura")

    # Detalles de paquete
    det_paq = DetallePaquete(db)
    det_paq.agregar_detalle(id_paq1, id_trat1, 1, 1)
    det_paq.agregar_detalle(id_paq1, id_trat2, 2, 1)
    det_paq.agregar_detalle(id_paq2, id_trat3, 1, 2)
    det_paq.agregar_detalle(id_paq2, id_trat1, 2, 1)
    det_paq.agregar_detalle(id_paq3, id_trat4, 1, 1)
    det_paq.agregar_detalle(id_paq3, id_trat5, 2, 1)

    # Actualizar duraciones reales
    paq_dao.actualizar(id_paq1, "Spa Relax", paq_dao.calcular_duracion_total(id_paq1), "Masaje + Facial")
    paq_dao.actualizar(id_paq2, "Deportivo", paq_dao.calcular_duracion_total(id_paq2), "Vendaje + Masaje")
    paq_dao.actualizar(id_paq3, "Manos y Pies", paq_dao.calcular_duracion_total(id_paq3), "Manicura + Pedicura")

    # Clientes (4)
    cli_dao = Cliente(db)
    id_cli1 = cli_dao.insertar("María López", "44444444444", "76458912", "maria@example.com")
    id_cli2 = cli_dao.insertar("Juan García", "55555555555", "76321654", "juan@example.com")
    id_cli3 = cli_dao.insertar("Elena Torres", "66666666666", "76123498", "elena@example.com")
    id_cli4 = cli_dao.insertar("Ricardo Díaz", "77777777777", "76598732", "ricardo@example.com")

    # Ventas de paquetes (crea citas automáticamente) (4)
    venta_dao = VentaPaquete(db)
    hoy = date.today()
    venta1 = venta_dao.insertar(hoy, hoy + timedelta(days=7), hoy + timedelta(days=30), 0, id_cli1, id_paq1)
    venta2 = venta_dao.insertar(hoy - timedelta(days=10), hoy + timedelta(days=5), hoy + timedelta(days=20), 0, id_cli2, id_paq2)
    venta3 = venta_dao.insertar(hoy - timedelta(days=20), hoy + timedelta(days=1), hoy + timedelta(days=15), 0, id_cli3, id_paq3)
    venta4 = venta_dao.insertar(hoy - timedelta(days=30), hoy + timedelta(days=2), hoy + timedelta(days=25), 0, id_cli4, id_paq1)

    # Citas individuales adicionales (3, dentro del mes actual)
    cita_dao = Cita(db)
    cita1 = cita_dao.insertar(hoy, datetime.now().replace(hour=10, minute=0), 0,
                              "realizada", "Cita individual masaje", id_trat1, id_cli1, None)
    cita2 = cita_dao.insertar(hoy, datetime.now().replace(hour=15, minute=30), 0,
                              "realizada", "Cita individual facial", id_trat2, id_cli2, None)
    cita3 = cita_dao.insertar(hoy + timedelta(days=1), datetime.now().replace(hour=11, minute=0), 0,
                              "planificada", "Cita individual vendaje", id_trat3, id_cli3, None)

    # Asignar personal a las citas realizadas
    asignacion_dao = AsignacionCitaPersonal(db)
    asignacion_dao.asignar(cita1, id_per1, "Masajista")
    asignacion_dao.asignar(cita2, id_per2, "Esteticista")

    print("Base de datos creada desde cero y datos de prueba insertados correctamente.")
    db.close()


if __name__ == "__main__":
    crear_datos_prueba()