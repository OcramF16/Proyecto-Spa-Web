from abc import ABC, abstractmethod
from typing import List, Tuple, Optional

class PaqueteDAO(ABC):
    @abstractmethod
    def insertar(self, nombre: str, duracion: int, descripcion: Optional[str]) -> Optional[int]:
        pass

    @abstractmethod
    def listar(self) -> List[Tuple[int, str, float, int, Optional[str]]]:
        """Retorna (idpaquete, nombrePaquete, precio, duracionTotalMinutos, descripcion)."""
        pass

    @abstractmethod
    def actualizar(self, idpaquete: int, nombre: str, duracion: int, descripcion: Optional[str]) -> bool:
        pass

    @abstractmethod
    def eliminar(self, idpaquete: int) -> bool:
        pass