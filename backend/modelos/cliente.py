from typing import List, Tuple, Optional, Dict
from contratos.cliente_dao import ClienteDAO
from GestionBD.Database import Database

class Cliente(ClienteDAO):
    def __init__(self, db: Database) -> None:
        self.db = db

    def insertar(self, nombre: str, dni: str, telefono: str, email: str) -> Optional[int]:
        nombre = nombre.strip().title()   # Para nombres usamos formato capitalizado, no minúsculas
        dni = dni.strip()
        email = email.strip().lower()
        if len(dni) != 11:
            raise ValueError('El DNI debe tener 11 caracteres')
        query = "INSERT INTO cliente (nombreCliente, dni, telefono, email) VALUES (?, ?, ?, ?)"
        if self.db.execute_query(query, (nombre, dni, telefono, email)):
            return self.db.get_last_insert_id()
        return None

    def listar(self) -> List[Tuple[int, str, str, str, str]]:
        registros = self.db.fetch_all("SELECT * FROM cliente ORDER BY nombreCliente")
        resultado = []
        for r in registros:
            resultado.append((r['idcliente'], r['nombreCliente'], r['dni'], r['telefono'], r['email']))
        return resultado

    def actualizar(self, idcliente: int, nombre: str, dni: str, telefono: str, email: str) -> bool:
        nombre = nombre.strip().title()
        dni = dni.strip()
        email = email.strip().lower()
        if len(dni) != 11:
            raise ValueError('El DNI debe tener 11 caracteres')
        query = """UPDATE cliente
                   SET nombreCliente = ?, dni = ?, telefono = ?, email = ?
                   WHERE idcliente = ?"""
        return self.db.execute_query(query, (nombre, dni, telefono, email, idcliente))

    def eliminar(self, idcliente: int) -> bool:
        resultado = self.db.execute_query("DELETE FROM cliente WHERE idcliente = ?", (idcliente,))
        if not resultado:
            raise ValueError("No se puede eliminar el cliente porque tiene citas o ventas asociadas.")
        return True

    def eliminar_con_dependencias(self, idcliente: int) -> bool:
        self.db.execute_query("DELETE FROM cita WHERE cliente_idcliente = ?", (idcliente,))
        self.db.execute_query("DELETE FROM venta_paquete WHERE cliente_idcliente = ?", (idcliente,))
        return self.db.execute_query("DELETE FROM cliente WHERE idcliente = ?", (idcliente,))
    
    def obtener_por_id(self, idcliente: int) -> Optional[Dict]:
        return self.db.fetch_one("SELECT * FROM cliente WHERE idcliente = ?", (idcliente,))