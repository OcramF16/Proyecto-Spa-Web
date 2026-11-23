import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date, datetime
from typing import Optional
from modelos.reportes import Reportes
from interfaces.utiles_ui import configurar_ventana


def centrar_ventana(ventana, ancho, alto):
    pantalla_ancho = ventana.winfo_screenwidth()
    pantalla_alto = ventana.winfo_screenheight()
    x = (pantalla_ancho - ancho) // 2
    y = (pantalla_alto - alto) // 2
    ventana.geometry(f"{ancho}x{alto}+{x}+{y}")


def mostrar_resultados_tabla(titulo, columnas, datos):
    win = tk.Toplevel()
    win.title(titulo)
    centrar_ventana(win, 900, 500)

    frame = ttk.Frame(win, padding="10")
    frame.pack(fill=tk.BOTH, expand=True)

    tree = ttk.Treeview(frame, columns=columnas, show='headings')

    nombres_legibles = {
        'idtratamiento': 'ID Tratamiento',
        'nombreTratamiento': 'Nombre del Tratamiento',
        'total_citas': 'Total de Citas',
        'codigo': 'Código',
        'nombre': 'Nombre',
        'contenido': 'Contenido',
        'precio': 'Precio',
        'duracion_total': 'Duración Total (min)',
        'idcliente': 'ID Cliente',
        'nombreCliente': 'Nombre del Cliente',
        'codTratamiento': 'Código Tratamiento',
        'material': 'Material',
        'planificados': 'Planificados',
        'utilizados': 'Utilizados',
        'diferencia': 'Diferencia',
        'mes': 'Mes',
        'total_servicios': 'Total Servicios',
        'cantidad_paquetes': 'Cantidad Paquetes',
        'ingresos_paquetes': 'Ingresos Paquetes',
        'cantidad_individuales': 'Cantidad Individuales',
        'ingresos_individuales': 'Ingresos Individuales',
        'ingresos_totales': 'Ingresos Totales',
        'distrito': 'Distrito',
        'nombreEmpleado': 'Nombre Empleado',
        'dni': 'DNI',
        'direccion': 'Dirección',
        'telefono': 'Teléfono',
        'idEmpleado': 'ID Empleado',
        'especialidad': 'Especialidad'
    }

    for col in columnas:
        texto = nombres_legibles.get(col, col.replace('_', ' ').title())
        tree.heading(col, text=texto)
        tree.column(col, width=120, anchor='center')

    scrollbar_v = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=tree.yview)
    tree.configure(yscrollcommand=scrollbar_v.set)
    scrollbar_h = ttk.Scrollbar(frame, orient=tk.HORIZONTAL, command=tree.xview)
    tree.configure(xscrollcommand=scrollbar_h.set)

    tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
    scrollbar_v.pack(side=tk.RIGHT, fill=tk.Y)
    scrollbar_h.pack(side=tk.BOTTOM, fill=tk.X)

    for dato in datos:
        if isinstance(dato, dict):
            valores = [dato.get(col, '') for col in columnas]
        else:
            valores = dato
        tree.insert('', tk.END, values=valores)


