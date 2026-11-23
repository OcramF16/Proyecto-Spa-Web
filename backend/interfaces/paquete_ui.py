import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional, Tuple
from contratos.paquete_dao import PaqueteDAO
from contratos.tratamiento_dao import TratamientoDAO
from modelos.TablasIntermedias import DetallePaquete
from interfaces.utiles_ui import configurar_ventana


class PaqueteFormWindow(tk.Toplevel):
    def __init__(self, parent, paquete_dao, tratamiento_dao, detalle_paquete_dao,
                 datos_paquete=None):
        super().__init__(parent)
        self.paquete_dao = paquete_dao
        self.tratamiento_dao = tratamiento_dao
        self.detalle_paquete_dao = detalle_paquete_dao
        self.datos_paquete = datos_paquete
        self.id_paquete = None

        self.title("Editar Paquete" if datos_paquete else "Nuevo Paquete")
        configurar_ventana(self, 750, 600)
        self._crear_widgets()
        if datos_paquete:
            self._cargar_datos()
        self.grab_set()

    def _crear_widgets(self):
        frame = ttk.Frame(self, padding="20 15")
        frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(frame, text="Datos del Paquete", font=('Segoe UI', 14, 'bold')).grid(row=0, column=0, columnspan=2, pady=(0, 15))

        # Campos básicos
        ttk.Label(frame, text="Nombre:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.entry_nombre = ttk.Entry(frame, width=40)
        self.entry_nombre.grid(row=1, column=1, pady=5, padx=(10,0))

        # Duración la dejamos solo lectura para mostrar el cálculo automático
        ttk.Label(frame, text="Duración total (min):").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.entry_duracion = ttk.Entry(frame, width=40, state='readonly')
        self.entry_duracion.grid(row=2, column=1, pady=5, padx=(10,0))

        ttk.Label(frame, text="Descripción:").grid(row=3, column=0, sticky=tk.W, pady=5)
        self.entry_descripcion = ttk.Entry(frame, width=40)
        self.entry_descripcion.grid(row=3, column=1, pady=5, padx=(10,0))

        # Botones guardar/cancelar
        boton_frame = ttk.Frame(frame)
        boton_frame.grid(row=4, column=0, columnspan=2, pady=10)
        ttk.Button(boton_frame, text="Guardar", command=self._on_guardar).pack(side=tk.LEFT, padx=5)
        ttk.Button(boton_frame, text="Cancelar", command=self.destroy).pack(side=tk.LEFT, padx=5)

        # Panel de tratamientos
        ttk.Label(frame, text="Tratamientos incluidos", font=('Segoe UI', 10, 'bold')).grid(row=5, column=0, columnspan=2, pady=(10,0))
        frame_tratamientos = ttk.Frame(frame)
        frame_tratamientos.grid(row=6, column=0, columnspan=2, pady=5)

        # Tratamientos disponibles
        self.tree_disp = ttk.Treeview(frame_tratamientos, columns=('id', 'nombre'), show='headings', selectmode='extended')
        self.tree_disp.heading('id', text='ID')
        self.tree_disp.heading('nombre', text='Nombre')
        self.tree_disp.column('id', width=50)
        self.tree_disp.column('nombre', width=200)
        self.tree_disp.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        frame_botones = ttk.Frame(frame_tratamientos)
        frame_botones.pack(side=tk.LEFT, padx=5)
        ttk.Button(frame_botones, text=">>", command=self._mover_a_incluido).pack(pady=2)
        ttk.Button(frame_botones, text="<<", command=self._mover_a_disponible).pack(pady=2)

        # Tratamientos incluidos
        self.tree_incluidos = ttk.Treeview(frame_tratamientos, columns=('id', 'nombre', 'cantidad'), show='headings', selectmode='extended')
        self.tree_incluidos.heading('id', text='ID')
        self.tree_incluidos.heading('nombre', text='Nombre')
        self.tree_incluidos.heading('cantidad', text='Cantidad')
        self.tree_incluidos.column('id', width=50)
        self.tree_incluidos.column('nombre', width=200)
        self.tree_incluidos.column('cantidad', width=80)
        self.tree_incluidos.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self._cargar_tratamientos_disponibles()

        self.label_error = ttk.Label(frame, foreground="red")
        self.label_error.grid(row=7, column=0, columnspan=2, pady=5)

    def _cargar_tratamientos_disponibles(self):
        for t in self.tratamiento_dao.listar():
            self.tree_disp.insert('', tk.END, values=(t[0], t[1]))

    def _mover_a_incluido(self):
        seleccion = self.tree_disp.selection()
        for item in seleccion:
            valores = self.tree_disp.item(item, 'values')
            from tkinter import simpledialog
            cantidad = simpledialog.askinteger("Cantidad", f"Cantidad de {valores[1]}:", parent=self, initialvalue=1)
            if cantidad:
                self.tree_incluidos.insert('', tk.END, values=(valores[0], valores[1], cantidad))
                self.tree_disp.delete(item)

    def _mover_a_disponible(self):
        seleccion = self.tree_incluidos.selection()
        for item in seleccion:
            valores = self.tree_incluidos.item(item, 'values')
            self.tree_disp.insert('', tk.END, values=(valores[0], valores[1]))
            self.tree_incluidos.delete(item)

    def _cargar_datos(self):
        self.id_paquete = self.datos_paquete[0]
        self.entry_nombre.insert(0, self.datos_paquete[1])
        self.entry_duracion.config(state='normal')
        self.entry_duracion.insert(0, str(self.datos_paquete[3]))
        self.entry_duracion.config(state='readonly')
        self.entry_descripcion.insert(0, self.datos_paquete[4] or "")

        # Cargar tratamientos incluidos
        detalles = self.detalle_paquete_dao.listar_por_paquete(self.id_paquete)
        for d in detalles:
            self.tree_incluidos.insert('', tk.END, values=(d['idtratamiento'], d['nombreTratamiento'], d['cantidad']))
            for item in self.tree_disp.get_children():
                if self.tree_disp.item(item, 'values')[0] == d['idtratamiento']:
                    self.tree_disp.delete(item)
                    break

    def _validar(self):
        nombre = self.entry_nombre.get().strip()
        if not nombre:
            return "Nombre es obligatorio."
        return None

    def _on_guardar(self):
        error = self._validar()
        if error:
            self.label_error.config(text=error)
            return

        nombre = self.entry_nombre.get().strip().title()
        descripcion = self.entry_descripcion.get().strip() or None

        try:
            if self.id_paquete is None:
                # Insertamos con duración temporal 0, luego se actualiza
                id_paquete = self.paquete_dao.insertar(nombre, 0, descripcion)
                if id_paquete is None:
                    raise Exception("No se pudo insertar paquete. Posible nombre duplicado.")
                self.id_paquete = id_paquete
                messagebox.showinfo("Éxito", f"Paquete insertado con ID {id_paquete}")
            else:
                exito = self.paquete_dao.actualizar(self.id_paquete, nombre, 0, descripcion)
                if not exito:
                    raise Exception("No se pudo actualizar.")

            # Guardar detalles del paquete
            orden = 1
            for item in self.tree_incluidos.get_children():
                valores = self.tree_incluidos.item(item, 'values')
                cantidad = int(valores[2])
                self.detalle_paquete_dao.agregar_detalle(self.id_paquete, valores[0], orden, cantidad)
                orden += 1

            # Calcular duración automáticamente
            duracion_calculada = self.paquete_dao.calcular_duracion_total(self.id_paquete)
            self.paquete_dao.actualizar(self.id_paquete, nombre, duracion_calculada, descripcion)

            self.destroy()
        except Exception as e:
            self.label_error.config(text=str(e))


class PaqueteFrame(ttk.Frame):
    def __init__(self, parent, paquete_dao, tratamiento_dao, detalle_paquete_dao):
        super().__init__(parent)
        self.paquete_dao = paquete_dao
        self.tratamiento_dao = tratamiento_dao
        self.detalle_paquete_dao = detalle_paquete_dao

        self._crear_widgets()
        self.cargar_datos()

    def _crear_widgets(self):
        frame_botones = ttk.Frame(self)
        frame_botones.pack(fill=tk.X, pady=5)

        ttk.Button(frame_botones, text="Nuevo", command=self._abrir_insertar).pack(side=tk.LEFT, padx=5)
        ttk.Button(frame_botones, text="Editar", command=self._abrir_editar).pack(side=tk.LEFT, padx=5)
        ttk.Button(frame_botones, text="Eliminar", command=self._eliminar).pack(side=tk.LEFT, padx=5)
        ttk.Button(frame_botones, text="Actualizar", command=self.cargar_datos).pack(side=tk.LEFT, padx=5)

        columns = ('id', 'nombre', 'precio', 'duracion', 'descripcion')
        self.tree = ttk.Treeview(self, columns=columns, show='headings', selectmode='browse')
        self.tree.heading('id', text='ID')
        self.tree.heading('nombre', text='Nombre')
        self.tree.heading('precio', text='Precio')
        self.tree.heading('duracion', text='Duración')
        self.tree.heading('descripcion', text='Descripción')
        self.tree.column('id', width=50, anchor='center')
        self.tree.column('nombre', width=200)
        self.tree.column('precio', width=100, anchor='center')
        self.tree.column('duracion', width=100, anchor='center')
        self.tree.column('descripcion', width=250)

        scrollbar = ttk.Scrollbar(self, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    def cargar_datos(self):
        self.tree.delete(*self.tree.get_children())
        for p in self.paquete_dao.listar():
            self.tree.insert('', tk.END, values=(p[0], p[1], f'{p[2]:.2f}', p[3], p[4] or ''))

    def _abrir_insertar(self):
        PaqueteFormWindow(self, self.paquete_dao, self.tratamiento_dao, self.detalle_paquete_dao)
        self.cargar_datos()

    def _abrir_editar(self):
        seleccion = self.tree.selection()
        if not seleccion:
            messagebox.showwarning("Atención", "Seleccione un paquete.")
            return
        id_paquete = self.tree.item(seleccion[0])['values'][0]
        for p in self.paquete_dao.listar():
            if p[0] == id_paquete:
                PaqueteFormWindow(self, self.paquete_dao, self.tratamiento_dao,
                                  self.detalle_paquete_dao, datos_paquete=p)
                break
        self.cargar_datos()

    def _eliminar(self):
        seleccion = self.tree.selection()
        if not seleccion:
            messagebox.showwarning("Atención", "Seleccione un paquete.")
            return
        id_paquete = self.tree.item(seleccion[0])['values'][0]
        if messagebox.askyesno("Confirmar", f"¿Eliminar paquete {id_paquete} y sus ventas?"):
            try:
                exito = self.paquete_dao.eliminar_con_dependencias(id_paquete)
                if exito:
                    messagebox.showinfo("Éxito", "Paquete eliminado.")
                else:
                    messagebox.showerror("Error", "No se pudo eliminar.")
            except Exception as e:
                messagebox.showerror("Error", str(e))
            self.cargar_datos()


def crear_pestana_paquetes(notebook, paquete_dao, tratamiento_dao, detalle_paquete_dao):
    frame = ttk.Frame(notebook)
    notebook.add(frame, text="Paquetes")
    paquete_frame = PaqueteFrame(frame, paquete_dao, tratamiento_dao, detalle_paquete_dao)
    paquete_frame.pack(fill=tk.BOTH, expand=True)
    return frame