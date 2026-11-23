import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional, Tuple
from contratos.material_dao import MaterialDAO
from interfaces.utiles_ui import configurar_ventana


class MaterialFormWindow(tk.Toplevel):
    def __init__(self, parent, dao: MaterialDAO, datos_material=None):
        super().__init__(parent)
        self.dao = dao
        self.datos_material = datos_material
        self.id_material = None

        self.title("Editar Material" if datos_material else "Nuevo Material")
        configurar_ventana(self, 450, 400)
        self._crear_widgets()
        if datos_material:
            self._cargar_datos()
        self.grab_set()

    def _crear_widgets(self):
        frame = ttk.Frame(self, padding="20 15")
        frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(frame, text="Datos del Material", font=('Segoe UI', 14, 'bold')).grid(row=0, column=0, columnspan=2, pady=(0, 15))

        campos = [
            ("Nombre:", "nombre"),
            ("Unidad:", "unidad"),
            ("Stock:", "stock"),
            ("Precio Unitario:", "precio")
        ]
        self.entries = {}
        self.combo_unidad = None

        for i, (label, key) in enumerate(campos, start=1):
            ttk.Label(frame, text=label).grid(row=i, column=0, sticky=tk.W, pady=5)
            if key == "unidad":
                unidades_liquidas = ["ml", "litro", "galón"]
                unidades_solidas = ["unidad", "gramo", "kilogramo", "pieza", "caja"]
                valores = unidades_liquidas + unidades_solidas
                self.combo_unidad = ttk.Combobox(frame, state="readonly", width=30, values=valores)
                self.combo_unidad.grid(row=i, column=1, pady=5, padx=(10,0))
                self.entries[key] = self.combo_unidad
            else:
                entry = ttk.Entry(frame, width=35)
                entry.grid(row=i, column=1, pady=5, padx=(10,0))
                self.entries[key] = entry

        boton_frame = ttk.Frame(frame)
        boton_frame.grid(row=5, column=0, columnspan=2, pady=20)
        ttk.Button(boton_frame, text="Guardar", command=self._on_guardar).pack(side=tk.LEFT, padx=5)
        ttk.Button(boton_frame, text="Cancelar", command=self.destroy).pack(side=tk.LEFT, padx=5)

        self.label_error = ttk.Label(frame, foreground="red")
        self.label_error.grid(row=6, column=0, columnspan=2, pady=5)

    def _cargar_datos(self):
        self.id_material = self.datos_material[0]
        self.entries["nombre"].insert(0, self.datos_material[1])
        self.combo_unidad.set(self.datos_material[2])
        self.entries["stock"].insert(0, str(self.datos_material[3]))
        self.entries["precio"].insert(0, str(self.datos_material[4]))

    def _validar(self):
        nombre = self.entries["nombre"].get().strip()
        unidad = self.combo_unidad.get().strip()
        stock_texto = self.entries["stock"].get().strip()
        precio_texto = self.entries["precio"].get().strip()

        if not nombre or not unidad or not stock_texto or not precio_texto:
            return "Todos los campos son obligatorios."
        try:
            stock = float(stock_texto)
            if stock < 0:
                return "Stock no puede ser negativo."
        except ValueError:
            return "Stock inválido."
        try:
            precio = float(precio_texto)
            if precio < 0:
                return "Precio unitario no puede ser negativo."
        except ValueError:
            return "Precio unitario inválido."
        return None

    def _on_guardar(self):
        error = self._validar()
        if error:
            self.label_error.config(text=error)
            return

        nombre = self.entries["nombre"].get().strip().title()
        unidad = self.combo_unidad.get().strip()
        stock = float(self.entries["stock"].get().strip())
        precio = float(self.entries["precio"].get().strip())

        try:
            if self.id_material is None:
                id_nuevo = self.dao.insertar(nombre, unidad, stock, precio)
                if id_nuevo is not None:
                    messagebox.showinfo("Éxito", f"Material insertado con ID {id_nuevo}")
                    self.destroy()
                else:
                    self.label_error.config(text="No se pudo insertar. Posible duplicado.")
            else:
                exito = self.dao.actualizar(self.id_material, nombre, unidad, stock, precio)
                if exito:
                    messagebox.showinfo("Éxito", "Material actualizado.")
                    self.destroy()
                else:
                    self.label_error.config(text="No se pudo actualizar.")
        except Exception as e:
            self.label_error.config(text=str(e))


