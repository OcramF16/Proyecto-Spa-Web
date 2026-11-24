from typing import List, Tuple, Optional
from datetime import date, datetime
from contratos.cita_dao import CitaDAO
from contratos.tratamiento_dao import TratamientoDAO
from contratos.cliente_dao import ClienteDAO
from contratos.venta_paquete_dao import VentaPaqueteDAO

class CitaMock(CitaDAO):
    def __init__(self, tratamiento_dao: TratamientoDAO, cliente_dao: ClienteDAO,
                 venta_dao: VentaPaqueteDAO) -> None:
        self._tratamiento_dao = tratamiento_dao
        self._cliente_dao = cliente_dao
        self._venta_dao = venta_dao
        self._datos: List[Tuple[int, date, datetime, float, str, Optional[str],
                                int, int, Optional[int]]] = []
        self._siguiente_id: int = 1

    def _tratamiento_existe(self, idtratamiento: int) -> bool:
        existe = False
        for t in self._tratamiento_dao.listar():
            if t[0] == idtratamiento:
                existe = True
        return existe

    def _nombre_tratamiento(self, idtratamiento: int) -> str:
        nombre = "Desconocido"
        for t in self._tratamiento_dao.listar():
            if t[0] == idtratamiento:
                nombre = t[1]
        return nombre

    def _cliente_existe(self, idcliente: int) -> bool:
        existe = False
        for c in self._cliente_dao.listar():
            if c[0] == idcliente:
                existe = True
        return existe

    def _nombre_cliente(self, idcliente: int) -> str:
        nombre = "Desconocido"
        for c in self._cliente_dao.listar():
            if c[0] == idcliente:
                nombre = c[1]
        return nombre

    def _venta_existe(self, idventa: int) -> bool:
        existe = False
        for v in self._venta_dao.listar():
            if v[0] == idventa:
                existe = True
        return existe

    def _nombre_paquete_de_venta(self, idventa: int) -> str:
        nombre = "Desconocido"
        for v in self._venta_dao.listar():
            if v[0] == idventa:
                # v[8] es nombrePaquete (índice 8 en listar de VentaPaqueteMock)
                nombre = v[8]
        return nombre

    def insertar(self, fecha: date, hora_cita: datetime, precio_registrado: float,
                 estado: str, observaciones: Optional[str],
                 tratamiento_id: int, cliente_id: int,
                 venta_paquete_id: Optional[int]) -> Optional[int]:
        id_generado = None
        valido = self._tratamiento_existe(tratamiento_id) and self._cliente_existe(cliente_id)
        if venta_paquete_id is not None:
            valido = valido and self._venta_existe(venta_paquete_id)
        if valido:
            nuevo = (self._siguiente_id, fecha, hora_cita, precio_registrado, estado,
                     observaciones, tratamiento_id, cliente_id, venta_paquete_id)
            self._datos.append(nuevo)
            id_generado = self._siguiente_id
            self._siguiente_id += 1
        return id_generado

    def listar(self) -> List[Tuple[int, date, datetime, float, str, Optional[str],
                                   int, str, int, str, Optional[int], Optional[str]]]:
        resultado = []
        for cita in self._datos:
            idsol, fec, horac, prec, est, obs, tid, cid, vid = cita
            resultado.append((idsol, fec, horac, prec, est, obs,
                              tid, self._nombre_tratamiento(tid),
                              cid, self._nombre_cliente(cid),
                              vid, self._nombre_paquete_de_venta(vid) if vid is not None else None))
        return resultado

    def actualizar(self, idsolicitud: int, fecha: date, hora_cita: datetime,
                   precio_registrado: float, estado: str,
                   observaciones: Optional[str], tratamiento_id: int,
                   cliente_id: int, venta_paquete_id: Optional[int]) -> bool:
        actualizado = False
        valido = self._tratamiento_existe(tratamiento_id) and self._cliente_existe(cliente_id)
        if venta_paquete_id is not None:
            valido = valido and self._venta_existe(venta_paquete_id)
        if valido:
            for i in range(len(self._datos)):
                if self._datos[i][0] == idsolicitud:
                    self._datos[i] = (idsolicitud, fecha, hora_cita, precio_registrado, estado,
                                      observaciones, tratamiento_id, cliente_id, venta_paquete_id)
                    actualizado = True
        return actualizado

    def eliminar(self, idsolicitud: int) -> bool:
        eliminado = False
        for i in range(len(self._datos) - 1, -1, -1):
            if self._datos[i][0] == idsolicitud:
                del self._datos[i]
                eliminado = True
        return eliminado