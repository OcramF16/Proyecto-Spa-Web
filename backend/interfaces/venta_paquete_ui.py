import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional, Tuple
from datetime import date, timedelta
from contratos.venta_paquete_dao import VentaPaqueteDAO
from contratos.cliente_dao import ClienteDAO
from contratos.paquete_dao import PaqueteDAO
from interfaces.utiles_ui import configurar_ventana


def validar_fecha(texto):
    try:
        partes = texto.split('-')
        if len(partes) != 3:
            return None
        return date(int(partes[0]), int(partes[1]), int(partes[2]))
    except:
        return None


class VentaPaqueteFormWindow(tk.Toplevel):
    def __init__(self, parent, venta_dao, cliente_dao, paquete_dao, datos_venta=None):
        super().__init__(parent)
        self.venta_dao = venta_dao
        self.cliente_dao = cliente_dao
        self.paquete_dao = paquete_dao
        self.datos_venta = datos_venta
        self.id_venta = None

        self.title("Editar Venta" if datos_venta else "Nueva Venta")
        configurar_ventana(self, 500, 500)
        self._clientes = cliente_dao.listar()
        self._paquetes = paquete_dao.listar()
        self._crear_widgets()
        if datos_venta:
            self._cargar_datos()
        self.grab_set()

    def _crear_widgets(self):
        frame = ttk.Frame(self, padding="20 15")
        frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(frame, text="Datos de la Venta", font=('Segoe UI', 14, 'bold')).grid(row=0, column=0, columnspan=2, pady=(0, 15))

        campos = [
            ("Fecha Compra (YYYY-MM-DD):", "compra"),
            ("Fecha Inicio (YYYY-MM-DD):", "inicio"),
            ("Fecha Fin (YYYY-MM-DD):", "fin"),
            ("Precio Venta (0 = automático):", "precio")
        ]
        self.entries = {}
        for i, (label, key) in enumerate(campos, start=1):
            ttk.Label(frame, text=label).grid(row=i, column=0, sticky=tk.W, pady=5)
            entry = ttk.Entry(frame, width=35)
            entry.grid(row=i, column=1, pady=5, padx=(10,0))
            if key in ("compra", "inicio"):
                entry.insert(0, str(date.today()))
            elif key == "fin":
                entry.insert(0, str(date.today() + timedelta(days=30)))
            elif key == "precio":
                entry.insert(0, "0")
            self.entries[key] = entry

        # Cliente
        ttk.Label(frame, text="Cliente:").grid(row=5, column=0, sticky=tk.W, pady=5)
        self.combo_cliente = ttk.Combobox(frame, state="readonly", width=33,
                                          values=[c[1] for c in self._clientes])
        if self._clientes:
            self.combo_cliente.current(0)
        self.combo_cliente.grid(row=5, column=1, pady=5, padx=(10,0))

        # Paquete
        ttk.Label(frame, text="Paquete:").grid(row=6, column=0, sticky=tk.W, pady=5)
        self.combo_paquete = ttk.Combobox(frame, state="readonly", width=33,
                                          values=[p[1] for p in self._paquetes])
        if self._paquetes:
            self.combo_paquete.current(0)
        self.combo_paquete.grid(row=6, column=1, pady=5, padx=(10,0))
        self.combo_paquete.bind('<<ComboboxSelected>>', self._actualizar_precio)

        boton_frame = ttk.Frame(frame)
        boton_frame.grid(row=7, column=0, columnspan=2, pady=20)
        ttk.Button(boton_frame, text="Guardar", command=self._on_guardar).pack(side=tk.LEFT, padx=5)
        ttk.Button(boton_frame, text="Cancelar", command=self.destroy).pack(side=tk.LEFT, padx=5)

        self.label_error = ttk.Label(frame, foreground="red")
        self.label_error.grid(row=8, column=0, columnspan=2, pady=5)

    def _actualizar_precio(self, event=None):
        idx = self.combo_paquete.current()
        if idx >= 0:
            precio = self._paquetes[idx][2] if len(self._paquetes[idx]) > 2 else 0
            self.entries["precio"].delete(0, tk.END)
            self.entries["precio"].insert(0, str(precio))

    def _cargar_datos(self):
        self.id_venta = self.datos_venta[0]
        self.entries["compra"].insert(0, str(self.datos_venta[1]))
        self.entries["inicio"].insert(0, str(self.datos_venta[2]))
        self.entries["fin"].insert(0, str(self.datos_venta[3]))
        self.entries["precio"].insert(0, str(self.datos_venta[4]))
        # Cliente
        for idx, c in enumerate(self._clientes):
            if c[0] == self.datos_venta[5]:
                self.combo_cliente.current(idx)
                break
        # Paquete
        for idx, p in enumerate(self._paquetes):
            if p[0] == self.datos_venta[7]:
                self.combo_paquete.current(idx)
                break

    def _validar(self):
        compra = self.entries["compra"].get().strip()
        inicio = self.entries["inicio"].get().strip()
        fin = self.entries["fin"].get().strip()
        precio = self.entries["precio"].get().strip()

        if not compra or not inicio or not fin or not precio:
            return "Todos los campos son obligatorios."
        fecha_compra = validar_fecha(compra)
        fecha_inicio = validar_fecha(inicio)
        fecha_fin = validar_fecha(fin)
        if not fecha_compra or not fecha_inicio or not fecha_fin:
            return "Fechas inválidas."
        if fecha_inicio > fecha_fin:
            return "Fecha de inicio posterior a fin."
        try:
            precio_val = float(precio)
            if precio_val < 0:
                return "Precio inválido."
        except:
            return "Precio inválido."
        if self.combo_cliente.current() == -1:
            return "Seleccione cliente."
        if self.combo_paquete.current() == -1:
            return "Seleccione paquete."
        return None

    def _on_guardar(self):
        error = self._validar()
        if error:
            self.label_error.config(text=error)
            return

        fecha_compra = validar_fecha(self.entries["compra"].get().strip())
        fecha_inicio = validar_fecha(self.entries["inicio"].get().strip())
        fecha_fin = validar_fecha(self.entries["fin"].get().strip())
        precio = float(self.entries["precio"].get().strip())
        cliente_id = self._clientes[self.combo_cliente.current()][0]
        paquete_id = self._paquetes[self.combo_paquete.current()][0]

        try:
            if self.id_venta is None:
                id_nuevo = self.venta_dao.insertar(fecha_compra, fecha_inicio, fecha_fin,
                                                   precio, cliente_id, paquete_id)
                messagebox.showinfo("Éxito", f"Venta registrada con ID {id_nuevo}")
            else:
                exito = self.venta_dao.actualizar(self.id_venta, fecha_compra, fecha_inicio,
                                                  fecha_fin, precio, cliente_id, paquete_id)
                if exito:
                    messagebox.showinfo("Éxito", "Venta actualizada.")
                else:
                    messagebox.showerror("Error", "No se pudo actualizar.")
            self.destroy()
        except Exception as e:
            self.label_error.config(text=str(e))


