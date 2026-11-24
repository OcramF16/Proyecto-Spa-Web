import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional, Tuple
from contratos.tratamiento_dao import TratamientoDAO
from contratos.categoria_dao import CategoriaDAO
from contratos.material_dao import MaterialDAO
from contratos.personal_dao import PersonalDAO
from modelos.TablasIntermedias import MaterialTratamiento, TratamientoPersonal
from interfaces.utiles_ui import configurar_ventana


class TratamientoFormWindow(tk.Toplevel):
    def __init__(self, parent, tratamiento_dao, categoria_dao, material_dao,
                 personal_dao, material_tratamiento_dao, tratamiento_personal_dao,
                 datos_tratamiento=None):
        super().__init__(parent)
        self.tratamiento_dao = tratamiento_dao
        self.categoria_dao = categoria_dao
        self.material_dao = material_dao
        self.personal_dao = personal_dao
        self.material_tratamiento_dao = material_tratamiento_dao
        self.tratamiento_personal_dao = tratamiento_personal_dao
        self.datos_tratamiento = datos_tratamiento
        self.id_tratamiento = None
        self.title("Editar Tratamiento" if datos_tratamiento else "Nuevo Tratamiento")
        configurar_ventana(self, 750, 600)
        self._categorias = categoria_dao.listar()
        self._materiales_disponibles = material_dao.listar()
        self._personal_disponible = personal_dao.listar()

        contenedor = ttk.Frame(self)
        contenedor.pack(fill=tk.BOTH, expand=True)
        canvas = tk.Canvas(contenedor)
        scrollbar = ttk.Scrollbar(contenedor, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.frame = ttk.Frame(canvas, padding="20 15")
        canvas.create_window((0, 0), window=self.frame, anchor="nw")
        self.frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))

        self._crear_widgets()
        if datos_tratamiento:
            self._cargar_datos()
        self.grab_set()

    def _crear_widgets(self):
        ttk.Label(self.frame, text="Datos del Tratamiento", font=('Segoe UI', 14, 'bold')).grid(row=0, column=0, columnspan=2, pady=(0, 15))
        campos = [("Nombre:", "nombre"), ("Descripción:", "descripcion"), ("Duración (min):", "duracion"), ("Frecuencia mensual:", "frecuencia"), ("Categoría:", "categoria")]
        self.entries = {}
        for i, (label, key) in enumerate(campos, start=1):
            ttk.Label(self.frame, text=label).grid(row=i, column=0, sticky=tk.W, pady=5)
            if key == "categoria":
                self.combo_categoria = ttk.Combobox(self.frame, state="readonly", width=35, values=[c[1] for c in self._categorias])
                if self._categorias:
                    self.combo_categoria.current(0)
                self.combo_categoria.grid(row=i, column=1, pady=5, padx=(10,0))
                self.entries[key] = self.combo_categoria
            else:
                entry = ttk.Entry(self.frame, width=37)
                entry.grid(row=i, column=1, pady=5, padx=(10,0))
                if key == "frecuencia":
                    entry.insert(0, "0")
                self.entries[key] = entry

        boton_frame = ttk.Frame(self.frame)
        boton_frame.grid(row=6, column=0, columnspan=2, pady=10)
        ttk.Button(boton_frame, text="Guardar", command=self._on_guardar).pack(side=tk.LEFT, padx=5)
        ttk.Button(boton_frame, text="Cancelar", command=self.destroy).pack(side=tk.LEFT, padx=5)

        ttk.Label(self.frame, text="Materiales necesarios", font=('Segoe UI', 10, 'bold')).grid(row=7, column=0, columnspan=2, pady=(10,0))
        frame_materiales = ttk.Frame(self.frame)
        frame_materiales.grid(row=8, column=0, columnspan=2, pady=5)
        self.tree_mat_disponibles = ttk.Treeview(frame_materiales, columns=('id', 'nombre', 'unidad'), show='headings', selectmode='extended')
        self.tree_mat_disponibles.heading('id', text='ID')
        self.tree_mat_disponibles.heading('nombre', text='Nombre')
        self.tree_mat_disponibles.heading('unidad', text='Unidad')
        self.tree_mat_disponibles.column('id', width=50)
        self.tree_mat_disponibles.column('nombre', width=150)
        self.tree_mat_disponibles.column('unidad', width=80)
        self.tree_mat_disponibles.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        frame_botones_mat = ttk.Frame(frame_materiales)
        frame_botones_mat.pack(side=tk.LEFT, padx=5)
        ttk.Button(frame_botones_mat, text=">>", command=self._mover_material_a_asignado).pack(pady=2)
        ttk.Button(frame_botones_mat, text="<<", command=self._mover_material_a_disponible).pack(pady=2)
        self.tree_mat_asignados = ttk.Treeview(frame_materiales, columns=('id', 'nombre', 'cantidad'), show='headings', selectmode='extended')
        self.tree_mat_asignados.heading('id', text='ID')
        self.tree_mat_asignados.heading('nombre', text='Nombre')
        self.tree_mat_asignados.heading('cantidad', text='Cantidad')
        self.tree_mat_asignados.column('id', width=50)
        self.tree_mat_asignados.column('nombre', width=150)
        self.tree_mat_asignados.column('cantidad', width=80)
        self.tree_mat_asignados.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        ttk.Label(self.frame, text="Personal fijo asignado", font=('Segoe UI', 10, 'bold')).grid(row=9, column=0, columnspan=2, pady=(10,0))
        frame_personal = ttk.Frame(self.frame)
        frame_personal.grid(row=10, column=0, columnspan=2, pady=5)
        self.tree_per_disponibles = ttk.Treeview(frame_personal, columns=('id', 'nombre'), show='headings', selectmode='extended')
        self.tree_per_disponibles.heading('id', text='ID')
        self.tree_per_disponibles.heading('nombre', text='Nombre')
        self.tree_per_disponibles.column('id', width=50)
        self.tree_per_disponibles.column('nombre', width=150)
        self.tree_per_disponibles.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        frame_botones_per = ttk.Frame(frame_personal)
        frame_botones_per.pack(side=tk.LEFT, padx=5)
        ttk.Button(frame_botones_per, text=">>", command=self._mover_personal_a_asignado).pack(pady=2)
        ttk.Button(frame_botones_per, text="<<", command=self._mover_personal_a_disponible).pack(pady=2)
        self.tree_per_asignados = ttk.Treeview(frame_personal, columns=('id', 'nombre'), show='headings', selectmode='extended')
        self.tree_per_asignados.heading('id', text='ID')
        self.tree_per_asignados.heading('nombre', text='Nombre')
        self.tree_per_asignados.column('id', width=50)
        self.tree_per_asignados.column('nombre', width=150)
        self.tree_per_asignados.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self._cargar_materiales_personal()
        self.label_error = ttk.Label(self.frame, foreground="red")
        self.label_error.grid(row=11, column=0, columnspan=2, pady=5)

    def _cargar_materiales_personal(self):
        # Materiales disponibles
        for m in self._materiales_disponibles:
            self.tree_mat_disponibles.insert('', tk.END, values=(m[0], m[1], m[2]))
        # Personal fijo disponible (tipoEmpleado='fijo')
        for p in self._personal_disponible:
            if p[11] == 'fijo':
                self.tree_per_disponibles.insert('', tk.END, values=(p[0], p[1]))

    def _mover_material_a_asignado(self):
        seleccion = self.tree_mat_disponibles.selection()
        for item in seleccion:
            valores = self.tree_mat_disponibles.item(item, 'values')
            # Preguntar cantidad
            from tkinter import simpledialog
            cantidad = simpledialog.askfloat("Cantidad", f"Cantidad necesaria de {valores[1]}:", parent=self)
            if cantidad is not None:
                self.tree_mat_asignados.insert('', tk.END, values=(valores[0], valores[1], cantidad))
                self.tree_mat_disponibles.delete(item)

    def _mover_material_a_disponible(self):
        seleccion = self.tree_mat_asignados.selection()
        for item in seleccion:
            valores = self.tree_mat_asignados.item(item, 'values')
            # Buscar en materiales disponibles originales para insertar
            for m in self._materiales_disponibles:
                if m[0] == valores[0]:
                    self.tree_mat_disponibles.insert('', tk.END, values=(m[0], m[1], m[2]))
                    break
            self.tree_mat_asignados.delete(item)

    def _mover_personal_a_asignado(self):
        seleccion = self.tree_per_disponibles.selection()
        for item in seleccion:
            valores = self.tree_per_disponibles.item(item, 'values')
            # Insertar en asignados solo si no está
            ya_existe = False
            for asig in self.tree_per_asignados.get_children():
                if self.tree_per_asignados.item(asig, 'values')[0] == valores[0]:
                    ya_existe = True
                    break
            if not ya_existe:
                self.tree_per_asignados.insert('', tk.END, values=(valores[0], valores[1]))
                if self.id_tratamiento is not None:
                    self.tratamiento_personal_dao.asignar(valores[0], self.id_tratamiento)
            self.tree_per_disponibles.delete(item)

    def _mover_personal_a_disponible(self):
        seleccion = self.tree_per_asignados.selection()
        for item in seleccion:
            valores = self.tree_per_asignados.item(item, 'values')
            # Eliminar de la lista de asignados en la BD (opcional, pero recomendable)
            if self.id_tratamiento is not None:
                self.tratamiento_personal_dao.eliminar_asignacion(valores[0], self.id_tratamiento)
            # Insertar en disponibles solo si no está ya
            ya_existe = False
            for disp in self.tree_per_disponibles.get_children():
                if self.tree_per_disponibles.item(disp, 'values')[0] == valores[0]:
                    ya_existe = True
                    break
            if not ya_existe:
                self.tree_per_disponibles.insert('', tk.END, values=(valores[0], valores[1]))
            self.tree_per_asignados.delete(item)

    def _cargar_datos(self):
        # Limpiar listas para evitar duplicados visuales
        self.tree_mat_disponibles.delete(*self.tree_mat_disponibles.get_children())
        self.tree_mat_asignados.delete(*self.tree_mat_asignados.get_children())
        self.tree_per_disponibles.delete(*self.tree_per_disponibles.get_children())
        self.tree_per_asignados.delete(*self.tree_per_asignados.get_children())

        # Cargar materiales y personal disponibles
        for m in self._materiales_disponibles:
            self.tree_mat_disponibles.insert('', tk.END, values=(m[0], m[1], m[2]))
        for p in self._personal_disponible:
            if p[11] == 'fijo':
                self.tree_per_disponibles.insert('', tk.END, values=(p[0], p[1]))

        # Precargar campos básicos del tratamiento
        self.id_tratamiento = self.datos_tratamiento[0]
        self.entries["nombre"].insert(0, self.datos_tratamiento[1])
        self.entries["descripcion"].insert(0, self.datos_tratamiento[2] or "")
        self.entries["duracion"].insert(0, str(self.datos_tratamiento[3]))
        self.entries["frecuencia"].insert(0, str(self.datos_tratamiento[5]))

        # Seleccionar categoría
        for idx, cat in enumerate(self._categorias):
            if cat[1] == self.datos_tratamiento[7]:
                self.combo_categoria.current(idx)
                break

        # Cargar materiales asignados
        materiales_asignados = self.material_tratamiento_dao.listar_por_tratamiento(self.id_tratamiento)
        for mat in materiales_asignados:
            self.tree_mat_asignados.insert('', tk.END, values=(mat['idmaterial'], mat['nombreMaterial'], mat['cantidadNecesaria']))
            # Quitar de disponibles
            for item in self.tree_mat_disponibles.get_children():
                if self.tree_mat_disponibles.item(item, 'values')[0] == mat['idmaterial']:
                    self.tree_mat_disponibles.delete(item)
                    break

        # Cargar personal asignado
        personal_asignado = self.tratamiento_personal_dao.listar_por_tratamiento(self.id_tratamiento)
        for per in personal_asignado:
            self.tree_per_asignados.insert('', tk.END, values=(per['idEmpleado'], per['nombreEmpleado']))
            # Quitar de disponibles
            for item in self.tree_per_disponibles.get_children():
                if self.tree_per_disponibles.item(item, 'values')[0] == per['idEmpleado']:
                    self.tree_per_disponibles.delete(item)
                    break

    def _validar(self):
        nombre = self.entries["nombre"].get().strip()
        duracion = self.entries["duracion"].get().strip()
        frecuencia = self.entries["frecuencia"].get().strip()
        if not nombre or not duracion or not frecuencia:
            return "Nombre, duración y frecuencia son obligatorios."
        try:
            dur = int(duracion)
            if dur < 1:
                return "Duración debe ser mayor a 0."
        except:
            return "Duración inválida."
        try:
            frec = int(frecuencia)
            if frec < 0:
                return "Frecuencia no puede ser negativa."
        except:
            return "Frecuencia inválida."
        if self.combo_categoria.current() == -1:
            return "Seleccione categoría."
        return None

    def _on_guardar(self):
        self.label_error.config(text="")
        self.label_error.grid_remove()

        error = self._validar()
        if error:
            self.label_error.config(text=error)
            self.label_error.grid()
            return

        nombre = self.entries["nombre"].get().strip().title()
        descripcion = self.entries["descripcion"].get().strip() or None
        duracion = int(self.entries["duracion"].get().strip())
        frecuencia = int(self.entries["frecuencia"].get().strip())
        categoria_idx = self.combo_categoria.current()
        cod_categoria = self._categorias[categoria_idx][0]

        try:
            if self.id_tratamiento is None:
                id_tratamiento = self.tratamiento_dao.insertar(nombre, descripcion, duracion,
                                                               frecuencia, cod_categoria)
                if id_tratamiento is None:
                    self.label_error.config(text="No se pudo insertar. Posible duplicado.")
                    self.label_error.grid()
                    return
                self.id_tratamiento = id_tratamiento
                messagebox.showinfo("Éxito", f"Tratamiento insertado con ID {id_tratamiento}")
            else:
                exito = self.tratamiento_dao.actualizar(self.id_tratamiento, nombre, descripcion,
                                                        duracion, frecuencia, cod_categoria)
                if not exito:
                    self.label_error.config(text="No se pudo actualizar.")
                    self.label_error.grid()
                    return

                self.material_tratamiento_dao.eliminar_todas_por_tratamiento(self.id_tratamiento)
                self.tratamiento_personal_dao.eliminar_todas_por_tratamiento(self.id_tratamiento)

            for item in self.tree_mat_asignados.get_children():
                valores = self.tree_mat_asignados.item(item, 'values')
                cantidad = float(valores[2])
                self.material_tratamiento_dao.asignar(self.id_tratamiento, valores[0], cantidad)

            for item in self.tree_per_asignados.get_children():
                valores = self.tree_per_asignados.item(item, 'values')
                self.tratamiento_personal_dao.asignar(valores[0], self.id_tratamiento)

            self.tratamiento_dao.actualizar_precio(self.id_tratamiento)
            self.destroy()
        except Exception as e:
            self.label_error.config(text=str(e))
            self.label_error.grid()
        

