import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional, Tuple
from contratos.personal_dao import PersonalDAO
from contratos.area_dao import AreaDAO
from contratos.distrito_dao import DistritoDAO
from interfaces.utiles_ui import configurar_ventana


class PersonalFormWindow(tk.Toplevel):
    def __init__(self, parent, personal_dao, area_dao, distrito_dao, datos_personal=None):
        super().__init__(parent)
        self.personal_dao = personal_dao
        self.area_dao = area_dao
        self.distrito_dao = distrito_dao
        self.datos_personal = datos_personal
        self.id_personal = None

        self.title("Editar Personal" if datos_personal else "Nuevo Personal")
        configurar_ventana(self, 500, 580)
        self._areas = area_dao.listar()
        self._distritos = distrito_dao.listar()
        self._crear_widgets()
        if datos_personal:
            self._cargar_datos()
        self.grab_set()

    def _crear_widgets(self):
        frame = ttk.Frame(self, padding="20 15")
        frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(frame, text="Datos del Empleado", font=('Segoe UI', 14, 'bold')).grid(row=0, column=0, columnspan=2, pady=(0, 15))

        campos = [
            ("Nombre:", "nombre"),
            ("Especialidad:", "especialidad"),
            ("Horas Semanales:", "horas"),
            ("DNI (11):", "dni"),
            ("Teléfono:", "telefono"),
            ("Dirección:", "direccion"),
            ("Área:", "area"),
            ("Distrito:", "distrito")
        ]
        self.entries = {}
        for i, (label, key) in enumerate(campos, start=1):
            ttk.Label(frame, text=label).grid(row=i, column=0, sticky=tk.W, pady=5)
            if key == "area":
                self.combo_area = ttk.Combobox(frame, state="readonly", width=33,
                                               values=[a[1] for a in self._areas])
                if self._areas:
                    self.combo_area.current(0)
                self.combo_area.grid(row=i, column=1, pady=5, padx=(10, 0))
                self.entries[key] = self.combo_area
            elif key == "distrito":
                self.combo_distrito = ttk.Combobox(frame, state="readonly", width=33,
                                                   values=[d[1] for d in self._distritos])
                if self._distritos:
                    self.combo_distrito.current(0)
                self.combo_distrito.grid(row=i, column=1, pady=5, padx=(10, 0))
                self.entries[key] = self.combo_distrito
            else:
                entry = ttk.Entry(frame, width=35)
                entry.grid(row=i, column=1, pady=5, padx=(10, 0))
                self.entries[key] = entry

        # Tipo de empleado
        ttk.Label(frame, text="Tipo de Empleado:").grid(row=9, column=0, sticky=tk.W, pady=5)
        self.tipo_var = tk.StringVar(value="fijo")
        frame_tipo = ttk.Frame(frame)
        ttk.Radiobutton(frame_tipo, text="Fijo", variable=self.tipo_var, value="fijo").pack(side=tk.LEFT, padx=5)
        ttk.Radiobutton(frame_tipo, text="Suplente", variable=self.tipo_var, value="suplente").pack(side=tk.LEFT, padx=5)
        frame_tipo.grid(row=9, column=1, pady=5, padx=(10, 0), sticky=tk.W)

        boton_frame = ttk.Frame(frame)
        boton_frame.grid(row=10, column=0, columnspan=2, pady=20)
        ttk.Button(boton_frame, text="Guardar", command=self._on_guardar).pack(side=tk.LEFT, padx=5)
        ttk.Button(boton_frame, text="Cancelar", command=self.destroy).pack(side=tk.LEFT, padx=5)

        self.label_error = ttk.Label(frame, foreground="red")
        self.label_error.grid(row=11, column=0, columnspan=2, pady=5)

    def _cargar_datos(self):
        self.id_personal = self.datos_personal[0]
        self.entries["nombre"].insert(0, self.datos_personal[1])
        self.entries["especialidad"].insert(0, self.datos_personal[2])
        self.entries["horas"].insert(0, str(self.datos_personal[3]))
        self.entries["dni"].insert(0, self.datos_personal[4])
        self.entries["telefono"].insert(0, self.datos_personal[5] or "")
        self.entries["direccion"].insert(0, self.datos_personal[6] or "")
        # Área
        for idx, a in enumerate(self._areas):
            if a[0] == self.datos_personal[7]:
                self.combo_area.current(idx)
                break
        # Distrito
        for idx, d in enumerate(self._distritos):
            if d[0] == self.datos_personal[9]:
                self.combo_distrito.current(idx)
                break
        # Tipo
        self.tipo_var.set(self.datos_personal[11])

    def _validar(self):
        nombre = self.entries["nombre"].get().strip()
        especialidad = self.entries["especialidad"].get().strip()
        horas = self.entries["horas"].get().strip()
        dni = self.entries["dni"].get().strip()
        telefono = self.entries["telefono"].get().strip()

        if not nombre or not especialidad or not horas or not dni:
            return "Nombre, especialidad, horas y DNI son obligatorios."
        if not dni.isdigit() or len(dni) != 11:
            return "DNI debe tener 11 dígitos numéricos."
        if telefono and (not telefono.isdigit() or len(telefono) < 7 or telefono[0] == '0'):
            return "Teléfono inválido: solo números, mínimo 7 dígitos, no empezar por 0."
        try:
            horas_int = int(horas)
            if horas_int < 1:
                return "Horas semanales inválidas."
        except:
            return "Horas inválidas."
        if self.combo_area.current() == -1:
            return "Seleccione área."
        if self.combo_distrito.current() == -1:
            return "Seleccione distrito."
        return None

    def _on_guardar(self):
        error = self._validar()
        if error:
            self.label_error.config(text=error)
            return

        nombre = self.entries["nombre"].get().strip().title()
        especialidad = self.entries["especialidad"].get().strip().title()
        horas = int(self.entries["horas"].get().strip())
        dni = self.entries["dni"].get().strip()
        telefono = self.entries["telefono"].get().strip() or None
        direccion = self.entries["direccion"].get().strip() or None
        area_idx = self.combo_area.current()
        area_id = self._areas[area_idx][0]
        distrito_idx = self.combo_distrito.current()
        distrito_cod = self._distritos[distrito_idx][0]
        tipo_empleado = self.tipo_var.get()

        try:
            if self.id_personal is None:
                id_nuevo = self.personal_dao.insertar(nombre, especialidad, horas, dni,
                                                      telefono, direccion, area_id, distrito_cod, tipo_empleado)
                if id_nuevo is not None:
                    messagebox.showinfo("Éxito", f"Empleado insertado con ID {id_nuevo}")
                    self.destroy()
                else:
                    self.label_error.config(text="No se pudo insertar. Posible duplicado.")
            else:
                exito = self.personal_dao.actualizar(self.id_personal, nombre, especialidad,
                                                     horas, dni, telefono, direccion,
                                                     area_id, distrito_cod, tipo_empleado)
                if exito:
                    messagebox.showinfo("Éxito", "Empleado actualizado.")
                    self.destroy()
                else:
                    self.label_error.config(text="No se pudo actualizar.")
        except Exception as e:
            self.label_error.config(text=str(e))


