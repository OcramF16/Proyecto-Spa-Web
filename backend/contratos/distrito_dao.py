from abc import ABC, abstractmethod
from typing import List, Tuple, Optional

class DistritoDAO(ABC):
    @abstractmethod
    def insertar(self, nombre_distrito: str) -> Optional[int]:
        pass

    @abstractmethod
    def listar(self) -> List[Tuple[int, str]]:
        pass

    @abstractmethod
    def actualizar(self, cod_distrito: int, nombre_distrito: str) -> bool:
        pass

    @abstractmethod
    def eliminar(self, cod_distrito: int) -> bool:
        pass