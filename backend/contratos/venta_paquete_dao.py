from abc import ABC, abstractmethod
from typing import List, Tuple, Optional
from datetime import date

class VentaPaqueteDAO(ABC):
    @abstractmethod
    def insertar(self, fecha_compra: date, fecha_inicio: date, fecha_fin: date,
                 precio_venta: float, cliente_id: int, paquete_id: int) -> Optional[int]:
        pass

    @abstractmethod
    def listar(self) -> List[Tuple[int, date, date, date, float, int, str, int, str]]:
        """
        Retorna (idventa, fechaCompra, fechaInicio, fechaFin, precioVenta,
                 cliente_id, nombreCliente, paquete_id, nombrePaquete)
        """
        pass

    @abstractmethod
    def actualizar(self, idventa: int, fecha_compra: date, fecha_inicio: date,
                   fecha_fin: date, precio_venta: float, cliente_id: int,
                   paquete_id: int) -> bool:
        pass

    @abstractmethod
    def eliminar(self, idventa: int) -> bool:
        pass