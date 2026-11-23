from abc import ABC, abstractmethod
from typing import List, Tuple, Optional

class ClienteDAO(ABC):
    @abstractmethod
    def insertar(self, nombre: str, dni: str, telefono: str, email: str) -> Optional[int]:
        """Retorna el ID generado, o None si falla."""
        pass

    @abstractmethod
    def listar(self) -> List[Tuple[int, str, str, str, str]]:
        """Retorna lista de tuplas (idcliente, nombre, dni, telefono, email)."""
        pass

    @abstractmethod
    def actualizar(self, idcliente: int, nombre: str, dni: str, telefono: str, email: str) -> bool:
        """Retorna True si se actualizó al menos un registro, False en caso contrario."""
        pass

    @abstractmethod
    def eliminar(self, idcliente: int) -> bool:
        """Retorna True si se eliminó, False si no existía o falló."""
        pass