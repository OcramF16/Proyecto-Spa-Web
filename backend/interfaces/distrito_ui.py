import tkinter as tk
from tkinter import ttk, messagebox
from contratos.distrito_dao import DistritoDAO
from interfaces.utiles_ui import configurar_ventana


class DistritoFormWindow(tk.Toplevel):
    def __init__(self, parent, dao: DistritoDAO, datos_distrito=None):
        super().__init__(parent)
        self.dao = dao
        self.datos_distrito = datos_distrito
        self.cod_distrito = None

        self.title("Editar Distrito" if datos_distrito else "Nuevo Distrito")
        configurar_ventana(self,400,200)
        self._crear_widgets()
        if datos_distrito:
            self._cargar_datos()
        self.grab_set()

    def _crear_widgets(self):
        frame = ttk.Frame(self, padding="20 15")
        frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(frame, text="Datos del Distrito", font=('Segoe UI', 14, 'bold')).grid(
            row=0, column=0, columnspan=2, pady=(0, 15))

        ttk.Label(frame, text="Nombre:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.entry_nombre = ttk.Entry(frame, width=35)
        self.entry_nombre.grid(row=1, column=1, pady=5, padx=(10, 0))

        boton_frame = ttk.Frame(frame)
        boton_frame.grid(row=2, column=0, columnspan=2, pady=20)
        ttk.Button(boton_frame, text="Guardar", command=self._on_guardar).pack(side=tk.LEFT, padx=5)
        ttk.Button(boton_frame, text="Cancelar", command=self.destroy).pack(side=tk.LEFT, padx=5)

        self.label_error = ttk.Label(frame, foreground="red")
        self.label_error.grid(row=3, column=0, columnspan=2, pady=5)
        self.label_error.grid_remove()

    def _cargar_datos(self):
        self.cod_distrito = self.datos_distrito[0]
        self.entry_nombre.insert(0, self.datos_distrito[1])

    def _validar(self):
        nombre = self.entry_nombre.get().strip()
        if not nombre:
            return "El nombre es obligatorio."
        return None

    def _on_guardar(self):
        self.label_error.config(text="")
        self.label_error.grid_remove()

        error = self._validar()
        if error:
            self.label_error.config(text=error)
            self.label_error.grid()
            return

        nombre = self.entry_nombre.get().strip().title()
        try:
            id_nuevo = self.dao.insertar(nombre)
            if id_nuevo is not None:
                messagebox.showinfo("Éxito", f"Distrito insertado con código {id_nuevo}")
                self.destroy()
            else:
                self.label_error.config(text="No se pudo insertar. Posible duplicado.")
                self.label_error.grid()
        except Exception as e:
            self.label_error.config(text=str(e))
            self.label_error.grid()


class DistritoFrame(ttk.Frame):
    def __init__(self, parent, dao: DistritoDAO):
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
        ttk.Button(frame_botones, text="Actualizar", command=self.cargar_datos).pack(side=tk.LEFT, padx=5)

        columns = ('codDistrito', 'nombreDistrito')
        self.tree = ttk.Treeview(self, columns=columns, show='headings', selectmode='browse')
        self.tree.heading('codDistrito', text='Código')
        self.tree.heading('nombreDistrito', text='Nombre')
        self.tree.column('codDistrito', width=80, anchor='center')
        self.tree.column('nombreDistrito', width=300)

        scrollbar = ttk.Scrollbar(self, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    def cargar_datos(self):
        self.tree.delete(*self.tree.get_children())
        for d in self.dao.listar():
            self.tree.insert('', tk.END, values=d)

    def _abrir_insertar(self):
        DistritoFormWindow(self, self.dao)
        self.cargar_datos()

    def _abrir_editar(self):
        seleccion = self.tree.selection()
        if not seleccion:
            messagebox.showwarning("Atención", "Seleccione un distrito.")
            return
        datos = self.tree.item(seleccion[0])['values']
        DistritoFormWindow(self, self.dao, datos_distrito=datos)
        self.cargar_datos()

    def _eliminar(self):
        seleccion = self.tree.selection()
        if not seleccion:
            messagebox.showwarning("Atención", "Seleccione un distrito.")
            return
        cod_distrito = self.tree.item(seleccion[0])['values'][0]
        if messagebox.askyesno("Confirmar", f"¿Eliminar distrito {cod_distrito} y su personal?"):
            try:
                exito = self.dao.eliminar_con_dependencias(cod_distrito)
                if exito:
                    messagebox.showinfo("Éxito", "Distrito eliminado.")
                else:
                    messagebox.showerror("Error", "No se pudo eliminar.")
            except Exception as e:
                messagebox.showerror("Error", str(e))
            self.cargar_datos()


def crear_pestana_distritos(notebook, distrito_dao):
    frame = ttk.Frame(notebook)
    notebook.add(frame, text="Distritos")
    distrito_frame = DistritoFrame(frame, distrito_dao)
    distrito_frame.pack(fill=tk.BOTH, expand=True)
    return frame