class MaterialFrame(ttk.Frame):
    def __init__(self, parent, dao):
        super().__init__(parent)
        self.dao = dao
        self._crear_widgets()
        self.cargar_datos()

    def _crear_widgets(self):
        frame_botones = ttk.Frame(self)
        frame_botones.pack(fill=tk.X, pady=5)

        ttk.Button(frame_botones, text="Nuevo", command=self._abrir_insertar).pack(side=tk.LEFT, padx=5)
        ttk.Button(frame_botones, text="Editar", command=self._abrir_editar).pack(side=tk.LEFT, padx=5)
        ttk.Button(frame_botones, text="Eliminar", command=self._eliminar).pack(side=tk.LEFT, padx=5)
        ttk.Button(frame_botones, text="Aumentar Stock", command=self._abrir_aumentar_stock).pack(side=tk.LEFT, padx=5)
        ttk.Button(frame_botones, text="Actualizar", command=self.cargar_datos).pack(side=tk.LEFT, padx=5)

        columns = ('id', 'nombre', 'unidad', 'stock', 'precio')
        self.tree = ttk.Treeview(self, columns=columns, show='headings', selectmode='browse')
        self.tree.heading('id', text='ID')
        self.tree.heading('nombre', text='Nombre')
        self.tree.heading('unidad', text='Unidad')
        self.tree.heading('stock', text='Stock')
        self.tree.heading('precio', text='Precio Unit.')
        self.tree.column('id', width=50, anchor='center')
        self.tree.column('nombre', width=200)
        self.tree.column('unidad', width=100, anchor='center')
        self.tree.column('stock', width=100, anchor='center')
        self.tree.column('precio', width=120, anchor='center')

        scrollbar = ttk.Scrollbar(self, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    def cargar_datos(self):
        self.tree.delete(*self.tree.get_children())
        for m in self.dao.listar():
            self.tree.insert('', tk.END, values=m)

    def _abrir_insertar(self):
        MaterialFormWindow(self, self.dao)
        self.cargar_datos()

    def _abrir_editar(self):
        seleccion = self.tree.selection()
        if not seleccion:
            messagebox.showwarning("Atención", "Seleccione un material.")
            return
        id_material = self.tree.item(seleccion[0])['values'][0]
        for m in self.dao.listar():
            if m[0] == id_material:
                MaterialFormWindow(self, self.dao, datos_material=m)
                break
        self.cargar_datos()

    def _eliminar(self):
        seleccion = self.tree.selection()
        if not seleccion:
            messagebox.showwarning("Atención", "Seleccione un material.")
            return
        id_material = self.tree.item(seleccion[0])['values'][0]
        if messagebox.askyesno("Confirmar", f"¿Eliminar material {id_material} y sus usos?"):
            try:
                exito = self.dao.eliminar_con_dependencias(id_material)
                if exito:
                    messagebox.showinfo("Éxito", "Material eliminado.")
                else:
                    messagebox.showerror("Error", "No se pudo eliminar.")
            except Exception as e:
                messagebox.showerror("Error", str(e))
            self.cargar_datos()

    def _abrir_aumentar_stock(self):
        seleccion = self.tree.selection()
        if not seleccion:
            messagebox.showwarning("Atención", "Seleccione un material.")
            return
        id_material = self.tree.item(seleccion[0])['values'][0]
        from tkinter import simpledialog
        cantidad = simpledialog.askfloat("Aumentar Stock", "Cantidad a agregar:", parent=self)
        if cantidad is not None:
            try:
                exito = self.dao.aumentar_stock(id_material, cantidad)
                if exito:
                    messagebox.showinfo("Éxito", "Stock actualizado.")
                    self.cargar_datos()
                else:
                    messagebox.showerror("Error", "No se pudo actualizar el stock.")
            except Exception as e:
                messagebox.showerror("Error", str(e))


def crear_pestana_materiales(notebook, material_dao):
    frame = ttk.Frame(notebook)
    notebook.add(frame, text="Materiales")
    material_frame = MaterialFrame(frame, material_dao)
    material_frame.pack(fill=tk.BOTH, expand=True)
    return frame