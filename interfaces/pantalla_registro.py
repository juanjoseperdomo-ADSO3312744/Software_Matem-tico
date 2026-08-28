"""
pantalla_registro.py
Pantalla de registro de nuevos usuarios con diseño consistente, tarjeta compacta,
conmutador de visibilidad de contraseña (ojito) y mensajes de estado integrados.
"""

import customtkinter as ctk
from controllers.auth_controller import AuthController


class PantallaRegistro(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self._mostrar_contrasena = False

        # Tarjeta central compacta
        tarjeta = ctk.CTkFrame(self, corner_radius=16, width=380)
        tarjeta.place(relx=0.5, rely=0.5, anchor="center")

        # Barra superior de acento azul (estilo pantalla_menu.py)
        ctk.CTkFrame(
            tarjeta, height=4, corner_radius=2, fg_color="#1f6aa5"
        ).pack(fill="x", padx=16, pady=(16, 12))

        # Encabezado
        ctk.CTkLabel(
            tarjeta, text="📝  Crear Cuenta",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color=("#1f6aa5", "#4da3e0")
        ).pack(pady=(0, 2), padx=20)

        ctk.CTkLabel(
            tarjeta, text="Regístrate para guardar tu historial y análisis",
            font=ctk.CTkFont(size=12), text_color="gray"
        ).pack(pady=(0, 16), padx=20)

        # Campo Nombre Completo
        ctk.CTkLabel(
            tarjeta, text="👤  Nombre completo",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=("#1f6aa5", "#4da3e0"), anchor="w"
        ).pack(anchor="w", padx=24, pady=(0, 3))

        self.entry_nombre = ctk.CTkEntry(
            tarjeta, placeholder_text="Ingresa tu nombre y apellido", width=310, height=42,
            corner_radius=10, font=ctk.CTkFont(size=13)
        )
        self.entry_nombre.pack(pady=(0, 10), padx=24)
        self.entry_nombre.bind("<Return>", lambda _e: self._registrar())

        # Campo Usuario
        ctk.CTkLabel(
            tarjeta, text="👤  Nombre de usuario",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=("#1f6aa5", "#4da3e0"), anchor="w"
        ).pack(anchor="w", padx=24, pady=(0, 3))

        self.entry_usuario = ctk.CTkEntry(
            tarjeta, placeholder_text="Ingresa tu nombre de usuario", width=310, height=42,
            corner_radius=10, font=ctk.CTkFont(size=13)
        )
        self.entry_usuario.pack(pady=(0, 10), padx=24)
        self.entry_usuario.bind("<Return>", lambda _e: self._registrar())

        # Campo Contraseña con botón de "ojito"
        ctk.CTkLabel(
            tarjeta, text="🔒  Contraseña",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=("#1f6aa5", "#4da3e0"), anchor="w"
        ).pack(anchor="w", padx=24, pady=(0, 3))

        frame_pass = ctk.CTkFrame(tarjeta, fg_color="transparent")
        frame_pass.pack(pady=(0, 8), padx=24)

        self.entry_contrasena = ctk.CTkEntry(
            frame_pass, placeholder_text="Ingresa tu contraseña", show="*",
            width=264, height=42, corner_radius=10, font=ctk.CTkFont(size=13)
        )
        self.entry_contrasena.pack(side="left", padx=(0, 6))
        self.entry_contrasena.bind("<Return>", lambda _e: self._registrar())

        self.boton_ojito = ctk.CTkButton(
            frame_pass, text="👁", width=40, height=42, corner_radius=10,
            fg_color=("gray85", "gray25"), text_color=("gray10", "gray90"),
            hover_color=("gray75", "gray35"), font=ctk.CTkFont(size=14),
            command=self._alternar_ver_contrasena
        )
        self.boton_ojito.pack(side="left")

        # Label de mensaje (ubicado dentro de la tarjeta)
        self.label_mensaje = ctk.CTkLabel(
            tarjeta, text="", font=ctk.CTkFont(size=12),
            text_color="#e03131", wraplength=310, justify="center"
        )
        self.label_mensaje.pack(pady=(2, 10), padx=20)

        # Botón Registrarme
        self.boton_registrar = ctk.CTkButton(
            tarjeta, text="Registrarme", width=310, height=42, corner_radius=10,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color="#1f6aa5", hover_color="#185280",
            command=self._registrar
        )
        self.boton_registrar.pack(pady=(0, 10), padx=24)

        # Botón Ya tengo cuenta (mismo color base, hover diferenciado)
        self.boton_volver_login = ctk.CTkButton(
            tarjeta, text="Ya tengo una cuenta  ➔", width=310, height=42, corner_radius=10,
            font=ctk.CTkFont(size=13, weight="bold"),
            fg_color="#1f6aa5", hover_color="#12466f",
            command=lambda: self.app.mostrar_pantalla("PantallaLogin")
        )
        self.boton_volver_login.pack(pady=(0, 14), padx=24)

        # Pie informativo
        ctk.CTkLabel(
            tarjeta, text="Software Matemático Inteligente",
            font=ctk.CTkFont(size=10), text_color="gray"
        ).pack(pady=(0, 14))

    def al_mostrar(self):
        """Se ejecuta al mostrar esta pantalla: limpia campos reales y restablece estados."""
        if self.entry_nombre.get():
            self.entry_nombre.delete(0, "end")
        if self.entry_usuario.get():
            self.entry_usuario.delete(0, "end")
        if self.entry_contrasena.get():
            self.entry_contrasena.delete(0, "end")
        self.label_mensaje.configure(text="")
        self._mostrar_contrasena = False
        self.entry_contrasena.configure(show="*")
        self.boton_ojito.configure(text="👁")
        self.entry_nombre.focus()

    def _alternar_ver_contrasena(self):
        """Alterna entre mostrar y ocultar los caracteres de la contraseña."""
        self._mostrar_contrasena = not self._mostrar_contrasena
        if self._mostrar_contrasena:
            self.entry_contrasena.configure(show="")
            self.boton_ojito.configure(text="🙈")
        else:
            self.entry_contrasena.configure(show="*")
            self.boton_ojito.configure(text="👁")

    def _registrar(self):
        nombre = self.entry_nombre.get().strip()
        usuario = self.entry_usuario.get().strip()
        contrasena = self.entry_contrasena.get()

        if not nombre or not usuario or not contrasena:
            self.label_mensaje.configure(
                text="⚠️ Por favor completa todos los campos.",
                text_color="#e03131"
            )
            return

        exito, mensaje = AuthController.registrar(nombre, usuario, contrasena)

        if exito:
            self.label_mensaje.configure(
                text=f"✅ {mensaje}",
                text_color="#2f9e44"
            )
            self.after(1000, lambda: self.app.mostrar_pantalla("PantallaLogin"))
        else:
            self.label_mensaje.configure(
                text=f"❌ {mensaje}",
                text_color="#e03131"
            )