class VentaPaqueteFrame(ttk.Frame):
    def __init__(self, parent, venta_dao, cliente_dao, paquete_dao):
        super().__init__(parent)
        self.venta_dao = venta_dao
        self.cliente_dao = cliente_dao
        self.paquete_dao = paquete_dao

        self._crear_widgets()
        self.cargar_datos()

    def _crear_widgets(self):
        frame_botones = ttk.Frame(self)
        frame_botones.pack(fill=tk.X, pady=5)

        ttk.Button(frame_botones, text="Nueva Venta", command=self._abrir_insertar).pack(side=tk.LEFT, padx=5)
        ttk.Button(frame_botones, text="Editar", command=self._abrir_editar).pack(side=tk.LEFT, padx=5)
        ttk.Button(frame_botones, text="Eliminar", command=self._eliminar).pack(side=tk.LEFT, padx=5)
        ttk.Button(frame_botones, text="Actualizar", command=self.cargar_datos).pack(side=tk.LEFT, padx=5)

        columns = ('id', 'compra', 'inicio', 'fin', 'precio', 'cliente', 'paquete')
        self.tree = ttk.Treeview(self, columns=columns, show='headings', selectmode='browse')
        self.tree.heading('id', text='ID')
        self.tree.heading('compra', text='Fecha Compra')
        self.tree.heading('inicio', text='Inicio')
        self.tree.heading('fin', text='Fin')
        self.tree.heading('precio', text='Precio')
        self.tree.heading('cliente', text='Cliente')
        self.tree.heading('paquete', text='Paquete')
        self.tree.column('id', width=50, anchor='center')
        self.tree.column('compra', width=100, anchor='center')
        self.tree.column('inicio', width=100, anchor='center')
        self.tree.column('fin', width=100, anchor='center')
        self.tree.column('precio', width=100, anchor='center')
        self.tree.column('cliente', width=200)
        self.tree.column('paquete', width=200)

        scrollbar = ttk.Scrollbar(self, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    def cargar_datos(self):
        self.tree.delete(*self.tree.get_children())
        for v in self.venta_dao.listar():
            self.tree.insert('', tk.END, values=(v[0], str(v[1]), str(v[2]), str(v[3]),
                                                 f'{v[4]:.2f}', v[6], v[8]))

    def _abrir_insertar(self):
        VentaPaqueteFormWindow(self, self.venta_dao, self.cliente_dao, self.paquete_dao)
        self.cargar_datos()

    def _abrir_editar(self):
        seleccion = self.tree.selection()
        if not seleccion:
            messagebox.showwarning("Atención", "Seleccione una venta.")
            return
        id_venta = self.tree.item(seleccion[0])['values'][0]
        for v in self.venta_dao.listar():
            if v[0] == id_venta:
                VentaPaqueteFormWindow(self, self.venta_dao, self.cliente_dao,
                                       self.paquete_dao, datos_venta=v)
                break
        self.cargar_datos()

    def _eliminar(self):
        seleccion = self.tree.selection()
        if not seleccion:
            messagebox.showwarning("Atención", "Seleccione una venta.")
            return
        id_venta = self.tree.item(seleccion[0])['values'][0]
        if messagebox.askyesno("Confirmar", f"¿Eliminar venta {id_venta}?"):
            exito = self.venta_dao.eliminar(id_venta)
            if exito:
                messagebox.showinfo("Éxito", "Venta eliminada.")
            else:
                messagebox.showerror("Error", "No se pudo eliminar.")
            self.cargar_datos()


def crear_pestana_ventas(notebook, venta_dao, cliente_dao, paquete_dao):
    frame = ttk.Frame(notebook)
    notebook.add(frame, text="Ventas de Paquetes")
    venta_frame = VentaPaqueteFrame(frame, venta_dao, cliente_dao, paquete_dao)
    venta_frame.pack(fill=tk.BOTH, expand=True)
    return frame