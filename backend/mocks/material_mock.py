from typing import List, Tuple, Optional
from contratos.material_dao import MaterialDAO

class MaterialMock(MaterialDAO):
    def __init__(self) -> None:
        self._datos: List[Tuple[int, str, str, float, float]] = []
        self._siguiente_id: int = 1

    def insertar(self, nombre_material: str, unidad: str, stock: float, precio_unidad: float) -> Optional[int]:
        nuevo = (self._siguiente_id, nombre_material, unidad, stock, precio_unidad)
        self._datos.append(nuevo)
        id_generado = self._siguiente_id
        self._siguiente_id += 1
        return id_generado

    def listar(self) -> List[Tuple[int, str, str, float, float]]:
        return self._datos.copy()

    def actualizar(self, idmaterial: int, nombre_material: str, unidad: str, stock: float, precio_unidad: float) -> bool:
        actualizado = False
        for i in range(len(self._datos)):
            if self._datos[i][0] == idmaterial:
                self._datos[i] = (idmaterial, nombre_material, unidad, stock, precio_unidad)
                actualizado = True
        return actualizado

    def eliminar(self, idmaterial: int) -> bool:
        eliminado = False
        for i in range(len(self._datos) - 1, -1, -1):
            if self._datos[i][0] == idmaterial:
                del self._datos[i]
                eliminado = True
        return eliminado