import tkinter as tk
from tkinter import ttk, messagebox
from GestionBD.Database import Database
from interfaces.login_ui import LoginWindow
from interfaces.categoria_ui import crear_pestana_categorias
from interfaces.distrito_ui import crear_pestana_distritos
from interfaces.material_ui import crear_pestana_materiales
from interfaces.tratamiento_ui import crear_pestana_tratamientos
from interfaces.paquete_ui import crear_pestana_paquetes
from interfaces.personal_ui import crear_pestana_personal
from interfaces.area_ui import crear_pestana_areas
from interfaces.venta_paquete_ui import crear_pestana_ventas
from interfaces.reportes_ui import crear_pestana_reportes
from interfaces.utiles_ui import configurar_ventana
from modelos.area import Area
from modelos.cliente import Cliente
from modelos.Categoria import Categoria
from modelos.Distrito import Distrito
from modelos.material import Material
from modelos.tratamiento import Tratamiento
from modelos.personal import Personal
from modelos.paquete import Paquete
from modelos.venta_paquete import VentaPaquete
from modelos.cita import Cita
from modelos.reportes import Reportes
from modelos.TablasIntermedias import DetallePaquete
from interfaces.cita_ui import crear_pestana_citas
from interfaces.cliente_ui import crear_pestana_clientes

class MainApp(tk.Tk):
    def __init__(self, rol: str, usuario: str) -> None:
        super().__init__()
        self.rol = rol
        self.usuario = usuario
        self.title(f"Clínica SPA - {rol.capitalize()}")
        configurar_ventana(self, 900, 700)

        self.db = Database('SPA.db')
        if not self.db.connect():
            messagebox.showerror("Error", "No se pudo conectar a la base de datos.")
            self.destroy()
            return

        self.dao_area = Area(self.db)
        self.dao_categoria = Categoria(self.db)
        self.dao_distrito = Distrito(self.db)
        self.dao_material = Material(self.db)
        self.dao_tratamiento = Tratamiento(self.db)
        self.dao_paquete = Paquete(self.db)
        self.dao_personal = Personal(self.db)
        self.dao_cliente = Cliente(self.db)
        self.dao_venta = VentaPaquete(self.db)
        self.dao_cita = Cita(self.db)
        self.dao_reportes = Reportes(self.db)
        self.detalle_paquete_dao = DetallePaquete(self.db)

        self._crear_barra_usuario()
        self._crear_widgets()
        self.protocol("WM_DELETE_WINDOW", self._cerrar_aplicacion)

    def _crear_barra_usuario(self) -> None:
        barra = ttk.Frame(self, padding="5 5")
        barra.pack(fill=tk.X)
        ttk.Label(barra, text=f"Usuario: {self.usuario}", anchor="w").pack(side=tk.LEFT)
        ttk.Button(barra, text="Cerrar Sesión", command=self._cerrar_aplicacion).pack(side=tk.RIGHT)
        ttk.Button(barra, text="Cambiar Usuario", command=self._cambiar_usuario).pack(side=tk.RIGHT, padx=5)

    def _cambiar_usuario(self) -> None:
        self.destroy()
        login = LoginWindow()
        login.mainloop()
        if login.rol_actual:
            nuevo_usuario = login.usuario_actual
            app = MainApp(login.rol_actual, nuevo_usuario)
            app.mainloop()

    def _crear_widgets(self) -> None:
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill=tk.BOTH, expand=True)
        if self.rol == "administrador":
            self._crear_pestanas_admin()
        elif self.rol == "dependiente":
            self._crear_pestanas_dependiente()

    def _crear_pestanas_admin(self) -> None:
        self._crear_pestana_areas()
        self._crear_pestana_categorias()
        self._crear_pestana_citas()
        self._crear_pestana_clientes()
        self._crear_pestana_distritos()
        self._crear_pestana_materiales()
        self._crear_pestana_paquetes()
        self._crear_pestana_personal()
        self._crear_pestana_tratamientos()
        self._crear_pestana_reportes()

    def _crear_pestanas_dependiente(self) -> None:
        self._crear_pestana_citas()
        self._crear_pestana_clientes()
        self._crear_pestana_ventas()

    def _crear_pestana_citas(self) -> None:
        crear_pestana_citas(
            self.notebook,
            self.dao_cita,
            self.dao_tratamiento,
            self.dao_cliente,
            self.dao_venta,
            self.detalle_paquete_dao,
            self.dao_personal
        )

    def _crear_pestana_categorias(self) -> None:
        crear_pestana_categorias(self.notebook, self.dao_categoria)

    def _crear_pestana_clientes(self) -> None:
        crear_pestana_clientes(self.notebook, self.dao_cliente)

    def _crear_pestana_distritos(self) -> None:
        crear_pestana_distritos(self.notebook, self.dao_distrito)

    def _crear_pestana_tratamientos(self) -> None:
        from modelos.TablasIntermedias import MaterialTratamiento, TratamientoPersonal
        mt_dao = MaterialTratamiento(self.db)
        tp_dao = TratamientoPersonal(self.db)
        crear_pestana_tratamientos(self.notebook, self.dao_tratamiento, self.dao_categoria,
                                   self.dao_material, self.dao_personal, mt_dao, tp_dao)

    def _crear_pestana_paquetes(self) -> None:
        crear_pestana_paquetes(self.notebook, self.dao_paquete, self.dao_tratamiento,
                               self.detalle_paquete_dao)

    def _crear_pestana_materiales(self) -> None:
        crear_pestana_materiales(self.notebook, self.dao_material)

    def _crear_pestana_personal(self) -> None:
        crear_pestana_personal(self.notebook, self.dao_personal, self.dao_area, self.dao_distrito)

    def _crear_pestana_areas(self) -> None:
        crear_pestana_areas(self.notebook, self.dao_area)

    def _crear_pestana_reportes(self) -> None:
        crear_pestana_reportes(self.notebook, self.dao_reportes)

    def _crear_pestana_ventas(self) -> None:
        crear_pestana_ventas(self.notebook, self.dao_venta, self.dao_cliente, self.dao_paquete)

    def _cerrar_aplicacion(self) -> None:
        self.db.close()
        self.destroy()


def main():
    login = LoginWindow()
    login.mainloop()
    if login.rol_actual:
        usuario = login.usuario_actual
        app = MainApp(login.rol_actual, usuario)
        app.mainloop()
    else:
        print("Login cancelado")


if __name__ == "__main__":
    main()