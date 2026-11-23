from typing import List, Tuple, Optional, Dict
from contratos.area_dao import AreaDAO

class AreaMock(AreaDAO):
    def __init__(self) -> None:
        self._datos: List[Tuple[int, str, int]] = []
        self._siguiente_id: int = 1

    def insertar(self, nombre_area: str, cant_personal_fijo: int) -> Optional[int]:
        nuevo = (self._siguiente_id, nombre_area, cant_personal_fijo)
        self._datos.append(nuevo)
        id_generado = self._siguiente_id
        self._siguiente_id += 1
        return id_generado

    def listar(self) -> List[Tuple[int, str, int]]:
        return self._datos.copy()

    def actualizar(self, idarea: int, nombre_area: str, cant_personal_fijo: int) -> bool:
        actualizado = False
        for i in range(len(self._datos)):
            if self._datos[i][0] == idarea:
                self._datos[i] = (idarea, nombre_area, cant_personal_fijo)
                actualizado = True
        return actualizado

    def eliminar(self, idarea: int) -> bool:
        eliminado = False
        for i in range(len(self._datos) - 1, -1, -1):
            if self._datos[i][0] == idarea:
                del self._datos[i]
                eliminado = True
        return eliminado

    def obtener_personal_fijo(self, idarea: int) -> List[Dict]:
        return []

    def obtener_suplentes(self, idarea: int) -> List[Dict]:
        return []

    def contar_personal_fijo(self, idarea: int) -> int:
        return 0