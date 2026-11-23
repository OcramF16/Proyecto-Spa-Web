from typing import List, Tuple, Optional
from contratos.paquete_dao import PaqueteDAO

class PaqueteMock(PaqueteDAO):
    def __init__(self) -> None:
        self._datos: List[Tuple[int, str, float, int, Optional[str]]] = []
        self._siguiente_id: int = 1

    def insertar(self, nombre: str, duracion: int, descripcion: Optional[str]) -> Optional[int]:
        precio = 0.0
        nuevo = (self._siguiente_id, nombre, precio, duracion, descripcion)
        self._datos.append(nuevo)
        id_generado = self._siguiente_id
        self._siguiente_id += 1
        return id_generado

    def listar(self) -> List[Tuple[int, str, float, int, Optional[str]]]:
        return self._datos.copy()

    def actualizar(self, idpaquete: int, nombre: str, duracion: int, descripcion: Optional[str]) -> bool:
        actualizado = False
        for i in range(len(self._datos)):
            if self._datos[i][0] == idpaquete:
                _, _, precio, _, _ = self._datos[i]
                self._datos[i] = (idpaquete, nombre, precio, duracion, descripcion)
                actualizado = True
        return actualizado

    def eliminar(self, idpaquete: int) -> bool:
        eliminado = False
        for i in range(len(self._datos) - 1, -1, -1):
            if self._datos[i][0] == idpaquete:
                del self._datos[i]
                eliminado = True
        return eliminado