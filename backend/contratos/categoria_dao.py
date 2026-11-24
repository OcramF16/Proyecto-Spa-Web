from abc import ABC, abstractmethod
from typing import List, Tuple, Optional

class CategoriaDAO(ABC):
    @abstractmethod
    def insertar(self, nombre_categoria: str) -> Optional[int]:
        pass

    @abstractmethod
    def listar(self) -> List[Tuple[int, str]]:
        pass

    @abstractmethod
    def actualizar(self, cod_categoria: int, nombre_categoria: str) -> bool:
        pass

    @abstractmethod
    def eliminar(self, cod_categoria: int) -> bool:
        pass