from typing import List, Tuple, Optional, Dict
from contratos.tratamiento_dao import TratamientoDAO
from contratos.categoria_dao import CategoriaDAO

class TratamientoMock(TratamientoDAO):
    def __init__(self, categoria_dao: CategoriaDAO) -> None:
        self._categoria_dao = categoria_dao
        self._datos: List[Tuple[int, str, Optional[str], int, float, int, int]] = []
        self._siguiente_id: int = 1
        self._personal_asignado: Dict[int, List[int]] = {}

    def _categoria_existe(self, cod: int) -> bool:
        for cat in self._categoria_dao.listar():
            if cat[0] == cod:
                return True
        return False

    def _nombre_categoria(self, cod: int) -> str:
        for cat in self._categoria_dao.listar():
            if cat[0] == cod:
                return cat[1]
        return "Desconocida"

    def insertar(self, nombre: str, descripcion: Optional[str], duracion: int,
                 frecuencia_mensual: int, cod_categoria: int) -> Optional[int]:
        if not self._categoria_existe(cod_categoria):
            return None
        precio = 0.0
        registro = (self._siguiente_id, nombre, descripcion, duracion, precio,
                    frecuencia_mensual, cod_categoria)
        self._datos.append(registro)
        id_generado = self._siguiente_id
        self._siguiente_id += 1
        return id_generado

    def listar(self) -> List[Tuple[int, str, Optional[str], int, float, int, int, str]]:
        resultado = []
        for reg in self._datos:
            idt, nom, desc, dur, prec, frec, codcat = reg
            resultado.append((idt, nom, desc, dur, prec, frec, codcat, self._nombre_categoria(codcat)))
        return resultado

    def actualizar(self, idtratamiento: int, nombre: str, descripcion: Optional[str],
                   duracion: int, frecuencia_mensual: int,
                   cod_categoria: int) -> bool:
        if not self._categoria_existe(cod_categoria):
            return False
        actualizado = False
        for i in range(len(self._datos)):
            if self._datos[i][0] == idtratamiento:
                _, _, _, _, precio, _, _ = self._datos[i]
                self._datos[i] = (idtratamiento, nombre, descripcion, duracion, precio,
                                  frecuencia_mensual, cod_categoria)
                actualizado = True
        return actualizado

    def eliminar(self, idtratamiento: int) -> bool:
        eliminado = False
        for i in range(len(self._datos) - 1, -1, -1):
            if self._datos[i][0] == idtratamiento:
                del self._datos[i]
                eliminado = True
        return eliminado

    def asignar_personal(self, idtratamiento: int, idempleado: int) -> bool:
        if idtratamiento not in self._personal_asignado:
            self._personal_asignado[idtratamiento] = []
        if idempleado not in self._personal_asignado[idtratamiento]:
            self._personal_asignado[idtratamiento].append(idempleado)
            return True
        return False

    def eliminar_personal_asignado(self, idtratamiento: int, idempleado: int) -> bool:
        if idtratamiento in self._personal_asignado and idempleado in self._personal_asignado[idtratamiento]:
            self._personal_asignado[idtratamiento].remove(idempleado)
            return True
        return False

    def listar_personal_asignado(self, idtratamiento: int) -> List[Dict]:
        empleados = []
        for emp_id in self._personal_asignado.get(idtratamiento, []):
            empleados.append({'idEmpleado': emp_id, 'nombreEmpleado': f"Empleado {emp_id}",'tipoEmpleado': 'fijo'})
        return empleados