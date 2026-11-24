from typing import List, Tuple, Optional
from contratos.distrito_dao import DistritoDAO

class DistritoMock(DistritoDAO):
    def __init__(self) -> None:
        self._datos: List[Tuple[int, str]] = []
        self._siguiente_id: int = 1

    def insertar(self, nombre_distrito: str) -> Optional[int]:
        nuevo = (self._siguiente_id, nombre_distrito)
        self._datos.append(nuevo)
        id_generado = self._siguiente_id
        self._siguiente_id += 1
        return id_generado

    def listar(self) -> List[Tuple[int, str]]:
        return self._datos.copy()

    def actualizar(self, cod_distrito: int, nombre_distrito: str) -> bool:
        actualizado = False
        for i in range(len(self._datos)):
            if self._datos[i][0] == cod_distrito:
                self._datos[i] = (cod_distrito, nombre_distrito)
                actualizado = True
        return actualizado

    def eliminar(self, cod_distrito: int) -> bool:
        eliminado = False
        for i in range(len(self._datos) - 1, -1, -1):
            if self._datos[i][0] == cod_distrito:
                del self._datos[i]
                eliminado = True
        return eliminado