from typing import List, Tuple, Optional
from contratos.cliente_dao import ClienteDAO

class ClienteMock(ClienteDAO):
    def __init__(self) -> None:
        self._datos: List[Tuple[int, str, str, str, str]] = []
        self._siguiente_id: int = 1

    def insertar(self, nombre: str, dni: str, telefono: str, email: str) -> Optional[int]:
        nuevo = (self._siguiente_id, nombre, dni, telefono, email)
        self._datos.append(nuevo)
        id_generado = self._siguiente_id
        self._siguiente_id += 1
        return id_generado

    def listar(self) -> List[Tuple[int, str, str, str, str]]:
        return self._datos.copy()

    def actualizar(self, idcliente: int, nombre: str, dni: str, telefono: str, email: str) -> bool:
        actualizado = False
        for i in range(len(self._datos)):
            if self._datos[i][0] == idcliente:
                self._datos[i] = (idcliente, nombre, dni, telefono, email)
                actualizado = True
        return actualizado

    def eliminar(self, idcliente: int) -> bool:
        eliminado = False
        for i in range(len(self._datos) - 1, -1, -1):  # recorremos al revés para eliminar sin afectar índices
            if self._datos[i][0] == idcliente:
                del self._datos[i]
                eliminado = True
        return eliminado