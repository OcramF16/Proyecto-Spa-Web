from abc import ABC, abstractmethod
from typing import List, Tuple, Optional

class MaterialDAO(ABC):
    @abstractmethod
    def insertar(self, nombre_material: str, unidad: str, stock: float, precio_unidad: float) -> Optional[int]:
        """Retorna el ID generado, o None si falla."""
        pass

    @abstractmethod
    def listar(self) -> List[Tuple[int, str, str, float, float]]:
        """Retorna lista de tuplas (idmaterial, nombreMaterial, unidad)."""
        pass

    @abstractmethod
    def actualizar(self, idmaterial: int, nombre_material: str, unidad: str, stock: float, precio_unidad: float) -> bool:
        """Retorna True si se actualizó, False en caso contrario."""
        pass

    @abstractmethod
    def eliminar(self, idmaterial: int) -> bool:
        """Retorna True si se eliminó, False si no existía o falló."""
        pass