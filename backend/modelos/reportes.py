from datetime import date
from typing import Dict, List
from GestionBD.Database import Database


class Reportes:
    def __init__(self, db: Database):
        self.db = db

    def informe_discrepancias(self, anio: int, mes: int) -> List[Dict]:
        mes_str = f"{anio:04d}-{mes:02d}"
        tratamientos = self.db.fetch_all("""
            SELECT t.idtratamiento, t.nombreTratamiento,
                   COUNT(CASE WHEN c.estado = 'planificada' THEN 1 END) as planificados,
                   COUNT(CASE WHEN c.estado = 'realizada' THEN 1 END) as realizados
            FROM tratamiento t
            LEFT JOIN cita c ON t.idtratamiento = c.tratamiento_idtratamiento
                AND strftime('%Y-%m', c.fecha) = ?
            GROUP BY t.idtratamiento
        """, (mes_str,))

        resultado = []
        for t in tratamientos:
            materiales = self.db.fetch_all("""
                SELECT m.idmaterial, m.nombreMaterial, mt.cantidadNecesaria
                FROM material_tratamiento mt
                JOIN material m ON mt.material_idmaterial = m.idmaterial
                WHERE mt.tratamiento_idtratamiento = ?
            """, (t['idtratamiento'],))

            for mat in materiales:
                planificado = mat['cantidadNecesaria'] * (t['planificados'] or 0)

                utilizado_row = self.db.fetch_one("""
                    SELECT COALESCE(SUM(mc.cantidadUsada), 0) as total
                    FROM material_cita mc
                    JOIN cita c ON mc.cita_idSolicitud = c.idSolicitud
                    WHERE c.tratamiento_idtratamiento = ?
                        AND c.estado = 'realizada'
                        AND strftime('%Y-%m', c.fecha) = ?
                        AND mc.material_idmaterial = ?
                """, (t['idtratamiento'], mes_str, mat['idmaterial']))
                utilizado = utilizado_row['total'] if utilizado_row else 0

                resultado.append({
                    'codTratamiento': t['idtratamiento'],
                    'nombreTratamiento': t['nombreTratamiento'],
                    'material': mat['nombreMaterial'],
                    'planificados': planificado,
                    'utilizados': utilizado,
                    'diferencia': planificado - utilizado
                })
        return resultado

    def listado_paquetes_vendidos(self) -> List[Dict]:
        paquetes = self.db.fetch_all("SELECT * FROM paquete ORDER BY nombrePaquete")
        resultado = []
        for p in paquetes:
            contenido = self.db.fetch_all("""
                SELECT t.nombreTratamiento, dp.cantidad, t.duracionMinutos
                FROM detalle_paquete dp
                JOIN tratamiento t ON dp.tratamiento_idtratamiento = t.idtratamiento
                WHERE dp.paquete_idpaquete = ?
                ORDER BY dp.orden
            """, (p['idpaquete'],))

            ventas = self.db.fetch_all("""
                SELECT v.idventa_paquete, v.fechaCompra, v.fechaInicio, v.fechaFin,
                    c.idcliente, c.nombreCliente
                FROM venta_paquete v
                JOIN cliente c ON v.cliente_idcliente = c.idcliente
                WHERE v.paquete_idpaquete = ?
                ORDER BY v.fechaCompra
            """, (p['idpaquete'],))

            resultado.append({
                'codigo': p['idpaquete'],
                'nombre': p['nombrePaquete'],
                'contenido': contenido,
                'precio': p['precio'],
                'duracion_total': p['duracionTotalMinutos'],
                'ventas': ventas
            })
        return resultado

    def informe_ingresos(self, anio: int, mes: int) -> Dict:
        mes_str = f"{anio:04d}-{mes:02d}"
        paquetes = self.db.fetch_one("""
            SELECT COUNT(*) as cantidad, COALESCE(SUM(precioVenta), 0) as ingresos
            FROM venta_paquete
            WHERE strftime('%Y-%m', fechaCompra) = ?
            """, (mes_str,))

        individuales = self.db.fetch_one("""
            SELECT COUNT(*) as cantidad, COALESCE(SUM(precioRegistrado), 0) as ingresos
            FROM cita
            WHERE idventa_paquete IS NULL
                AND estado = 'realizada'
                AND strftime('%Y-%m', fecha) = ?
        """, (mes_str,))

        total_servicios = (paquetes['cantidad'] or 0) + (individuales['cantidad'] or 0)
        total_ingresos = (paquetes['ingresos'] or 0) + (individuales['ingresos'] or 0)

        return {
            'mes': f"{anio}-{mes:02d}",
            'total_servicios': total_servicios,
            'cantidad_paquetes': paquetes['cantidad'] or 0,
            'ingresos_paquetes': paquetes['ingresos'] or 0,
            'cantidad_individuales': individuales['cantidad'] or 0,
            'ingresos_individuales': individuales['ingresos'] or 0,
            'ingresos_totales': total_ingresos,
        }

    def localizacion_personal(self) -> List[Dict]:
        resultado = []
        distritos = self.db.fetch_all("SELECT * FROM distrito ORDER BY nombreDistrito")
        for d in distritos:
            empleados = self.db.fetch_all("""
                SELECT nombreEmpleado, dni, direccion, telefono, tipoEmpleado
                FROM personal
                WHERE distrito_codDistrito = ?
                ORDER BY nombreEmpleado
            """, (d['codDistrito'],))
            if not empleados:
                resultado.append({
                    'distrito': d['nombreDistrito'],
                    'empleado': '(sin empleados)',
                    'dni': '-',
                    'telefono': '-',
                    'direccion': '-',
                    'tipoEmpleado': '-',
                })
                continue
            for emp in empleados:
                resultado.append({
                    'distrito': d['nombreDistrito'],
                    'empleado': emp['nombreEmpleado'],
                    'dni': emp['dni'],
                    'telefono': emp['telefono'] or "No especificado",
                    'direccion': emp['direccion'] or "No especificada",
                    'tipoEmpleado': emp['tipoEmpleado'],
                })
        return resultado

    def top_3_tratamientos(self) -> List[Dict]:
        query = """
            SELECT t.idtratamiento, t.nombreTratamiento, COALESCE(COUNT(c.idSolicitud),0) as total_citas
            FROM tratamiento t
            LEFT JOIN cita c ON t.idtratamiento = c.tratamiento_idtratamiento
                AND c.estado = 'realizada'
            GROUP BY t.idtratamiento
            ORDER BY total_citas DESC
            LIMIT 3
        """
        return self.db.fetch_all(query)

    def historial_cliente(self, idcliente: int, fecha_inicio: date, fecha_fin: date) -> Dict:
        citas = self.db.fetch_all("""
            SELECT c.idSolicitud, c.fecha, c.horaCita, t.nombreTratamiento, c.precioRegistrado
            FROM cita c
            JOIN tratamiento t ON c.tratamiento_idtratamiento = t.idtratamiento
            WHERE c.cliente_idcliente = ? 
                AND c.fecha BETWEEN ? AND ?
            ORDER BY c.fecha, c.horaCita
        """, (idcliente, fecha_inicio.isoformat(), fecha_fin.isoformat()))

        ventas = self.db.fetch_all("""
            SELECT v.idventa_paquete, v.fechaCompra, v.fechaInicio, v.fechaFin,
                p.nombrePaquete, v.precioVenta
            FROM venta_paquete v
            JOIN paquete p ON v.paquete_idpaquete = p.idpaquete
            WHERE v.cliente_idcliente = ? 
                AND v.fechaCompra BETWEEN ? AND ?
            ORDER BY v.fechaCompra
        """, (idcliente, fecha_inicio.isoformat(), fecha_fin.isoformat()))

        return {
            'cliente_id': idcliente,
            'citas': citas,
            'ventas_paquetes': ventas
        }

    def empleados_que_atendieron_cliente(self, idcliente: int) -> List[Dict]:
        query = """
           SELECT DISTINCT p.idEmpleado, p.nombreEmpleado, p.especialidad
           FROM personal p
           JOIN asignacion_cita_personal acp ON p.idEmpleado = acp.personal_idEmpleado
           JOIN cita c ON acp.cita_idSolicitud = c.idSolicitud
           WHERE c.cliente_idcliente = ?
           ORDER BY p.nombreEmpleado 
        """
        return self.db.fetch_all(query, (idcliente,))