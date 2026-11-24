from typing import List, Tuple, Optional
from contratos.categoria_dao import CategoriaDAO

class CategoriaMock(CategoriaDAO):
    def __init__(self) -> None:
        self._datos: List[Tuple[int, str]] = []
        self._siguiente_id: int = 1

    def insertar(self, nombre_categoria: str) -> Optional[int]:
        nuevo = (self._siguiente_id, nombre_categoria)
        self._datos.append(nuevo)
        id_generado = self._siguiente_id
        self._siguiente_id += 1
        return id_generado

    def listar(self) -> List[Tuple[int, str]]:
        return self._datos.copy()

    def actualizar(self, cod_categoria: int, nombre_categoria: str) -> bool:
        actualizado = False
        for i in range(len(self._datos)):
            if self._datos[i][0] == cod_categoria:
                self._datos[i] = (cod_categoria, nombre_categoria)
                actualizado = True
        return actualizado

    def eliminar(self, cod_categoria: int) -> bool:
        eliminado = False
        for i in range(len(self._datos) - 1, -1, -1):
            if self._datos[i][0] == cod_categoria:
                del self._datos[i]
                eliminado = True
        return eliminado