class PersonalFrame(ttk.Frame):
    def __init__(self, parent, personal_dao, area_dao, distrito_dao):
        super().__init__(parent)
        self.personal_dao = personal_dao
        self.area_dao = area_dao
        self.distrito_dao = distrito_dao

        self._crear_widgets()
        self.cargar_datos()

    def _crear_widgets(self):
        frame_botones = ttk.Frame(self)
        frame_botones.pack(fill=tk.X, pady=5)

        ttk.Button(frame_botones, text="Nuevo", command=self._abrir_insertar).pack(side=tk.LEFT, padx=5)
        ttk.Button(frame_botones, text="Editar", command=self._abrir_editar).pack(side=tk.LEFT, padx=5)
        ttk.Button(frame_botones, text="Eliminar", command=self._eliminar).pack(side=tk.LEFT, padx=5)
        ttk.Button(frame_botones, text="Actualizar", command=self.cargar_datos).pack(side=tk.LEFT, padx=5)

        columns = ('id', 'nombre', 'especialidad', 'horas', 'dni', 'telefono', 'direccion', 'area', 'distrito', 'tipo')
        self.tree = ttk.Treeview(self, columns=columns, show='headings', selectmode='browse')
        self.tree.heading('id', text='ID')
        self.tree.heading('nombre', text='Nombre')
        self.tree.heading('especialidad', text='Especialidad')
        self.tree.heading('horas', text='Horas Sem.')
        self.tree.heading('dni', text='DNI')
        self.tree.heading('telefono', text='Teléfono')
        self.tree.heading('direccion', text='Dirección')
        self.tree.heading('area', text='Área')
        self.tree.heading('distrito', text='Distrito')
        self.tree.heading('tipo', text='Tipo')
        self.tree.column('id', width=50, anchor='center')
        self.tree.column('nombre', width=150)
        self.tree.column('especialidad', width=120)
        self.tree.column('horas', width=80, anchor='center')
        self.tree.column('dni', width=100)
        self.tree.column('telefono', width=100)
        self.tree.column('direccion', width=120)
        self.tree.column('area', width=100)
        self.tree.column('distrito', width=100)
        self.tree.column('tipo', width=80, anchor='center')

        # Scrollbars vertical y horizontal
        scrollbar_v = ttk.Scrollbar(self, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar_v.set)
        scrollbar_h = ttk.Scrollbar(self, orient=tk.HORIZONTAL, command=self.tree.xview)
        self.tree.configure(xscrollcommand=scrollbar_h.set)

        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_v.pack(side=tk.RIGHT, fill=tk.Y)
        scrollbar_h.pack(side=tk.BOTTOM, fill=tk.X)

    def cargar_datos(self):
        self.tree.delete(*self.tree.get_children())
        for p in self.personal_dao.listar():
            self.tree.insert('', tk.END, values=(p[0], p[1], p[2], p[3], p[4],
                                                 p[5] or '', p[6] or 'No especificada',
                                                 p[8], p[10], p[11]))

    def _abrir_insertar(self):
        PersonalFormWindow(self, self.personal_dao, self.area_dao, self.distrito_dao)
        self.cargar_datos()

    def _abrir_editar(self):
        seleccion = self.tree.selection()
        if not seleccion:
            messagebox.showwarning("Atención", "Seleccione un empleado.")
            return
        id_personal = self.tree.item(seleccion[0])['values'][0]
        for p in self.personal_dao.listar():
            if p[0] == id_personal:
                PersonalFormWindow(self, self.personal_dao, self.area_dao, self.distrito_dao,
                                   datos_personal=p)
                break
        self.cargar_datos()

    def _eliminar(self):
        seleccion = self.tree.selection()
        if not seleccion:
            messagebox.showwarning("Atención", "Seleccione un empleado.")
            return
        id_personal = self.tree.item(seleccion[0])['values'][0]
        if messagebox.askyesno("Confirmar", f"¿Eliminar empleado {id_personal} y sus asignaciones?"):
            try:
                exito = self.personal_dao.eliminar_con_dependencias(id_personal)
                if exito:
                    messagebox.showinfo("Éxito", "Empleado eliminado.")
                else:
                    messagebox.showerror("Error", "No se pudo eliminar.")
            except Exception as e:
                messagebox.showerror("Error", str(e))
            self.cargar_datos()


def crear_pestana_personal(notebook, personal_dao, area_dao, distrito_dao):
    frame = ttk.Frame(notebook)
    notebook.add(frame, text="Personal")
    personal_frame = PersonalFrame(frame, personal_dao, area_dao, distrito_dao)
    personal_frame.pack(fill=tk.BOTH, expand=True)
    return frame