class TratamientoFrame(ttk.Frame):
    def __init__(self, parent, tratamiento_dao, categoria_dao, material_dao,
                 personal_dao, material_tratamiento_dao, tratamiento_personal_dao):
        super().__init__(parent)
        self.tratamiento_dao = tratamiento_dao
        self.categoria_dao = categoria_dao
        self.material_dao = material_dao
        self.personal_dao = personal_dao
        self.material_tratamiento_dao = material_tratamiento_dao
        self.tratamiento_personal_dao = tratamiento_personal_dao

        self._crear_widgets()
        self.cargar_datos()

    def _crear_widgets(self):
        frame_botones = ttk.Frame(self)
        frame_botones.pack(fill=tk.X, pady=5)

        ttk.Button(frame_botones, text="Nuevo", command=self._abrir_insertar).pack(side=tk.LEFT, padx=5)
        ttk.Button(frame_botones, text="Editar", command=self._abrir_editar).pack(side=tk.LEFT, padx=5)
        ttk.Button(frame_botones, text="Eliminar", command=self._eliminar).pack(side=tk.LEFT, padx=5)
        ttk.Button(frame_botones, text="Actualizar", command=self.cargar_datos).pack(side=tk.LEFT, padx=5)

        columns = ('id', 'nombre', 'categoria', 'duracion', 'precio', 'frecuencia')
        self.tree = ttk.Treeview(self, columns=columns, show='headings', selectmode='browse')
        self.tree.heading('id', text='ID')
        self.tree.heading('nombre', text='Nombre')
        self.tree.heading('categoria', text='Categoría')
        self.tree.heading('duracion', text='Duración (min)')
        self.tree.heading('precio', text='Precio')
        self.tree.heading('frecuencia', text='Frecuencia')
        self.tree.column('id', width=50, anchor='center')
        self.tree.column('nombre', width=200)
        self.tree.column('categoria', width=150)
        self.tree.column('duracion', width=100, anchor='center')
        self.tree.column('precio', width=100, anchor='center')
        self.tree.column('frecuencia', width=80, anchor='center')

        scrollbar = ttk.Scrollbar(self, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    def cargar_datos(self):
        self.tree.delete(*self.tree.get_children())
        for t in self.tratamiento_dao.listar():
            # t: (id, nombre, descripcion, duracion, precio, frecuencia, codcat, nombrecat)
            self.tree.insert('', tk.END, values=(t[0], t[1], t[7], t[3], f'{t[4]:.2f}', t[5]))

    def _abrir_insertar(self):
        TratamientoFormWindow(self, self.tratamiento_dao, self.categoria_dao,
                              self.material_dao, self.personal_dao,
                              self.material_tratamiento_dao, self.tratamiento_personal_dao)
        self.cargar_datos()

    def _abrir_editar(self):
        seleccion = self.tree.selection()
        if not seleccion:
            messagebox.showwarning("Atención", "Seleccione un tratamiento.")
            return
        id_tratamiento = self.tree.item(seleccion[0])['values'][0]
        # Obtener datos completos del tratamiento
        for t in self.tratamiento_dao.listar():
            if t[0] == id_tratamiento:
                TratamientoFormWindow(self, self.tratamiento_dao, self.categoria_dao,
                                      self.material_dao, self.personal_dao,
                                      self.material_tratamiento_dao, self.tratamiento_personal_dao,
                                      datos_tratamiento=t)
                break
        self.cargar_datos()

    def _eliminar(self):
        seleccion = self.tree.selection()
        if not seleccion:
            messagebox.showwarning("Atención", "Seleccione un tratamiento.")
            return
        id_tratamiento = self.tree.item(seleccion[0])['values'][0]
        if messagebox.askyesno("Confirmar", f"¿Eliminar tratamiento {id_tratamiento} y todos sus registros?"):
            try:
                exito = self.tratamiento_dao.eliminar_con_dependencias(id_tratamiento)
                if exito:
                    messagebox.showinfo("Éxito", "Tratamiento eliminado.")
                else:
                    messagebox.showerror("Error", "No se pudo eliminar.")
            except Exception as e:
                messagebox.showerror("Error", str(e))
            self.cargar_datos()


def crear_pestana_tratamientos(notebook, tratamiento_dao, categoria_dao, material_dao,
                               personal_dao, material_tratamiento_dao, tratamiento_personal_dao):
    frame = ttk.Frame(notebook)
    notebook.add(frame, text="Tratamientos")
    trat_frame = TratamientoFrame(frame, tratamiento_dao, categoria_dao, material_dao,
                                  personal_dao, material_tratamiento_dao, tratamiento_personal_dao)
    trat_frame.pack(fill=tk.BOTH, expand=True)
    return frame