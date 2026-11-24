import sqlite3
from typing import List, Dict, Optional

class Database:
    def __init__(self, db_path='SPA.db'):
        self.db_path = db_path
        self.connection = None
        self.cursor = None

    def connect(self) -> bool:
        try:
            self.connection = sqlite3.connect(self.db_path)
            self.connection.row_factory = sqlite3.Row   # Configurado antes de crear cursor
            self.connection.execute("PRAGMA foreign_keys = ON;")
            self.cursor = self.connection.cursor()
            self._crear_tablas()
            return True
        except sqlite3.Error as e:
            print(f"Error connecting to database: {e}")
            return False

    def _crear_tablas(self):
        sentencias = [
            """
                CREATE TABLE IF NOT EXISTS cliente (
                    idcliente INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombreCliente TEXT NOT NULL,
                    dni TEXT NOT NULL UNIQUE,
                    telefono TEXT,
                    email TEXT NOT NULL
                )
            """,
            """
                CREATE TABLE IF NOT EXISTS area (
                    idarea INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombreArea TEXT NOT NULL UNIQUE,
                    cantPersonalFijo INTEGER NOT NULL
                )
            """,
            """
                CREATE TABLE IF NOT EXISTS categoria (
                    codCategoria INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombreCategoria TEXT NOT NULL UNIQUE
                )
            """,
            """
                CREATE TABLE IF NOT EXISTS distrito (
                    codDistrito INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombreDistrito TEXT NOT NULL UNIQUE
                )
            """,
            """
                CREATE TABLE IF NOT EXISTS material (
                    idmaterial INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombreMaterial TEXT NOT NULL UNIQUE,
                    unidad TEXT NOT NULL,
                    stock REAL DEFAULT 0,
                    precioUnidad NUMERIC(10,2) DEFAULT 0
                )
            """,
            """
                CREATE TABLE IF NOT EXISTS paquete (
                    idpaquete INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombrePaquete TEXT NOT NULL UNIQUE,
                    precio NUMERIC(10,2) NOT NULL DEFAULT 0,
                    duracionTotalMinutos INTEGER NOT NULL,
                    descripcion TEXT
                )
            """,
            """
                CREATE TABLE IF NOT EXISTS personal (
                    idEmpleado INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombreEmpleado TEXT NOT NULL,
                    especialidad TEXT NOT NULL,
                    horasSemanales INTEGER NOT NULL,
                    dni TEXT NOT NULL UNIQUE,
                    telefono TEXT,
                    direccion TEXT,
                    area_idarea INTEGER NOT NULL,
                    distrito_codDistrito INTEGER NOT NULL,
                    tipoEmpleado TEXT NOT NULL,
                    FOREIGN KEY (area_idarea) REFERENCES area(idarea),
                    FOREIGN KEY (distrito_codDistrito) REFERENCES distrito(codDistrito)
                )
            """,
            """
                CREATE TABLE IF NOT EXISTS tratamiento (
                    idtratamiento INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombreTratamiento TEXT NOT NULL UNIQUE,
                    descripcion TEXT,
                    duracionMinutos INTEGER NOT NULL,
                    precio NUMERIC(10,2) NOT NULL DEFAULT 0,
                    frecuenciaMensual INTEGER DEFAULT 0,
                    categoria_codCategoria INTEGER NOT NULL,
                    FOREIGN KEY (categoria_codCategoria) REFERENCES categoria(codCategoria)
                )
            """,
            """
                CREATE TABLE IF NOT EXISTS tratamiento_personal (
                    personal_idEmpleado INTEGER NOT NULL,
                    tratamiento_idtratamiento INTEGER NOT NULL,
                    PRIMARY KEY (personal_idEmpleado, tratamiento_idtratamiento),
                    FOREIGN KEY (tratamiento_idtratamiento) REFERENCES tratamiento(idtratamiento),
                    FOREIGN KEY (personal_idEmpleado) REFERENCES personal(idEmpleado)
                )
            """,
            """
                CREATE TABLE IF NOT EXISTS material_tratamiento (
                    cantidadNecesaria NUMERIC(10,3) NOT NULL,
                    tratamiento_idtratamiento INTEGER NOT NULL,
                    material_idmaterial INTEGER NOT NULL,
                    PRIMARY KEY (tratamiento_idtratamiento, material_idmaterial),
                    FOREIGN KEY (tratamiento_idtratamiento) REFERENCES tratamiento(idtratamiento),
                    FOREIGN KEY (material_idmaterial) REFERENCES material(idmaterial)
                )
            """,
            """
                CREATE TABLE IF NOT EXISTS detalle_paquete (
                    orden INTEGER NOT NULL,
                    cantidad INTEGER DEFAULT 1,
                    paquete_idpaquete INTEGER NOT NULL,
                    tratamiento_idtratamiento INTEGER NOT NULL,
                    PRIMARY KEY (paquete_idpaquete, tratamiento_idtratamiento),
                    FOREIGN KEY (paquete_idpaquete) REFERENCES paquete(idpaquete),
                    FOREIGN KEY (tratamiento_idtratamiento) REFERENCES tratamiento(idtratamiento)
                )
            """,
            """
                CREATE TABLE IF NOT EXISTS venta_paquete (
                    idventa_paquete INTEGER PRIMARY KEY AUTOINCREMENT,
                    fechaCompra TEXT NOT NULL,
                    fechaInicio TEXT NOT NULL,
                    fechaFin TEXT NOT NULL,
                    precioVenta NUMERIC(10,2) NOT NULL,
                    cliente_idcliente INTEGER NOT NULL,
                    paquete_idpaquete INTEGER NOT NULL,
                    FOREIGN KEY (cliente_idcliente) REFERENCES cliente(idcliente),
                    FOREIGN KEY (paquete_idpaquete) REFERENCES paquete(idpaquete)
                )
            """,
            """
                CREATE TABLE IF NOT EXISTS cita (
                    idSolicitud INTEGER PRIMARY KEY AUTOINCREMENT,
                    fecha TEXT NOT NULL,
                    horaCita TEXT NOT NULL,
                    precioRegistrado NUMERIC(10,2) NOT NULL,
                    estado TEXT NOT NULL,
                    observaciones TEXT,
                    tratamiento_idtratamiento INTEGER NOT NULL,
                    cliente_idcliente INTEGER NOT NULL,
                    idventa_paquete INTEGER,
                    FOREIGN KEY (tratamiento_idtratamiento) REFERENCES tratamiento(idtratamiento),
                    FOREIGN KEY (cliente_idcliente) REFERENCES cliente(idcliente),
                    FOREIGN KEY (idventa_paquete) REFERENCES venta_paquete(idventa_paquete)
                )
            """,
            """
                CREATE TABLE IF NOT EXISTS area_suplente (
                    idarea INTEGER NOT NULL,
                    idEmpleado INTEGER NOT NULL,
                    observaciones TEXT,
                    PRIMARY KEY (idarea, idEmpleado),
                    FOREIGN KEY (idarea) REFERENCES area(idarea),
                    FOREIGN KEY (idEmpleado) REFERENCES personal(idEmpleado)
                )
            """,
            """
                CREATE TABLE IF NOT EXISTS asignacion_cita_personal (
                    rol TEXT,
                    observaciones TEXT,
                    cita_idSolicitud INTEGER NOT NULL,
                    personal_idEmpleado INTEGER NOT NULL,
                    PRIMARY KEY (cita_idSolicitud, personal_idEmpleado),
                    FOREIGN KEY (cita_idSolicitud) REFERENCES cita(idSolicitud),
                    FOREIGN KEY (personal_idEmpleado) REFERENCES personal(idEmpleado)
                )
            """,
            """
                CREATE TABLE IF NOT EXISTS material_cita (
                    cantidadUsada NUMERIC(10,3) NOT NULL,
                    cita_idSolicitud INTEGER NOT NULL,
                    material_idmaterial INTEGER NOT NULL,
                    PRIMARY KEY (cita_idSolicitud, material_idmaterial),
                    FOREIGN KEY (cita_idSolicitud) REFERENCES cita(idSolicitud),
                    FOREIGN KEY (material_idmaterial) REFERENCES material(idmaterial)
                )
            """
        ]
        for sentencia in sentencias:
            try:
                self.cursor.execute(sentencia)
            except sqlite3.Error as e:
                print(f"Advertencia: fallo de creacion de tabla: {e}")
                print(sentencia)
        self.connection.commit()

        # Triggers para recálculo automático de precios
        triggers = [
            """
            CREATE TRIGGER IF NOT EXISTS update_tratamiento_price_on_material_insert
            AFTER INSERT ON material_tratamiento
            BEGIN
                UPDATE tratamiento
                SET precio = (
                    SELECT COALESCE(SUM(mt.cantidadNecesaria * m.precioUnidad), 0)
                    FROM material_tratamiento mt
                    JOIN material m ON mt.material_idmaterial = m.idmaterial
                    WHERE mt.tratamiento_idtratamiento = NEW.tratamiento_idtratamiento
                )
                WHERE idtratamiento = NEW.tratamiento_idtratamiento;
            END;
            """,
            """
            CREATE TRIGGER IF NOT EXISTS update_tratamiento_price_on_material_update
            AFTER UPDATE OF cantidadNecesaria ON material_tratamiento
            BEGIN
                UPDATE tratamiento
                SET precio = (
                    SELECT COALESCE(SUM(mt.cantidadNecesaria * m.precioUnidad), 0)
                    FROM material_tratamiento mt
                    JOIN material m ON mt.material_idmaterial = m.idmaterial
                    WHERE mt.tratamiento_idtratamiento = NEW.tratamiento_idtratamiento
                )
                WHERE idtratamiento = NEW.tratamiento_idtratamiento;
            END;
            """,
            """
            CREATE TRIGGER IF NOT EXISTS update_tratamiento_price_on_material_delete
            AFTER DELETE ON material_tratamiento
            BEGIN
                UPDATE tratamiento
                SET precio = (
                    SELECT COALESCE(SUM(mt.cantidadNecesaria * m.precioUnidad), 0)
                    FROM material_tratamiento mt
                    JOIN material m ON mt.material_idmaterial = m.idmaterial
                    WHERE mt.tratamiento_idtratamiento = OLD.tratamiento_idtratamiento
                )
                WHERE idtratamiento = OLD.tratamiento_idtratamiento;
            END;
            """,
            """
            CREATE TRIGGER IF NOT EXISTS update_tratamiento_price_on_material_price_change
            AFTER UPDATE OF precioUnidad ON material
            BEGIN
                UPDATE tratamiento
                SET precio = (
                    SELECT COALESCE(SUM(mt.cantidadNecesaria * m.precioUnidad), 0)
                    FROM material_tratamiento mt
                    JOIN material m ON mt.material_idmaterial = m.idmaterial
                    WHERE mt.tratamiento_idtratamiento = NEW.idmaterial
                )
                WHERE idtratamiento IN (
                    SELECT mt.tratamiento_idtratamiento
                    FROM material_tratamiento mt
                    WHERE mt.material_idmaterial = NEW.idmaterial
                );
            END;
            """,
            """
            CREATE TRIGGER IF NOT EXISTS update_paquete_price_on_detail_insert
            AFTER INSERT ON detalle_paquete
            BEGIN
                UPDATE paquete
                SET precio = (
                    SELECT COALESCE(SUM(dp.cantidad * t.precio), 0)
                    FROM detalle_paquete dp
                    JOIN tratamiento t ON dp.tratamiento_idtratamiento = t.idtratamiento
                    WHERE dp.paquete_idpaquete = NEW.paquete_idpaquete
                )
                WHERE idpaquete = NEW.paquete_idpaquete;
            END;
            """,
            """
            CREATE TRIGGER IF NOT EXISTS update_paquete_price_on_detail_update
            AFTER UPDATE OF cantidad ON detalle_paquete
            BEGIN
                UPDATE paquete
                SET precio = (
                    SELECT COALESCE(SUM(dp.cantidad * t.precio), 0)
                    FROM detalle_paquete dp
                    JOIN tratamiento t ON dp.tratamiento_idtratamiento = t.idtratamiento
                    WHERE dp.paquete_idpaquete = NEW.paquete_idpaquete
                )
                WHERE idpaquete = NEW.paquete_idpaquete;
            END;
            """,
            """
            CREATE TRIGGER IF NOT EXISTS update_paquete_price_on_detail_delete
            AFTER DELETE ON detalle_paquete
            BEGIN
                UPDATE paquete
                SET precio = (
                    SELECT COALESCE(SUM(dp.cantidad * t.precio), 0)
                    FROM detalle_paquete dp
                    JOIN tratamiento t ON dp.tratamiento_idtratamiento = t.idtratamiento
                    WHERE dp.paquete_idpaquete = OLD.paquete_idpaquete
                )
                WHERE idpaquete = OLD.paquete_idpaquete;
            END;
            """
        ]
        for trigger in triggers:
            try:
                self.cursor.execute(trigger)
            except Exception as e:
                print(f"Info: {e}")
        self.connection.commit()

    def close(self):
        if self.connection:
            self.connection.close()

    def begin_transaction(self):
        self.cursor.execute("BEGIN TRANSACTION")

    def commit_transaction(self):
        self.connection.commit()

    def rollback_transaction(self):
        self.connection.rollback()

    def execute_query(self, query: str, params: tuple = None, commit: bool = True) -> bool:
        try:
            self.cursor.execute(query, params or ())
            if commit:
                self.connection.commit()
            return True
        except sqlite3.Error as e:
            print(f"Error de consulta: {e}")
            return False

    def fetch_all(self, query: str, params: tuple = None) -> List[Dict]:
        try:
            self.cursor.execute(query, params or ())
            rows = self.cursor.fetchall()
            return [dict(row) for row in rows]
        except sqlite3.Error as e:
            print(f"Error de consulta: {e}")
            return []

    def fetch_one(self, query: str, params: tuple = None) -> Optional[Dict]:
        try:
            self.cursor.execute(query, params or ())
            row = self.cursor.fetchone()
            return dict(row) if row else None
        except sqlite3.Error as e:
            print(f"Error de consulta: {e}")
            return None

    def get_last_insert_id(self) -> int:
        return self.cursor.lastrowid