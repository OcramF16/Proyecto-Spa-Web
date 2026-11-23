import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional


class ToolTip:
    def __init__(self, widget, text):
        self.widget = widget
        self.text = text
        self.tip_window = None
        widget.bind('<Enter>', self.show)
        widget.bind('<Leave>', self.hide)

    def show(self, event=None):
        if self.tip_window or not self.text:
            return
        x, y, _, _ = self.widget.bbox("insert")
        x += self.widget.winfo_rootx() + 25
        y += self.widget.winfo_rooty() + 25
        self.tip_window = tw = tk.Toplevel(self.widget)
        tw.wm_overrideredirect(True)
        tw.wm_geometry(f"+{x}+{y}")
        label = tk.Label(tw, text=self.text, justify=tk.LEFT,
                         background="#ffffe0", relief=tk.SOLID, borderwidth=1)
        label.pack()

    def hide(self, event=None):
        if self.tip_window:
            self.tip_window.destroy()
            self.tip_window = None


class LoginWindow(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Inicio de Sesión - Clínica SPA")
        self.geometry("400x350")
        self.resizable(False, False)
        self.eval('tk::PlaceWindow . center')

        self.rol_actual: Optional[str] = None
        self.usuario_actual: Optional[str] = None

        self._crear_widgets()
        self._aplicar_estilos()

    def _aplicar_estilos(self) -> None:
        estilo = ttk.Style()
        estilo.theme_use('clam')

        estilo.configure('TLabel', font=('Segoe UI', 10), background='#f0f0f0')
        estilo.configure('TEntry', font=('Segoe UI', 11), padding=6)

        estilo.configure('Accent.TButton',
                         font=('Segoe UI', 11, 'bold'),
                         padding=(20, 10),
                         background='#4CAF50',
                         foreground='white',
                         borderwidth=0,
                         focusthickness=0)
        estilo.map('Accent.TButton',
                   background=[('active', '#45a049'), ('pressed', '#3e8e41')])

        estilo.configure('Secondary.TButton',
                         font=('Segoe UI', 11),
                         padding=(20, 10),
                         background='#f44336',
                         foreground='white',
                         borderwidth=0,
                         focusthickness=0)
        estilo.map('Secondary.TButton',
                   background=[('active', '#d32f2f'), ('pressed', '#b71c1c')])

    def _crear_widgets(self) -> None:
        frame = ttk.Frame(self, padding="30 25")
        frame.pack(fill=tk.BOTH, expand=True)

        titulo = tk.Label(
            frame,
            text="Inicio de Sesión",
            font=('Segoe UI', 18, 'bold'),
            bg='#f0f0f0',
            fg='#333333'
        )
        titulo.pack(anchor='center', pady=(0, 25))

        ttk.Label(frame, text="Usuario:").pack(anchor='w', pady=(0, 5))
        self.entry_usuario = ttk.Entry(frame, width=30)
        self.entry_usuario.pack(fill=tk.X, pady=(0, 15))

        ttk.Label(frame, text="Contraseña:").pack(anchor='w', pady=(0, 5))
        self.entry_password = ttk.Entry(frame, width=30, show="*")
        self.entry_password.pack(fill=tk.X, pady=(0, 10))

        info_frame = ttk.Frame(frame)
        info_frame.pack(anchor='e', pady=(0, 20))
        self.info_label = ttk.Label(info_frame, text="?", font=('Segoe UI', 10, 'bold'), cursor="hand2")
        self.info_label.pack()
        ToolTip(self.info_label, "Credenciales de prueba:\n\nAdministradores:\nmarco / marco123\nkendry / kendry123\nangel / angel123\n\nDependiente:\ndependiente / dep123")

        boton_frame = ttk.Frame(frame)
        boton_frame.pack(fill=tk.X, pady=10)

        self.btn_ingresar = ttk.Button(boton_frame, text="Ingresar",
                                       style='Accent.TButton',
                                       command=self._validar_login)
        self.btn_ingresar.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(0, 10))

        self.btn_salir = ttk.Button(boton_frame, text="Salir",
                                    style='Secondary.TButton',
                                    command=self.destroy)
        self.btn_salir.pack(side=tk.LEFT, expand=True, fill=tk.X)

        self.usuarios = {
            "marco": {"password": "marco123", "rol": "administrador"},
            "kendry": {"password": "kendry123", "rol": "administrador"},
            "angel": {"password": "angel123", "rol": "administrador"},
            "dependiente": {"password": "dep123", "rol": "dependiente"}
        }

    def _validar_login(self) -> None:
        usuario = self.entry_usuario.get().strip()
        password = self.entry_password.get().strip()

        if not usuario or not password:
            messagebox.showerror("Error", "Ingrese usuario y contraseña.")
            return

        datos = self.usuarios.get(usuario)
        if datos and datos["password"] == password:
            self.rol_actual = datos["rol"]
            self.usuario_actual = usuario
            self.destroy()
        else:
            messagebox.showerror("Error", "Usuario o contraseña incorrectos.")