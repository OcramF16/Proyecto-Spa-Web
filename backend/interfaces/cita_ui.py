import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional, Tuple, List
from datetime import date, datetime
from contratos.cita_dao import CitaDAO
from contratos.tratamiento_dao import TratamientoDAO
from contratos.cliente_dao import ClienteDAO
from contratos.venta_paquete_dao import VentaPaqueteDAO
from modelos.TablasIntermedias import DetallePaquete, AsignacionCitaPersonal, TratamientoPersonal
from interfaces.utiles_ui import configurar_ventana


def validar_fecha(texto):
    try:
        partes = texto.split('-')
        if len(partes) != 3:
            return None
        return date(int(partes[0]), int(partes[1]), int(partes[2]))
    except:
        return None


def validar_hora(texto):
    try:
        h, m = map(int, texto.split(':'))
        if 0 <= h <= 23 and 0 <= m <= 59:
            return (h, m)
        return None
    except:
        return None


class CitaFormWindow(tk.Toplevel):
    def __init__(self, parent, cita_dao, tratamiento_dao, cliente_dao,
                 venta_dao, detalle_paquete_dao, personal_dao, datos_cita=None):
        super().__init__(parent)
        self.cita_dao = cita_dao
        self._tratamientos = tratamiento_dao.listar()
        self._clientes = cliente_dao.listar()
        self._ventas = venta_dao.listar()
        self.detalle_paquete_dao = detalle_paquete_dao
        self.personal_dao = personal_dao
        self.datos_cita = datos_cita
        self.id_cita = None

        self.title("Editar Cita" if datos_cita else "Nueva Cita")
        configurar_ventana(self, 600, 700)
        self._crear_widgets()
        if datos_cita:
            self._cargar_datos()
        self.grab_set()

    def _crear_widgets(self):
        frame = ttk.Frame(self, padding="20 15")
        frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(frame, text="Datos de la Cita", font=('Segoe UI', 14, 'bold')).grid(row=0, column=0, columnspan=2, pady=(0, 15))

        # Cliente
        ttk.Label(frame, text="Cliente:").grid(row=1, column=0, sticky=tk.W, pady=5)
        nombres_cli = [f"{c[0]} - {c[1]}" for c in self._clientes]
        self.combo_cliente = ttk.Combobox(frame, state="readonly", width=40, values=nombres_cli)
        if nombres_cli:
            self.combo_cliente.current(0)
        self.combo_cliente.grid(row=1, column=1, pady=5, padx=(10,0))
        self.combo_cliente.bind('<<ComboboxSelected>>', self._actualizar_ventas_cliente)

        # Tipo de servicio
        ttk.Label(frame, text="Tipo de servicio:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.tipo_servicio = tk.StringVar(value="individual")
        frame_tipo = ttk.Frame(frame)
        ttk.Radiobutton(frame_tipo, text="Tratamiento individual", variable=self.tipo_servicio,
                        value="individual", command=self._actualizar_campos_servicio).pack(side=tk.LEFT, padx=5)
        ttk.Radiobutton(frame_tipo, text="Paquete", variable=self.tipo_servicio,
                        value="paquete", command=self._actualizar_campos_servicio).pack(side=tk.LEFT, padx=5)
        frame_tipo.grid(row=2, column=1, pady=5, padx=(10,0), sticky=tk.W)

        # Fecha y hora
        ttk.Label(frame, text="Fecha (YYYY-MM-DD):").grid(row=3, column=0, sticky=tk.W, pady=5)
        self.entry_fecha = ttk.Entry(frame, width=42)
        self.entry_fecha.insert(0, str(date.today()))
        self.entry_fecha.grid(row=3, column=1, pady=5, padx=(10,0))

        ttk.Label(frame, text="Hora (HH:MM):").grid(row=4, column=0, sticky=tk.W, pady=5)
        self.entry_hora = ttk.Entry(frame, width=42)
        self.entry_hora.insert(0, datetime.now().strftime("%H:%M"))
        self.entry_hora.grid(row=4, column=1, pady=5, padx=(10,0))

        # Precio
        ttk.Label(frame, text="Precio (0 = calcular):").grid(row=5, column=0, sticky=tk.W, pady=5)
        self.entry_precio = ttk.Entry(frame, width=42)
        self.entry_precio.insert(0, "0")
        self.entry_precio.grid(row=5, column=1, pady=5, padx=(10,0))

        # Estado
        ttk.Label(frame, text="Estado:").grid(row=6, column=0, sticky=tk.W, pady=5)
        self.combo_estado = ttk.Combobox(frame, state="readonly", width=33, values=["planificada", "realizada", "cancelada", "no_asistio"])
        self.combo_estado.current(0)
        self.combo_estado.grid(row=6, column=1, pady=5, padx=(10,0))

        # Observaciones
        ttk.Label(frame, text="Observaciones:").grid(row=7, column=0, sticky=tk.W, pady=5)
        self.entry_obs = ttk.Entry(frame, width=42)
        self.entry_obs.grid(row=7, column=1, pady=5, padx=(10,0))

        # Frame dinámico para servicio
        self.frame_servicio = ttk.Frame(frame)
        self.frame_servicio.grid(row=8, column=0, columnspan=2, pady=10)

        # Selector de personal (opcional, se autocompletará si no se elige)
        ttk.Label(frame, text="Personal asignado:").grid(row=9, column=0, sticky=tk.W, pady=5)
        self.frame_personal = ttk.Frame(frame)
        self.frame_personal.grid(row=9, column=1, pady=5, padx=(10,0), sticky=tk.W)

        self.var_empleado = tk.StringVar(value="")
        self.combo_empleado = ttk.Combobox(self.frame_personal, state="readonly", width=38, textvariable=self.var_empleado)
        self.combo_empleado['values'] = [f"{p[0]} - {p[1]}" for p in self.personal_dao.listar() if p[11] == 'fijo']
        self.combo_empleado.pack()

        self._actualizar_campos_servicio()

        # Botones
        boton_frame = ttk.Frame(frame)
        boton_frame.grid(row=10, column=0, columnspan=2, pady=20)
        ttk.Button(boton_frame, text="Guardar", command=self._on_guardar).pack(side=tk.LEFT, padx=5)
        ttk.Button(boton_frame, text="Cancelar", command=self.destroy).pack(side=tk.LEFT, padx=5)

        self.label_error = ttk.Label(frame, foreground="red")
        self.label_error.grid(row=11, column=0, columnspan=2, pady=5)

    def _actualizar_ventas_cliente(self, event=None):
        if self.tipo_servicio.get() == "paquete":
            self._actualizar_campos_servicio()

    def _actualizar_campos_servicio(self):
        for widget in self.frame_servicio.winfo_children():
            widget.destroy()

        cliente_idx = self.combo_cliente.current()
        cliente_id = self._clientes[cliente_idx][0] if cliente_idx >= 0 else -1

        if self.tipo_servicio.get() == "individual":
            ttk.Label(self.frame_servicio, text="Tratamiento:").grid(row=0, column=0, sticky=tk.W, pady=5)
            nombres_trat = [f"{t[0]} - {t[1]}" for t in self._tratamientos]
            self.combo_tratamiento = ttk.Combobox(self.frame_servicio, state="readonly", width=40, values=nombres_trat)
            if nombres_trat:
                self.combo_tratamiento.current(0)
            self.combo_tratamiento.grid(row=0, column=1, pady=5, padx=(10,0))
            # Autoseleccionar personal fijo del tratamiento si existe
            self._autoseleccionar_personal_del_tratamiento()
        else:
            ttk.Label(self.frame_servicio, text="Venta de paquete:").grid(row=0, column=0, sticky=tk.W, pady=5)
            ventas_cliente = [v for v in self._ventas if v[5] == cliente_id]
            nombres_venta = [f"Venta {v[0]} - {v[8]}" for v in ventas_cliente]
            self.combo_venta = ttk.Combobox(self.frame_servicio, state="readonly", width=40, values=nombres_venta)
            if nombres_venta:
                self.combo_venta.current(0)
            self.combo_venta.grid(row=0, column=1, pady=5, padx=(10,0))

    def _autoseleccionar_personal_del_tratamiento(self):
        """Establece el empleado fijo asignado al tratamiento como valor por defecto en el combo."""
        if not hasattr(self, 'combo_tratamiento') or self.combo_tratamiento.current() == -1:
            return
        tratamiento_id = self._tratamientos[self.combo_tratamiento.current()][0]
        # Obtener personal fijo asignado al tratamiento
        tp_dao = TratamientoPersonal(self.personal_dao.db)
        empleados = tp_dao.listar_por_tratamiento(tratamiento_id)
        if empleados:
            # Tomar el primer empleado (o podrías dejarlo en blanco para que el usuario elija)
            primer_empleado = empleados[0]
            self.var_empleado.set(f"{primer_empleado['idEmpleado']} - {primer_empleado['nombreEmpleado']}")
        else:
            self.var_empleado.set("")  # Si no hay, se deja vacío (opcional)

    def _cargar_datos(self):
        cita = self.datos_cita
        self.id_cita = cita[0]
        self.entry_fecha.delete(0, tk.END)
        self.entry_fecha.insert(0, cita[1].strftime("%Y-%m-%d") if hasattr(cita[1], 'strftime') else cita[1])
        self.entry_hora.delete(0, tk.END)
        self.entry_hora.insert(0, cita[2].strftime("%H:%M") if hasattr(cita[2], 'strftime') else cita[2])
        self.entry_precio.delete(0, tk.END)
        self.entry_precio.insert(0, str(cita[3]))
        self.entry_obs.delete(0, tk.END)
        self.entry_obs.insert(0, cita[5] if cita[5] else "")
        estado_idx = ["planificada", "realizada", "cancelada", "no_asistio"].index(cita[4])
        self.combo_estado.current(estado_idx)

        # Cliente
        for idx, cli in enumerate(self._clientes):
            if cli[0] == cita[7]:
                self.combo_cliente.current(idx)
                break

        # Tipo servicio
        if cita[10] is not None:
            self.tipo_servicio.set("paquete")
            self._actualizar_campos_servicio()
            ventas_cliente = [v for v in self._ventas if v[5] == cita[7]]
            for idx, v in enumerate(ventas_cliente):
                if v[0] == cita[10]:
                    self.combo_venta.current(idx)
                    break
        else:
            self.tipo_servicio.set("individual")
            self._actualizar_campos_servicio()
            for idx, t in enumerate(self._tratamientos):
                if t[0] == cita[6]:
                    self.combo_tratamiento.current(idx)
                    break

        # Personal asignado existente
        asignacion_dao = AsignacionCitaPersonal(self.cita_dao.db)
        asignaciones = asignacion_dao.listar_por_cita(self.id_cita)
        if asignaciones:
            emp = asignaciones[0]
            self.var_empleado.set(f"{emp['idEmpleado']} - {emp['nombreEmpleado']}")

    def _validar(self):
        fecha = validar_fecha(self.entry_fecha.get().strip())
        hora = validar_hora(self.entry_hora.get().strip())
        if fecha is None or hora is None:
            return "Fecha u hora inválida."
        try:
            precio = float(self.entry_precio.get().strip())
            if precio < 0:
                return "Precio no puede ser negativo."
        except:
            return "Precio inválido."
        if self.combo_cliente.current() == -1:
            return "Seleccione cliente."
        if self.tipo_servicio.get() == "individual":
            if self.combo_tratamiento.current() == -1:
                return "Seleccione tratamiento."
        else:
            if self.combo_venta.current() == -1:
                return "Seleccione venta de paquete."
        return None

    def _obtener_id_empleado_seleccionado(self):
        """Devuelve el ID del empleado elegido en el combo, o None si no hay selección."""
        texto = self.var_empleado.get()
        if texto:
            try:
                return int(texto.split(' - ')[0])
            except:
                return None
        return None

    def _on_guardar(self):
        error = self._validar()
        if error:
            self.label_error.config(text=error)
            return

        fecha = validar_fecha(self.entry_fecha.get().strip())
        h, m = validar_hora(self.entry_hora.get().strip())
        hora_cita = datetime(fecha.year, fecha.month, fecha.day, h, m)
        precio = float(self.entry_precio.get().strip())
        estado = self.combo_estado.get()
        obs = self.entry_obs.get().strip() or None
        cliente_idx = self.combo_cliente.current()
        cliente_id = self._clientes[cliente_idx][0]

        if self.tipo_servicio.get() == "individual":
            tratamiento_idx = self.combo_tratamiento.current()
            tratamiento_id = self._tratamientos[tratamiento_idx][0]
            venta_paquete_id = None
        else:
            venta_idx = self.combo_venta.current()
            ventas_cliente = [v for v in self._ventas if v[5] == cliente_id]
            venta = ventas_cliente[venta_idx]
            venta_paquete_id = venta[0]
            id_paquete = venta[7]
            detalles = self.detalle_paquete_dao.listar_por_paquete(id_paquete)
            if detalles:
                tratamiento_id = detalles[0]['idtratamiento']
            else:
                self.label_error.config(text="El paquete no tiene tratamientos configurados.")
                return

        try:
            if self.id_cita is None:
                id_nuevo = self.cita_dao.insertar(fecha, hora_cita, precio, estado, obs,
                                                  tratamiento_id, cliente_id, venta_paquete_id)
                # Asignar personal automáticamente si no se eligió manualmente
                empleado_id = self._obtener_id_empleado_seleccionado()
                if empleado_id is None:
                    # Obtener primer empleado fijo del tratamiento
                    tp_dao = TratamientoPersonal(self.personal_dao.db)
                    empleados = tp_dao.listar_por_tratamiento(tratamiento_id)
                    if empleados:
                        empleado_id = empleados[0]['idEmpleado']
                if empleado_id is not None:
                    asignacion_dao = AsignacionCitaPersonal(self.cita_dao.db)
                    asignacion_dao.asignar(id_nuevo, empleado_id, "Encargado")
                messagebox.showinfo("Éxito", f"Cita insertada con ID {id_nuevo}")
            else:
                exito = self.cita_dao.actualizar(self.id_cita, fecha, hora_cita, precio, estado,
                                                 obs, tratamiento_id, cliente_id, venta_paquete_id)
                # Actualizar personal
                asignacion_dao = AsignacionCitaPersonal(self.cita_dao.db)
                for a in asignacion_dao.listar_por_cita(self.id_cita):
                    asignacion_dao.eliminar_asignacion(self.id_cita, a['idEmpleado'])
                empleado_id = self._obtener_id_empleado_seleccionado()
                if empleado_id is None:
                    tp_dao = TratamientoPersonal(self.personal_dao.db)
                    empleados = tp_dao.listar_por_tratamiento(tratamiento_id)
                    if empleados:
                        empleado_id = empleados[0]['idEmpleado']
                if empleado_id is not None:
                    asignacion_dao.asignar(self.id_cita, empleado_id, "Encargado")
                if exito:
                    messagebox.showinfo("Éxito", "Cita actualizada.")
                else:
                    messagebox.showerror("Error", "No se pudo actualizar.")
            self.destroy()
        except Exception as e:
            self.label_error.config(text=str(e))


class CitaFrame(ttk.Frame):
    def __init__(self, parent, cita_dao, tratamiento_dao, cliente_dao,
                 venta_dao, detalle_paquete_dao, personal_dao):
        super().__init__(parent)
        self.cita_dao = cita_dao
        self.tratamiento_dao = tratamiento_dao
        self.cliente_dao = cliente_dao
        self.venta_dao = venta_dao
        self.detalle_paquete_dao = detalle_paquete_dao
        self.personal_dao = personal_dao

        self._crear_widgets()
        self.cargar_datos()

    def _crear_widgets(self):
        frame_botones = ttk.Frame(self)
        frame_botones.pack(fill=tk.X, pady=5)

        ttk.Button(frame_botones, text="Nueva Cita", command=self._abrir_insertar).pack(side=tk.LEFT, padx=5)
        ttk.Button(frame_botones, text="Editar", command=self._abrir_editar).pack(side=tk.LEFT, padx=5)
        ttk.Button(frame_botones, text="Eliminar", command=self._eliminar).pack(side=tk.LEFT, padx=5)
        ttk.Button(frame_botones, text="Actualizar", command=self.cargar_datos).pack(side=tk.LEFT, padx=5)

        columns = ('id', 'fecha', 'hora', 'cliente', 'servicio', 'precio', 'estado')
        self.tree = ttk.Treeview(self, columns=columns, show='headings', selectmode='browse')
        self.tree.heading('id', text='ID')
        self.tree.heading('fecha', text='Fecha')
        self.tree.heading('hora', text='Hora')
        self.tree.heading('cliente', text='Cliente')
        self.tree.heading('servicio', text='Servicio')
        self.tree.heading('precio', text='Precio')
        self.tree.heading('estado', text='Estado')
        self.tree.column('id', width=50, anchor='center')
        self.tree.column('fecha', width=100, anchor='center')
        self.tree.column('hora', width=80, anchor='center')
        self.tree.column('cliente', width=200)
        self.tree.column('servicio', width=200)
        self.tree.column('precio', width=100, anchor='center')
        self.tree.column('estado', width=100, anchor='center')

        scrollbar = ttk.Scrollbar(self, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    def cargar_datos(self):
        self.tree.delete(*self.tree.get_children())
        for c in self.cita_dao.listar():
            idsol, fecha, horac, precio, estado, obs, tid, nomt, cid, nomc, vid, nomp = c
            hora_str = horac.strftime("%H:%M") if isinstance(horac, datetime) else str(horac)
            if vid is None:
                servicio = f"Tratamiento: {nomt}"
            else:
                servicio = f"Paquete: {nomp}"
            self.tree.insert('', tk.END, values=(idsol, str(fecha), hora_str,
                                                 nomc, servicio,
                                                 f'{precio:.2f}', estado))

    def _abrir_insertar(self):
        CitaFormWindow(self, self.cita_dao, self.tratamiento_dao, self.cliente_dao,
                       self.venta_dao, self.detalle_paquete_dao, self.personal_dao)
        self.cargar_datos()

    def _abrir_editar(self):
        seleccion = self.tree.selection()
        if not seleccion:
            messagebox.showwarning("Atención", "Seleccione una cita.")
            return
        id_cita = self.tree.item(seleccion[0])['values'][0]
        for c in self.cita_dao.listar():
            if c[0] == id_cita:
                CitaFormWindow(self, self.cita_dao, self.tratamiento_dao, self.cliente_dao,
                               self.venta_dao, self.detalle_paquete_dao, self.personal_dao, datos_cita=c)
                break
        self.cargar_datos()

    def _eliminar(self):
        seleccion = self.tree.selection()
        if not seleccion:
            messagebox.showwarning("Atención", "Seleccione una cita.")
            return
        id_cita = self.tree.item(seleccion[0])['values'][0]
        if messagebox.askyesno("Confirmar", f"¿Eliminar cita {id_cita}?"):
            exito = self.cita_dao.eliminar(id_cita)
            if exito:
                messagebox.showinfo("Éxito", "Cita eliminada.")
            else:
                messagebox.showerror("Error", "No se pudo eliminar.")
            self.cargar_datos()


def crear_pestana_citas(notebook, cita_dao, tratamiento_dao, cliente_dao,
                        venta_dao, detalle_paquete_dao, personal_dao):
    frame = ttk.Frame(notebook)
    notebook.add(frame, text="Citas")
    cita_frame = CitaFrame(frame, cita_dao, tratamiento_dao, cliente_dao,
                           venta_dao, detalle_paquete_dao, personal_dao)
    cita_frame.pack(fill=tk.BOTH, expand=True)
    return frame