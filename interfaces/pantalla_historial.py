"""
pantalla_historial.py
Historial de consultas y análisis matemáticos del usuario,
con buscador en tiempo real, tarjetas de resumen y opción para borrar el historial.
"""

import customtkinter as ctk
from utils.config import APP_VERSION
from database.db_connection import obtener_conexion
from controllers.problema_controller import ProblemaController


class PantallaHistorial(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self._registros = []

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
            ("🕘  Historial", None, True),
            ("ℹ️  Información", lambda: self.app.mostrar_pantalla("PantallaInformacion"), False),
            ("⚙️  Configuración", self._abrir_configuracion, False),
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

    def _abrir_configuracion(self):
        if "PantallaConfiguracion" in self.app.frames:
            self.app.mostrar_pantalla("PantallaConfiguracion")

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
            bloque_titulo, text="🕘  Historial de Consultas",
            font=ctk.CTkFont(size=26, weight="bold"),
            text_color=("#1f6aa5", "#4da3e0")
        ).pack(anchor="w")

        ctk.CTkLabel(
            bloque_titulo, text="Registro de funciones analizadas y operaciones resueltas",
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

    # ------------------------------------------------------------------
    # Contenido principal
    # ------------------------------------------------------------------
    def _crear_contenido(self):
        contenedor = ctk.CTkFrame(self, fg_color="transparent")
        contenedor.grid(row=1, column=1, sticky="nsew", padx=16, pady=(4, 14))

        # Tarjeta superior: Buscador + Botón Borrar historial + Contador
        tarjeta_herramientas = ctk.CTkFrame(contenedor, corner_radius=14)
        tarjeta_herramientas.pack(fill="x", pady=(0, 12))

        ctk.CTkFrame(
            tarjeta_herramientas, height=4, corner_radius=2, fg_color="#1f6aa5"
        ).pack(fill="x", padx=16, pady=(12, 10))

        fila_busqueda = ctk.CTkFrame(tarjeta_herramientas, fg_color="transparent")
        fila_busqueda.pack(fill="x", padx=16, pady=(0, 12))
        fila_busqueda.grid_columnconfigure(0, weight=1)

        self.entry_buscar = ctk.CTkEntry(
            fila_busqueda, placeholder_text="🔍  Buscar por función, operación o palabra clave...",
            height=42, corner_radius=10, font=ctk.CTkFont(size=13)
        )
        self.entry_buscar.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        self.entry_buscar.bind("<KeyRelease>", lambda _e: self._filtrar())

        self.boton_borrar = ctk.CTkButton(
            fila_busqueda, text="🗑️  Borrar historial", width=160, height=42, corner_radius=10,
            fg_color="#e03131", hover_color="#c92a2a", font=ctk.CTkFont(size=13, weight="bold"),
            command=self._confirmar_borrar_historial
        )
        self.boton_borrar.grid(row=0, column=1)

        self.label_contador = ctk.CTkLabel(
            tarjeta_herramientas, text="Cargando consultas...", font=ctk.CTkFont(size=12), text_color="gray"
        )
        self.label_contador.pack(anchor="w", padx=18, pady=(0, 10))

        # Lista de consultas desplazable
        self.frame_lista = ctk.CTkScrollableFrame(contenedor, fg_color="transparent")
        self.frame_lista.pack(fill="both", expand=True)

    # ------------------------------------------------------------------
    # Ciclo de vida
    # ------------------------------------------------------------------
    def al_mostrar(self):
        usuario = self.app.usuario_actual or "usuario"
        if hasattr(self, "label_bienvenida"):
            self.label_bienvenida.configure(text=f"Hola, {usuario} 👋")
        if hasattr(self, "avatar"):
            self.avatar.configure(text=usuario[:1].upper() if usuario else "?")
        self._registros = ProblemaController.obtener_historial(usuario)
        self.entry_buscar.delete(0, "end")
        self._renderizar(self._registros)

    def _filtrar(self):
        texto = self.entry_buscar.get().lower().strip()
        if not texto:
            self._renderizar(self._registros)
            return
        filtrados = [
            r for r in self._registros
            if texto in str(r[1]).lower() or texto in str(r[2]).lower() or texto in str(r[3]).lower()
        ]
        self._renderizar(filtrados)

    def _renderizar(self, registros):
        for widget in self.frame_lista.winfo_children():
            widget.destroy()

        total = len(registros)
        self.label_contador.configure(
            text=f"Mostrando {total} consulta(s) guardada(s)" if total else "No hay consultas registradas"
        )

        if not registros:
            tarjeta_vacia = ctk.CTkFrame(self.frame_lista, corner_radius=14)
            tarjeta_vacia.pack(fill="x", pady=20, padx=10)
            ctk.CTkLabel(
                tarjeta_vacia, text="📭", font=ctk.CTkFont(size=40)
            ).pack(pady=(20, 6))
            ctk.CTkLabel(
                tarjeta_vacia, text="Aún no hay consultas en el historial.",
                font=ctk.CTkFont(size=15, weight="bold")
            ).pack(pady=(0, 4))
            ctk.CTkLabel(
                tarjeta_vacia,
                text="Resuelve o grafica problemas para que aparezcan registrados aquí automáticamente.",
                font=ctk.CTkFont(size=12), text_color="gray"
            ).pack(pady=(0, 20))
            return

        for _id, problema, respuesta, fecha, hora in registros:
            tarjeta = ctk.CTkFrame(self.frame_lista, corner_radius=12)
            tarjeta.pack(fill="x", pady=6, padx=4)

            # Determinar color de acento según el tipo de problema
            color_acento = "#1f6aa5"
            if "[📷" in problema:
                color_acento = "#e6590c"
            elif "[📈" in problema:
                color_acento = "#2fa572"

            ctk.CTkFrame(
                tarjeta, height=3, corner_radius=2, fg_color=color_acento
            ).pack(fill="x", padx=12, pady=(10, 6))

            encabezado_tarjeta = ctk.CTkFrame(tarjeta, fg_color="transparent")
            encabezado_tarjeta.pack(fill="x", padx=14, pady=(0, 4))
            encabezado_tarjeta.grid_columnconfigure(0, weight=1)

            ctk.CTkLabel(
                encabezado_tarjeta, text=f"📌  {problema}", wraplength=780, justify="left",
                font=ctk.CTkFont(size=14, weight="bold"), text_color=("#1f6aa5", "#4da3e0")
            ).grid(row=0, column=0, sticky="w")

            ctk.CTkLabel(
                encabezado_tarjeta, text=f"📅 {fecha}  ⏰ {hora}", font=ctk.CTkFont(size=11), text_color="gray"
            ).grid(row=0, column=1, sticky="e")

            # Caja de respuesta
            caja_respuesta = ctk.CTkTextbox(
                tarjeta, height=90, font=ctk.CTkFont(size=12), wrap="word", corner_radius=8
            )
            caja_respuesta.pack(fill="both", expand=True, padx=14, pady=(4, 12))
            caja_respuesta.insert("1.0", respuesta)
            caja_respuesta.configure(state="disabled")

    # ------------------------------------------------------------------
    # Borrado de historial con confirmación
    # ------------------------------------------------------------------
    def _confirmar_borrar_historial(self):
        usuario = self.app.usuario_actual
        if not usuario:
            return

        # Ventana modal de confirmación
        dialogo = ctk.CTkToplevel(self)
        dialogo.title("Confirmar eliminación")
        dialogo.geometry("420x220")
        dialogo.resizable(False, False)
        dialogo.grab_set()

        # Centrar diálogo
        dialogo.update_idletasks()
        x = max(0, int((dialogo.winfo_screenwidth() - 420) / 2))
        y = max(0, int((dialogo.winfo_screenheight() - 220) / 2))
        dialogo.geometry(f"420x220+{x}+{y}")

        tarjeta_modal = ctk.CTkFrame(dialogo, corner_radius=14)
        tarjeta_modal.pack(fill="both", expand=True, padx=16, pady=16)

        ctk.CTkLabel(
            tarjeta_modal, text="⚠️  ¿Borrar todo el historial?",
            font=ctk.CTkFont(size=16, weight="bold"), text_color="#e03131"
        ).pack(pady=(16, 6))

        ctk.CTkLabel(
            tarjeta_modal,
            text="Esta acción eliminará de forma permanente todas tus consultas guardadas. ¿Deseas continuar?",
            font=ctk.CTkFont(size=12), text_color="gray", wraplength=340, justify="center"
        ).pack(pady=(0, 18), padx=14)

        fila_botones = ctk.CTkFrame(tarjeta_modal, fg_color="transparent")
        fila_botones.pack(anchor="center")

        def _cancelar():
            dialogo.destroy()

        def _eliminar():
            try:
                conexion = obtener_conexion()
                cursor = conexion.cursor()
                cursor.execute("DELETE FROM historial WHERE usuario = ?", (usuario,))
                conexion.commit()
                conexion.close()
                dialogo.destroy()
                self._registros = []
                self._renderizar([])
            except Exception as err:
                print(f"[Error] No se pudo borrar el historial: {err}")
                dialogo.destroy()

        ctk.CTkButton(
            fila_botones, text="Cancelar", width=120, height=36, corner_radius=10,
            fg_color=("gray85", "gray25"), text_color=("gray10", "gray90"),
            hover_color=("gray75", "gray35"), command=_cancelar
        ).pack(side="left", padx=8)

        ctk.CTkButton(
            fila_botones, text="Sí, borrar todo", width=140, height=36, corner_radius=10,
            fg_color="#e03131", hover_color="#c92a2a", font=ctk.CTkFont(size=13, weight="bold"),
            command=_eliminar
        ).pack(side="left", padx=8)

