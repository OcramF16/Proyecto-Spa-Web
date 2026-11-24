from typing import List, Tuple, Optional
from datetime import date
from contratos.venta_paquete_dao import VentaPaqueteDAO
from contratos.cliente_dao import ClienteDAO
from contratos.paquete_dao import PaqueteDAO

class VentaPaqueteMock(VentaPaqueteDAO):
    def __init__(self, cliente_dao: ClienteDAO, paquete_dao: PaqueteDAO) -> None:
        self._cliente_dao = cliente_dao
        self._paquete_dao = paquete_dao
        self._datos: List[Tuple[int, date, date, date, float, int, int]] = []
        self._siguiente_id: int = 1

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

    def _paquete_existe(self, idpaquete: int) -> bool:
        existe = False
        for p in self._paquete_dao.listar():
            if p[0] == idpaquete:
                existe = True
        return existe

    def _nombre_paquete(self, idpaquete: int) -> str:
        nombre = "Desconocido"
        for p in self._paquete_dao.listar():
            if p[0] == idpaquete:
                nombre = p[1]
        return nombre

    def insertar(self, fecha_compra: date, fecha_inicio: date, fecha_fin: date,
                 precio_venta: float, cliente_id: int, paquete_id: int) -> Optional[int]:
        id_generado = None
        if self._cliente_existe(cliente_id) and self._paquete_existe(paquete_id):
            nuevo = (self._siguiente_id, fecha_compra, fecha_inicio, fecha_fin, precio_venta,
                     cliente_id, paquete_id)
            self._datos.append(nuevo)
            id_generado = self._siguiente_id
            self._siguiente_id += 1
        return id_generado

    def listar(self) -> List[Tuple[int, date, date, date, float, int, str, int, str]]:
        resultado = []
        for v in self._datos:
            idv, fc, fi, ff, pv, cid, pid = v
            resultado.append((idv, fc, fi, ff, pv,
                              cid, self._nombre_cliente(cid),
                              pid, self._nombre_paquete(pid)))
        return resultado

    def actualizar(self, idventa: int, fecha_compra: date, fecha_inicio: date,
                   fecha_fin: date, precio_venta: float, cliente_id: int,
                   paquete_id: int) -> bool:
        actualizado = False
        if self._cliente_existe(cliente_id) and self._paquete_existe(paquete_id):
            for i in range(len(self._datos)):
                if self._datos[i][0] == idventa:
                    self._datos[i] = (idventa, fecha_compra, fecha_inicio, fecha_fin,
                                      precio_venta, cliente_id, paquete_id)
                    actualizado = True
        return actualizado

    def eliminar(self, idventa: int) -> bool:
        eliminado = False
        for i in range(len(self._datos) - 1, -1, -1):
            if self._datos[i][0] == idventa:
                del self._datos[i]
                eliminado = True
        return eliminado