"""
pantalla_configuracion.py
Ajustes generales de la interfaz, temas visuales y preferencias del usuario.
"""

import customtkinter as ctk
from utils.config import APP_VERSION


class PantallaConfiguracion(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self._crear_sidebar()
        self._crear_encabezado()
        self._crear_contenido()

    # ------------------------------------------------------------------
    # Sidebar (columna izquierda, fija)
    # ------------------------------------------------------------------
    def _crear_sidebar(self):
        barra = ctk.CTkFrame(self, width=250, corner_radius=0, fg_color=("gray95", "gray14"))
        barra.grid(row=0, column=0, rowspan=2, sticky="nsw")
        barra.grid_propagate(False)

        self.label_bienvenida = ctk.CTkLabel(
            barra, text="", font=ctk.CTkFont(size=20, weight="bold"),
            anchor="w", justify="left"
        )
        self.label_bienvenida.pack(pady=(28, 0), padx=22, anchor="w")

        ctk.CTkLabel(
            barra, text="Simulador de Funciones Matemáticas",
            font=ctk.CTkFont(size=12), text_color="gray",
            anchor="w", justify="left", wraplength=200
        ).pack(pady=(2, 22), padx=22, anchor="w")

        opciones = [
            ("🏠  Dashboard / Menú", lambda: self.app.mostrar_pantalla("PantallaMenu"), False),
            ("📝  Resolver problema", lambda: self.app.mostrar_pantalla("PantallaResolver"), False),
            ("📷  Escanear problema (cámara)", lambda: self.app.mostrar_pantalla("PantallaEscaner"), False),
            ("🕘  Historial", lambda: self.app.mostrar_pantalla("PantallaHistorial"), False),
            ("ℹ️  Información", lambda: self.app.mostrar_pantalla("PantallaInformacion"), False),
            ("⚙️  Configuración", None, True),
            ("🚪  Cerrar sesión", self.app.cerrar_sesion, False),
            ("❌  Salir", self.app._cerrar_aplicacion, False),
        ]

        for texto, accion, activo in opciones:
            if activo:
                ctk.CTkButton(
                    barra, text=texto, width=206, height=44, corner_radius=10,
                    anchor="w", fg_color=("#1f6aa5", "#1f6aa5"),
                    text_color="white", hover_color=("#185280", "#185280"),
                    command=accion if accion else (lambda: None)
                ).pack(pady=4, padx=22)
            else:
                ctk.CTkButton(
                    barra, text=texto, width=206, height=44, corner_radius=10,
                    anchor="w", command=accion
                ).pack(pady=4, padx=22)

        # Relleno flexible para empujar la versión hasta el fondo
        ctk.CTkFrame(barra, fg_color="transparent").pack(fill="both", expand=True)

        ctk.CTkFrame(barra, height=1, fg_color=("gray80", "gray25")).pack(fill="x", padx=22, pady=(0, 8))
        ctk.CTkLabel(
            barra, text="🧮  Simulador de Funciones",
            font=ctk.CTkFont(size=11, weight="bold"), text_color="gray",
            anchor="w"
        ).pack(padx=22, anchor="w")
        ctk.CTkLabel(
            barra, text=f"Versión {APP_VERSION}",
            font=ctk.CTkFont(size=11), text_color="gray", anchor="w"
        ).pack(padx=22, pady=(0, 18), anchor="w")

    # ------------------------------------------------------------------
    # Encabezado superior
    # ------------------------------------------------------------------
    def _crear_encabezado(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=1, sticky="ew", padx=24, pady=(20, 4))
        header.grid_columnconfigure(0, weight=1)

        bloque_titulo = ctk.CTkFrame(header, fg_color="transparent")
        bloque_titulo.grid(row=0, column=0, sticky="w")

        ctk.CTkLabel(
            bloque_titulo, text="⚙️  Configuración del Sistema",
            font=ctk.CTkFont(size=26, weight="bold"),
            text_color=("#1f6aa5", "#4da3e0")
        ).pack(anchor="w")

        ctk.CTkLabel(
            bloque_titulo, text="Personaliza la apariencia y el comportamiento de la aplicación",
            font=ctk.CTkFont(size=13), text_color="gray"
        ).pack(anchor="w")

        bloque_acciones = ctk.CTkFrame(header, fg_color="transparent")
        bloque_acciones.grid(row=0, column=1, sticky="e")

        ctk.CTkButton(
            bloque_acciones, text="⬅️ Menú", width=88, height=38, corner_radius=10,
            fg_color=("gray85", "gray25"), text_color=("gray10", "gray90"),
            hover_color=("gray75", "gray35"),
            command=lambda: self.app.mostrar_pantalla("PantallaMenu")
        ).pack(side="left", padx=(0, 10))

        self.boton_tema = ctk.CTkButton(
            bloque_acciones, text="🌙", width=38, height=38, corner_radius=19,
            fg_color=("gray85", "gray25"), text_color=("gray10", "gray90"),
            hover_color=("gray75", "gray35"), command=self._alternar_tema
        )
        self.boton_tema.pack(side="left", padx=(0, 10))

        self.avatar = ctk.CTkLabel(
            bloque_acciones, text="?", width=38, height=38, corner_radius=19,
            fg_color="#1f6aa5", text_color="white",
            font=ctk.CTkFont(size=15, weight="bold")
        )
        self.avatar.pack(side="left")

    def _alternar_tema(self):
        modo_actual = ctk.get_appearance_mode()
        nuevo_modo = "Dark" if modo_actual == "Light" else "Light"
        ctk.set_appearance_mode(nuevo_modo)
        self.boton_tema.configure(text="☀️" if nuevo_modo == "Dark" else "🌙")
        if hasattr(self, "selector_apariencia"):
            self.selector_apariencia.set(nuevo_modo)

    # ------------------------------------------------------------------
    # Contenido principal
    # ------------------------------------------------------------------
    def _crear_contenido(self):
        contenido = ctk.CTkScrollableFrame(self, fg_color="transparent")
        contenido.grid(row=1, column=1, sticky="nsew", padx=16, pady=(4, 14))

        # Tarjeta 1: Apariencia y Tema Visual
        tarjeta_tema = ctk.CTkFrame(contenido, corner_radius=14)
        tarjeta_tema.pack(fill="x", pady=(0, 12))

        ctk.CTkFrame(
            tarjeta_tema, height=4, corner_radius=2, fg_color="#1f6aa5"
        ).pack(fill="x", padx=16, pady=(14, 8))

        ctk.CTkLabel(
            tarjeta_tema, text="🎨  Tema y Apariencia Visual",
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(anchor="w", padx=18, pady=(0, 2))

        ctk.CTkLabel(
            tarjeta_tema,
            text="Selecciona el modo de visualización de la aplicación según tu preferencia.",
            font=ctk.CTkFont(size=12), text_color="gray"
        ).pack(anchor="w", padx=18, pady=(0, 12))

        self.selector_apariencia = ctk.CTkOptionMenu(
            tarjeta_tema, values=["System", "Light", "Dark"], height=38, width=200, corner_radius=10,
            command=self._cambiar_apariencia
        )
        self.selector_apariencia.set(ctk.get_appearance_mode())
        self.selector_apariencia.pack(anchor="w", padx=18, pady=(0, 16))

        # Tarjeta 2: Preferencias del Simulador
        tarjeta_simulador = ctk.CTkFrame(contenido, corner_radius=14)
        tarjeta_simulador.pack(fill="x", pady=(0, 12))

        ctk.CTkFrame(
            tarjeta_simulador, height=4, corner_radius=2, fg_color="#2fa572"
        ).pack(fill="x", padx=16, pady=(14, 8))

        ctk.CTkLabel(
            tarjeta_simulador, text="📊  Preferencias de Gráficas y Cálculo",
            font=ctk.CTkFont(size=16, weight="bold"), text_color="#2fa572"
        ).pack(anchor="w", padx=18, pady=(0, 2))

        ctk.CTkLabel(
            tarjeta_simulador,
            text=(
                "Los controles avanzados de visualización (color de trazo, visualización de ejes, "
                "cuadrícula, superposición de curvas y exportación a PNG/PDF) se configuran "
                "directamente en tiempo real desde la pantalla 'Resolver problema'."
            ),
            font=ctk.CTkFont(size=12), text_color="gray", wraplength=780, justify="left"
        ).pack(anchor="w", padx=18, pady=(0, 16))

        # Tarjeta 3: Cuenta y Sesión Activa
        tarjeta_sesion = ctk.CTkFrame(contenido, corner_radius=14)
        tarjeta_sesion.pack(fill="x", pady=(0, 12))

        ctk.CTkFrame(
            tarjeta_sesion, height=4, corner_radius=2, fg_color="#e6590c"
        ).pack(fill="x", padx=16, pady=(14, 8))

        ctk.CTkLabel(
            tarjeta_sesion, text="👤  Cuenta y Sesión Activa",
            font=ctk.CTkFont(size=16, weight="bold"), text_color="#e6590c"
        ).pack(anchor="w", padx=18, pady=(0, 2))

        self.label_usuario_sesion = ctk.CTkLabel(
            tarjeta_sesion, text="Usuario: —", font=ctk.CTkFont(size=13)
        )
        self.label_usuario_sesion.pack(anchor="w", padx=18, pady=(4, 12))

        fila_botones = ctk.CTkFrame(tarjeta_sesion, fg_color="transparent")
        fila_botones.pack(anchor="w", padx=18, pady=(0, 16))

        ctk.CTkButton(
            fila_botones, text="🚪  Cerrar sesión", width=140, height=36, corner_radius=10,
            fg_color="#1f6aa5", hover_color="#185280", font=ctk.CTkFont(size=13, weight="bold"),
            command=self.app.cerrar_sesion
        ).pack(side="left", padx=(0, 10))

    def al_mostrar(self):
        usuario = self.app.usuario_actual or "usuario"
        if hasattr(self, "label_bienvenida"):
            self.label_bienvenida.configure(text=f"Hola, {usuario} 👋")
        if hasattr(self, "avatar"):
            self.avatar.configure(text=usuario[:1].upper() if usuario else "?")
        if hasattr(self, "label_usuario_sesion"):
            self.label_usuario_sesion.configure(text=f"Usuario activo: @{usuario}")
        self.selector_apariencia.set(ctk.get_appearance_mode())

    def _cambiar_apariencia(self, valor):
        ctk.set_appearance_mode(valor)
        if hasattr(self, "boton_tema"):
            self.boton_tema.configure(text="☀️" if valor == "Dark" else "🌙")

