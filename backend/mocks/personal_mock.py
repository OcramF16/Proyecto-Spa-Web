from typing import List, Tuple, Optional
from contratos.personal_dao import PersonalDAO
from contratos.area_dao import AreaDAO
from contratos.distrito_dao import DistritoDAO

class PersonalMock(PersonalDAO):
    def __init__(self, area_dao: AreaDAO, distrito_dao: DistritoDAO) -> None:
        self._area_dao = area_dao
        self._distrito_dao = distrito_dao
        self._datos: List[Tuple[int, str, str, int, str, Optional[str], Optional[str],int, int, str]] = []
        self._siguiente_id: int = 1

    def _area_existe(self, idarea: int) -> bool:
        for a in self._area_dao.listar():
            if a[0] == idarea:
                return True
        return False

    def _nombre_area(self, idarea: int) -> str:
        for a in self._area_dao.listar():
            if a[0] == idarea:
                return a[1]
        return "Desconocida"

    def _distrito_existe(self, cod: int) -> bool:
        for d in self._distrito_dao.listar():
            if d[0] == cod:
                return True
        return False

    def _nombre_distrito(self, cod: int) -> str:
        for d in self._distrito_dao.listar():
            if d[0] == cod:
                return d[1]
        return "Desconocido"

    def insertar(self, nombre: str, especialidad: str, horas_semanales: int,
                 dni: str, telefono: Optional[str], direccion: Optional[str],
                 area_id: int, distrito_cod: int, tipo_empleado: str) -> Optional[int]:
        if not self._area_existe(area_id) or not self._distrito_existe(distrito_cod):
            return None
        nuevo = (self._siguiente_id, nombre, especialidad, horas_semanales, dni,
                 telefono, direccion, area_id, distrito_cod, tipo_empleado)
        self._datos.append(nuevo)
        id_generado = self._siguiente_id
        self._siguiente_id += 1
        return id_generado

    def listar(self) -> List[Tuple[int, str, str, int, str, Optional[str], Optional[str], int, str, int, str, str]]:
        resultado = []
        for reg in self._datos:
            idemp, nom, esp, horas, dni, tel, direc, area, dist, tipo = reg
            resultado.append((idemp, nom, esp, horas, dni, tel, direc,
                              area, self._nombre_area(area),
                              dist, self._nombre_distrito(dist), tipo))
        return resultado

    def actualizar(self, idempleado: int, nombre: str, especialidad: str,
                   horas_semanales: int, dni: str, telefono: Optional[str],
                   direccion: Optional[str], area_id: int, distrito_cod: int,
                   tipo_empleado: str) -> bool:
        if not self._area_existe(area_id) or not self._distrito_existe(distrito_cod):
            return False
        actualizado = False
        for i in range(len(self._datos)):
            if self._datos[i][0] == idempleado:
                self._datos[i] = (idempleado, nombre, especialidad, horas_semanales,
                                  dni, telefono, direccion, area_id, distrito_cod, tipo_empleado)
                actualizado = True
        return actualizado

    def eliminar(self, idempleado: int) -> bool:
        eliminado = False
        for i in range(len(self._datos) - 1, -1, -1):
            if self._datos[i][0] == idempleado:
                del self._datos[i]
                eliminado = True
        return eliminado