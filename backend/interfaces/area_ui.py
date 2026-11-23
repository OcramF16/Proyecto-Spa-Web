import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional, Tuple
from contratos.area_dao import AreaDAO
from interfaces.utiles_ui import configurar_ventana


class AreaFormWindow(tk.Toplevel):
    def __init__(self, parent, dao: AreaDAO, datos_area=None):
        super().__init__(parent)
        self.dao = dao
        self.datos_area = datos_area
        self.id_area = None

        self.title("Editar Área" if datos_area else "Nueva Área")
        configurar_ventana(self, 450, 350)
        self._crear_widgets()
        if datos_area:
            self._cargar_datos()
        self.grab_set()

    def _crear_widgets(self):
        frame = ttk.Frame(self, padding="20 15")
        frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(frame, text="Datos del Área", font=('Segoe UI', 14, 'bold')).grid(row=0, column=0, columnspan=2, pady=(0, 15))

        ttk.Label(frame, text="Nombre del Área:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.entry_nombre = ttk.Entry(frame, width=30)
        self.entry_nombre.grid(row=1, column=1, pady=5, padx=(10,0))

        ttk.Label(frame, text="Cant. Personal Fijo:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.entry_cantidad = ttk.Entry(frame, width=30)
        self.entry_cantidad.grid(row=2, column=1, pady=5, padx=(10,0))

        # Label informativa de personal actual
        self.label_info = ttk.Label(frame, text="", foreground="blue")
        self.label_info.grid(row=3, column=0, columnspan=2, pady=5)

        boton_frame = ttk.Frame(frame)
        boton_frame.grid(row=4, column=0, columnspan=2, pady=20)
        ttk.Button(boton_frame, text="Guardar", command=self._on_guardar).pack(side=tk.LEFT, padx=5)
        ttk.Button(boton_frame, text="Cancelar", command=self.destroy).pack(side=tk.LEFT, padx=5)

        self.label_error = ttk.Label(frame, foreground="red")
        self.label_error.grid(row=5, column=0, columnspan=2, pady=5)

    def _cargar_datos(self):
        self.id_area = self.datos_area[0]
        self.entry_nombre.insert(0, self.datos_area[1])
        self.entry_cantidad.insert(0, str(self.datos_area[2]))
        self._actualizar_info()

    def _actualizar_info(self):
        if self.id_area is not None:
            fijos = self.dao.contar_personal_fijo(self.id_area)
            suplentes = len(self.dao.obtener_suplentes(self.id_area))
            self.label_info.config(text=f"Personal fijo actual: {fijos} | Suplentes: {suplentes}")

    def _validar(self):
        nombre = self.entry_nombre.get().strip()
        cantidad = self.entry_cantidad.get().strip()
        if not nombre or not cantidad:
            return "Nombre y cantidad son obligatorios."
        try:
            cant = int(cantidad)
            if cant < 1:
                return "Cantidad debe ser al menos 1."
        except:
            return "Cantidad inválida."
        return None

    def _on_guardar(self):
        error = self._validar()
        if error:
            messagebox.showerror("Error de validación", error)
            return

        nombre = self.entry_nombre.get().strip()
        cantidad = int(self.entry_cantidad.get().strip())

        if self.id_area is not None:
            fijos_actuales = self.dao.contar_personal_fijo(self.id_area)
            suplentes_actuales = len(self.dao.obtener_suplentes(self.id_area))
            if fijos_actuales > cantidad:
                messagebox.showerror(
                    "Error",
                    f"No se puede reducir el límite a {cantidad} porque hay {fijos_actuales} empleados fijos.\n"
                    f"Suplentes actuales: {suplentes_actuales} (no cuentan para el límite)."
                )
                return

        try:
            if self.id_area is None:
                id_nuevo = self.dao.insertar(nombre, cantidad)
                messagebox.showinfo("Éxito", f"Área insertada con ID {id_nuevo}")
            else:
                exito = self.dao.actualizar(self.id_area, nombre, cantidad)
                if exito:
                    messagebox.showinfo("Éxito", "Área actualizada.")
                else:
                    messagebox.showerror("Error", "No se pudo actualizar.")
            self.destroy()
        except Exception as e:
            messagebox.showerror("Error", str(e))


class AreaFrame(ttk.Frame):
    def __init__(self, parent, area_dao):
        super().__init__(parent)
        self.area_dao = area_dao
        self._crear_widgets()
        self.cargar_datos()

    def _crear_widgets(self):
        frame_botones = ttk.Frame(self)
        frame_botones.pack(fill=tk.X, pady=5)

        ttk.Button(frame_botones, text="Nuevo", command=self._abrir_insertar).pack(side=tk.LEFT, padx=5)
        ttk.Button(frame_botones, text="Editar", command=self._abrir_editar).pack(side=tk.LEFT, padx=5)
        ttk.Button(frame_botones, text="Eliminar", command=self._eliminar).pack(side=tk.LEFT, padx=5)
        ttk.Button(frame_botones, text="Actualizar", command=self.cargar_datos).pack(side=tk.LEFT, padx=5)

        columns = ('id', 'nombre', 'cantidad')
        self.tree = ttk.Treeview(self, columns=columns, show='headings', selectmode='browse')
        self.tree.heading('id', text='ID')
        self.tree.heading('nombre', text='Nombre')
        self.tree.heading('cantidad', text='Personal Fijo')
        self.tree.column('id', width=50, anchor='center')
        self.tree.column('nombre', width=200)
        self.tree.column('cantidad', width=120, anchor='center')

        scrollbar = ttk.Scrollbar(self, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    def cargar_datos(self):
        self.tree.delete(*self.tree.get_children())
        for a in self.area_dao.listar():
            self.tree.insert('', tk.END, values=a)

    def _abrir_insertar(self):
        AreaFormWindow(self, self.area_dao)
        self.cargar_datos()

    def _abrir_editar(self):
        seleccion = self.tree.selection()
        if not seleccion:
            messagebox.showwarning("Atención", "Seleccione un área.")
            return
        id_area = self.tree.item(seleccion[0])['values'][0]
        for a in self.area_dao.listar():
            if a[0] == id_area:
                AreaFormWindow(self, self.area_dao, datos_area=a)
                break
        self.cargar_datos()

    def _eliminar(self):
        seleccion = self.tree.selection()
        if not seleccion:
            messagebox.showwarning("Atención", "Seleccione un área.")
            return
        id_area = self.tree.item(seleccion[0])['values'][0]
        if messagebox.askyesno("Confirmar", f"¿Eliminar área {id_area} y todo su personal?"):
            try:
                exito = self.area_dao.eliminar_con_dependencias(id_area)
                if exito:
                    messagebox.showinfo("Éxito", "Área y personal eliminados.")
                else:
                    messagebox.showerror("Error", "No se pudo eliminar.")
            except Exception as e:
                messagebox.showerror("Error", str(e))
            self.cargar_datos()


def crear_pestana_areas(notebook, area_dao):
    frame = ttk.Frame(notebook)
    notebook.add(frame, text="Áreas")
    area_frame = AreaFrame(frame, area_dao)
    area_frame.pack(fill=tk.BOTH, expand=True)
    return frame