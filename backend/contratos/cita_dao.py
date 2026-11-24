from abc import ABC, abstractmethod
from typing import List, Tuple, Optional
from datetime import date, datetime

class CitaDAO(ABC):
    @abstractmethod
    def insertar(self, fecha: date, hora_cita: datetime, precio_registrado: float,
                 estado: str, observaciones: Optional[str],
                 tratamiento_id: int, cliente_id: int,
                 venta_paquete_id: Optional[int]) -> Optional[int]:
        """Retorna el ID generado, o None si falla."""
        pass

    @abstractmethod
    def listar(self) -> List[Tuple[int, date, datetime, float, str, Optional[str],
                                   int, str, int, str, Optional[int], Optional[str]]]:
        """
        Retorna lista de tuplas:
        (idSolicitud, fecha, horaCita, precioRegistrado, estado, observaciones,
         tratamiento_id, nombreTratamiento, cliente_id, nombreCliente,
         idventa_paquete, nombrePaquete)
        """
        pass

    @abstractmethod
    def actualizar(self, idsolicitud: int, fecha: date, hora_cita: datetime,
                   precio_registrado: float, estado: str,
                   observaciones: Optional[str], tratamiento_id: int,
                   cliente_id: int, venta_paquete_id: Optional[int]) -> bool:
        pass

    @abstractmethod
    def eliminar(self, idsolicitud: int) -> bool:
        pass