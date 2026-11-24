import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional, Tuple
from contratos.cliente_dao import ClienteDAO
from interfaces.utiles_ui import configurar_ventana


class ClienteFormWindow(tk.Toplevel):
    def __init__(self, parent, dao: ClienteDAO, datos_cliente=None):
        super().__init__(parent)
        self.dao = dao
        self.datos_cliente = datos_cliente
        self.id_cliente = None

        self.title("Editar Cliente" if datos_cliente else "Nuevo Cliente")
        configurar_ventana(self, 450, 350)
        self._crear_widgets()
        if datos_cliente:
            self._cargar_datos()
        self.grab_set()

    def _crear_widgets(self):
        frame = ttk.Frame(self, padding="20 15")
        frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(frame, text="Datos del Cliente", font=('Segoe UI', 14, 'bold')).grid(row=0, column=0, columnspan=2, pady=(0, 15))

        campos = [
            ("Nombre:", "nombre"),
            ("DNI (11):", "dni"),
            ("Teléfono:", "telefono"),
            ("Email:", "email")
        ]
        self.entries = {}
        for i, (label, key) in enumerate(campos, start=1):
            ttk.Label(frame, text=label).grid(row=i, column=0, sticky=tk.W, pady=5)
            entry = ttk.Entry(frame, width=35)
            entry.grid(row=i, column=1, pady=5, padx=(10, 0))
            self.entries[key] = entry

        boton_frame = ttk.Frame(frame)
        boton_frame.grid(row=5, column=0, columnspan=2, pady=20)
        ttk.Button(boton_frame, text="Guardar", command=self._on_guardar).pack(side=tk.LEFT, padx=5)
        ttk.Button(boton_frame, text="Cancelar", command=self.destroy).pack(side=tk.LEFT, padx=5)

        self.label_error = ttk.Label(frame, foreground="red")
        self.label_error.grid(row=6, column=0, columnspan=2, pady=5)
        self.label_error.grid_remove()

    def _cargar_datos(self):
        self.id_cliente = self.datos_cliente[0]
        self.entries["nombre"].insert(0, self.datos_cliente[1])
        self.entries["dni"].insert(0, self.datos_cliente[2])
        self.entries["telefono"].insert(0, self.datos_cliente[3] or "")
        self.entries["email"].insert(0, self.datos_cliente[4])

    def _validar(self):
        nombre = self.entries["nombre"].get().strip()
        dni = self.entries["dni"].get().strip()
        telefono = self.entries["telefono"].get().strip()
        email = self.entries["email"].get().strip()

        if not nombre or not dni or not email:
            return "Nombre, DNI y Email son obligatorios."
        if not nombre.replace(' ', '').isalpha():
            return "El nombre solo debe contener letras y espacios."
        if len(dni) != 11 or not dni.isdigit():
            return "DNI debe tener 11 dígitos numéricos."
        if telefono and (not telefono.isdigit() or len(telefono) < 7 or telefono[0] == '0'):
            return "Teléfono inválido: solo números, mínimo 7 dígitos, no empezar por 0."
        if not email.count("@") == 1 or email.startswith("@") or email.endswith("@"):
            return "Email inválido."
        return None

    def _on_guardar(self):
        self.label_error.grid_remove()
        self.label_error.config(text="")

        error = self._validar()
        if error:
            self.label_error.config(text=error)
            self.label_error.grid()
            return

        nombre = self.entries["nombre"].get().strip().title()
        dni = self.entries["dni"].get().strip()
        telefono = self.entries["telefono"].get().strip() or None
        email = self.entries["email"].get().strip()

        try:
            if self.id_cliente is None:
                id_nuevo = self.dao.insertar(nombre, dni, telefono, email)
                if id_nuevo is None:
                    self.label_error.config(text="No se pudo insertar. Es posible que el DNI ya exista.")
                    self.label_error.grid()
                else:
                    messagebox.showinfo("Éxito", f"Cliente insertado con ID {id_nuevo}")
                    self.destroy()
            else:
                exito = self.dao.actualizar(self.id_cliente, nombre, dni, telefono, email)
                if exito:
                    messagebox.showinfo("Éxito", "Cliente actualizado.")
                    self.destroy()
                else:
                    self.label_error.config(text="No se pudo actualizar. Verifique los datos.")
                    self.label_error.grid()
        except Exception as e:
            self.label_error.config(text=str(e))
            self.label_error.grid()


class ClienteFrame(ttk.Frame):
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
        ttk.Button(frame_botones, text="Actualizar", command=self.cargar_datos).pack(side=tk.LEFT, padx=5)

        columns = ('id', 'nombre', 'dni', 'telefono', 'email')
        self.tree = ttk.Treeview(self, columns=columns, show='headings', selectmode='browse')
        self.tree.heading('id', text='ID')
        self.tree.heading('nombre', text='Nombre')
        self.tree.heading('dni', text='DNI')
        self.tree.heading('telefono', text='Teléfono')
        self.tree.heading('email', text='Email')
        self.tree.column('id', width=50, anchor='center')
        self.tree.column('nombre', width=200)
        self.tree.column('dni', width=120)
        self.tree.column('telefono', width=120)
        self.tree.column('email', width=200)

        scrollbar = ttk.Scrollbar(self, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    def cargar_datos(self):
        self.tree.delete(*self.tree.get_children())
        for c in self.dao.listar():
            self.tree.insert('', tk.END, values=c)

    def _abrir_insertar(self):
        ClienteFormWindow(self, self.dao)
        self.cargar_datos()

    def _abrir_editar(self):
        seleccion = self.tree.selection()
        if not seleccion:
            messagebox.showwarning("Atención", "Seleccione un cliente.")
            return
        id_cliente = self.tree.item(seleccion[0])['values'][0]
        for c in self.dao.listar():
            if c[0] == id_cliente:
                ClienteFormWindow(self, self.dao, datos_cliente=c)
                break
        self.cargar_datos()

    def _eliminar(self):
        seleccion = self.tree.selection()
        if not seleccion:
            messagebox.showwarning("Atención", "Seleccione un cliente.")
            return
        id_cliente = self.tree.item(seleccion[0])['values'][0]
        if messagebox.askyesno("Confirmar", f"¿Eliminar cliente {id_cliente} y sus citas/ventas?"):
            try:
                exito = self.dao.eliminar_con_dependencias(id_cliente)
                if exito:
                    messagebox.showinfo("Éxito", "Cliente eliminado.")
                else:
                    messagebox.showerror("Error", "No se pudo eliminar.")
            except Exception as e:
                messagebox.showerror("Error", str(e))
            self.cargar_datos()


def crear_pestana_clientes(notebook, cliente_dao):
    frame = ttk.Frame(notebook)
    notebook.add(frame, text="Clientes")
    cliente_frame = ClienteFrame(frame, cliente_dao)
    cliente_frame.pack(fill=tk.BOTH, expand=True)
    return frame