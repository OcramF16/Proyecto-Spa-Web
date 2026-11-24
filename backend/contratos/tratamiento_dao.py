from abc import ABC, abstractmethod
from typing import List, Tuple, Optional

class TratamientoDAO(ABC):
    @abstractmethod
    def insertar(self, nombre: str, descripcion: Optional[str], duracion: int,
                 frecuencia_mensual: int, cod_categoria: int) -> Optional[int]:
        """Retorna el ID generado, o None si falla."""
        pass

    @abstractmethod
    def listar(self) -> List[Tuple[int, str, Optional[str], int, float, int, int, str]]:
        """
        Retorna lista de tuplas:
        (idtratamiento, nombreTratamiento, descripcion, duracionMinutos,
         precio, frecuenciaMensual, codCategoria, nombreCategoria)
        """
        pass

    @abstractmethod
    def actualizar(self, idtratamiento: int, nombre: str, descripcion: Optional[str],
                   duracion: int, frecuencia_mensual: int, cod_categoria: int) -> bool:
        pass

    @abstractmethod
    def eliminar(self, idtratamiento: int) -> bool:
        pass