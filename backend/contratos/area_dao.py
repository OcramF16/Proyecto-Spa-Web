from abc import ABC, abstractmethod
from typing import List, Tuple, Optional

class AreaDAO(ABC):
    @abstractmethod
    def insertar(self, nombre_area: str, cant_personal_fijo: int) -> Optional[int]:
        """Retorna el ID generado, o None si falla."""
        pass

    @abstractmethod
    def listar(self) -> List[Tuple[int, str, int]]:
        """Retorna lista de tuplas (idarea, nombreArea, cantPersonalFijo)."""
        pass

    @abstractmethod
    def actualizar(self, idarea: int, nombre_area: str, cant_personal_fijo: int) -> bool:
        """Retorna True si se actualizó, False en caso contrario."""
        pass

    @abstractmethod
    def eliminar(self, idarea: int) -> bool:
        """Retorna True si se eliminó, False si no existía o falló."""
        pass