from abc import ABC, abstractmethod
from typing import List, Tuple, Optional

class PersonalDAO(ABC):
    @abstractmethod
    def insertar(self, nombre: str, especialidad: str, horas_semanales: int,
                 dni: str, telefono: Optional[str], direccion: Optional[str],
                 area_id: int, distrito_cod: int, tipo_empleado: str) -> Optional[int]:
        pass

    @abstractmethod
    def listar(self) -> List[Tuple[int, str, str, int, str, Optional[str], Optional[str],int, str, int, str, str]]:
        """
        Retorna lista de tuplas:
        (idEmpleado, nombreEmpleado, especialidad, horasSemanales, dni,
         telefono, area_idarea, nombreArea, distrito_codDistrito, nombreDistrito, tipoEmpleado)
        """
        pass

    @abstractmethod
    def actualizar(self, idempleado: int, nombre: str, especialidad: str,
                   horas_semanales: int, dni: str, telefono: Optional[str],
                   direccion: Optional[str], area_id: int, distrito_cod: int,
                   tipo_empleado: str) -> bool:
        pass

    @abstractmethod
    def eliminar(self, idempleado: int) -> bool:
        pass