class ReportesFrame(ttk.Frame):
    def __init__(self, parent, reportes: Reportes):
        super().__init__(parent)
        self.reportes = reportes
        self._crear_widgets()

    def _crear_widgets(self):
        frame = ttk.Frame(self, padding="20 15")
        frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(frame, text="Reportes del Sistema", font=('Segoe UI', 14, 'bold')).pack(pady=10)

        botones = [
            ("Discrepancias Mensuales", self._abrir_discrepancias),
            ("Paquetes Vendidos", self._abrir_paquetes_vendidos),
            ("Ingresos Mensuales", self._abrir_ingresos),
            ("Personal por Distrito", self._abrir_localizacion),
            ("Tratamientos Más Solicitados", self._abrir_top3),
            ("Historial de Cliente", self._abrir_historial),
            ("Empleados que Atendieron Cliente", self._abrir_empleados)
        ]

        for texto, comando in botones:
            ttk.Button(frame, text=texto, width=35, command=comando).pack(pady=5)

    def _validar_entero(self, texto, nombre_campo="Valor"):
        try:
            return int(texto)
        except ValueError:
            raise ValueError(f"{nombre_campo} debe ser un número entero.")

    def _validar_fecha(self, texto, nombre_campo="Fecha"):
        if not texto:
            raise ValueError(f"{nombre_campo} es obligatoria.")
        try:
            return date.fromisoformat(texto)
        except ValueError:
            raise ValueError(f"{nombre_campo} debe tener formato YYYY-MM-DD.")

    def _abrir_discrepancias(self):
        win = tk.Toplevel(self)
        win.title("Discrepancias Mensuales")
        centrar_ventana(win, 300, 250)

        ttk.Label(win, text="Año:").pack(pady=5)
        entry_anio = ttk.Entry(win)
        entry_anio.pack()
        ttk.Label(win, text="Mes (1-12):").pack(pady=5)
        entry_mes = ttk.Entry(win)
        entry_mes.pack()

        def generar():
            try:
                anio = self._validar_entero(entry_anio.get(), "Año")
                mes = self._validar_entero(entry_mes.get(), "Mes")
                if not (1 <= mes <= 12):
                    raise ValueError("Mes debe estar entre 1 y 12.")
                datos = self.reportes.informe_discrepancias(anio, mes)
                if datos:
                    columnas = ['codTratamiento', 'nombreTratamiento', 'material',
                                'planificados', 'utilizados', 'diferencia']
                    mostrar_resultados_tabla("Discrepancias", columnas, datos)
                else:
                    messagebox.showinfo("Sin datos", "No hay datos para el período.")
                win.destroy()
            except Exception as e:
                messagebox.showerror("Error", str(e))

        ttk.Button(win, text="Generar", command=generar).pack(pady=20)

    def _abrir_paquetes_vendidos(self):
        datos = self.reportes.listado_paquetes_vendidos()
        filas = []
        for p in datos:
            contenido = ", ".join([f"{c['nombreTratamiento']} x{c['cantidad']}" for c in p['contenido']]) if p['contenido'] else "Sin tratamientos"
            for v in p['ventas']:
                filas.append((p['codigo'], p['nombre'], contenido,
                              f"{p['precio']:.2f}",
                              p['duracion_total'], v['idcliente'], v['nombreCliente']))
        columnas = ['codigo', 'nombre', 'contenido', 'precio', 'duracion_total',
                    'idcliente', 'nombreCliente']
        mostrar_resultados_tabla("Paquetes Vendidos", columnas, filas)

    def _abrir_ingresos(self):
        win = tk.Toplevel(self)
        win.title("Ingresos Mensuales")
        centrar_ventana(win, 300, 250)

        ttk.Label(win, text="Año:").pack(pady=5)
        entry_anio = ttk.Entry(win)
        entry_anio.pack()
        ttk.Label(win, text="Mes (1-12):").pack(pady=5)
        entry_mes = ttk.Entry(win)
        entry_mes.pack()

        def generar():
            try:
                anio = self._validar_entero(entry_anio.get(), "Año")
                mes = self._validar_entero(entry_mes.get(), "Mes")
                if not (1 <= mes <= 12):
                    raise ValueError("Mes debe estar entre 1 y 12.")
                datos = self.reportes.informe_ingresos(anio, mes)
                filas = [datos]
                columnas = ['mes', 'total_servicios', 'cantidad_paquetes', 'ingresos_paquetes',
                            'cantidad_individuales', 'ingresos_individuales', 'ingresos_totales']
                mostrar_resultados_tabla("Ingresos", columnas, filas)
                win.destroy()
            except Exception as e:
                messagebox.showerror("Error", str(e))

        ttk.Button(win, text="Generar", command=generar).pack(pady=20)

    def _abrir_localizacion(self):
        datos = self.reportes.localizacion_personal()
        filas = []
        for d in datos:
            for emp in d['empleados']:
                filas.append((d['distrito'], emp['nombreEmpleado'], emp['dni'],
                              emp['direccion'] or "No especificada",
                              emp['telefono'] or "No especificado"))
        columnas = ['distrito', 'nombreEmpleado', 'dni', 'direccion', 'telefono']
        mostrar_resultados_tabla("Personal por Distrito", columnas, filas)

    def _abrir_top3(self):
        datos = self.reportes.top_3_tratamientos()
        columnas = ['idtratamiento', 'nombreTratamiento', 'total_citas']
        mostrar_resultados_tabla("Tratamientos Más Solicitados", columnas, datos)

    def _abrir_historial(self):
        win = tk.Toplevel(self)
        win.title("Historial de Cliente")
        centrar_ventana(win, 400, 350)

        ttk.Label(win, text="ID Cliente:").pack(pady=5)
        entry_id = ttk.Entry(win)
        entry_id.pack()
        ttk.Label(win, text="Fecha Inicio (YYYY-MM-DD):").pack(pady=5)
        entry_ini = ttk.Entry(win)
        entry_ini.pack()
        ttk.Label(win, text="Fecha Fin (YYYY-MM-DD):").pack(pady=5)
        entry_fin = ttk.Entry(win)
        entry_fin.pack()

        def generar():
            try:
                idcliente = self._validar_entero(entry_id.get(), "ID Cliente")
                fecha_ini = self._validar_fecha(entry_ini.get(), "Fecha Inicio")
                fecha_fin = self._validar_fecha(entry_fin.get(), "Fecha Fin")
                datos = self.reportes.historial_cliente(idcliente, fecha_ini, fecha_fin)

                win_resultado = tk.Toplevel()
                win_resultado.title("Historial")
                centrar_ventana(win_resultado, 800, 500)

                frame = ttk.Frame(win_resultado, padding="10")
                frame.pack(fill=tk.BOTH, expand=True)

                tree = ttk.Treeview(frame, columns=('tipo', 'fecha', 'hora', 'detalle', 'precio'), show='headings')
                tree.heading('tipo', text='Tipo')
                tree.heading('fecha', text='Fecha')
                tree.heading('hora', text='Hora')
                tree.heading('detalle', text='Detalle')
                tree.heading('precio', text='Precio')
                tree.column('tipo', width=100, anchor='center')
                tree.column('fecha', width=120, anchor='center')
                tree.column('hora', width=100, anchor='center')
                tree.column('detalle', width=300)
                tree.column('precio', width=100, anchor='center')

                for c in datos['citas']:
                    hora_str = c['horaCita']
                    if isinstance(hora_str, datetime):
                        hora_str = hora_str.strftime('%H:%M')
                    elif isinstance(hora_str, str) and 'T' in hora_str:
                        hora_str = hora_str.split('T')[1][:5]
                    tree.insert('', tk.END, values=('Cita', c['fecha'], hora_str,
                                                    c['nombreTratamiento'],
                                                    f"${c['precioRegistrado']:.2f}"))
                for v in datos['ventas_paquetes']:
                    tree.insert('', tk.END, values=('Paquete', v['fechaCompra'], '—',
                                                    v['nombrePaquete'],
                                                    f"${v['precioVenta']:.2f}"))

                scrollbar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=tree.yview)
                tree.configure(yscrollcommand=scrollbar.set)
                tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
                scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

                win.destroy()
            except Exception as e:
                messagebox.showerror("Error", str(e))

        ttk.Button(win, text="Generar", command=generar).pack(pady=20)

    def _abrir_empleados(self):
        win = tk.Toplevel(self)
        win.title("Empleados que Atendieron Cliente")
        centrar_ventana(win, 300, 200)

        ttk.Label(win, text="ID Cliente:").pack(pady=10)
        entry_id = ttk.Entry(win)
        entry_id.pack()

        def generar():
            try:
                idcliente = self._validar_entero(entry_id.get(), "ID Cliente")
                datos = self.reportes.empleados_que_atendieron_cliente(idcliente)
                if datos:
                    columnas = ['idEmpleado', 'nombreEmpleado', 'especialidad']
                    mostrar_resultados_tabla("Empleados", columnas, datos)
                else:
                    messagebox.showinfo("Sin resultados", "No hay empleados registrados para ese cliente.")
                win.destroy()
            except Exception as e:
                messagebox.showerror("Error", str(e))

        ttk.Button(win, text="Buscar", command=generar).pack(pady=20)


def crear_pestana_reportes(notebook, reportes):
    frame = ttk.Frame(notebook)
    notebook.add(frame, text="Reportes")
    reportes_frame = ReportesFrame(frame, reportes)
    reportes_frame.pack(fill=tk.BOTH, expand=True)
    return frame