"""
pantalla_resolver.py
Simulador Inteligente de Funciones Matemáticas.

Esta pantalla (accesible desde el botón "Resolver problema" del menú)
funciona como un mini-dashboard con diseño visual consistente con PantallaMenu:
  - Panel izquierdo: navegación rápida a las demás secciones de la app
    (mismo patrón, dimensiones y colores que PantallaMenu).
  - Encabezado: título, switch de tema claro/oscuro y avatar de usuario.
  - Panel derecho: el asistente inteligente en sí con tarjetas temáticas:
      1) Entrada de función u operación con botones de acción rápida.
      2) Gráfica interactiva 2D con barra de herramientas y opciones avanzadas.
      3) Cuadrícula de tarjetas de análisis matemático con acentos de color.
      4) Tabla de valores y vista previa de f(x).
      5) Explicación generada por IA.
      6) Tarjeta de resultado para operaciones aritméticas directas.

Conserva el 100% de la lógica original, funciones, cálculos matemáticos,
integración con IA (Groq) y concurrencia por hilos.
"""

import re
import time
import threading
import customtkinter as ctk
from tkinter import colorchooser, filedialog
from utils.config import APP_VERSION
from controllers.problema_controller import ProblemaController

# Matplotlib es opcional en tiempo de import: si no está instalado
# (falta 'pip install -r requirements.txt'), la pantalla igual carga y
# explica qué falta, en vez de tumbar toda la aplicación.
try:
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
    _GRAFICOS_DISPONIBLE = True
    _ERROR_IMPORTACION_GRAFICOS = ""
except ImportError as _err:
    _GRAFICOS_DISPONIBLE = False
    _ERROR_IMPORTACION_GRAFICOS = str(_err)

# Paleta de colores para las líneas de la gráfica (coherente con el
# tema azul de la app; se van rotando si se grafican varias funciones).
_COLORES_GRAFICA = ["#1f6aa5", "#2fa572", "#e6590c", "#e64980", "#845ef7", "#12b886"]

# Tarjetas de información: (clave interna, título mostrado en la tarjeta)
_TARJETAS_INFO = [
    ("dominio", "📐 Dominio"),
    ("rango", "📏 Rango"),
    ("raices", "🎯 Raíces"),
    ("interseccion_y", "✂️ Intersección eje Y"),
    ("maximos", "🔺 Máximos"),
    ("minimos", "🔻 Mínimos"),
    ("puntos_criticos", "📍 Puntos críticos"),
    ("crecimiento", "📈 Creciente en"),
    ("decrecimiento", "📉 Decreciente en"),
    ("concavidad", "〰️ Concavidad"),
    ("derivada", "∂ Derivada"),
    ("integral", "∫ Integral"),
]

# Colores de acento para las tarjetas de información (coherentes con pantalla_menu.py)
_ACENTOS_INFO = {
    "dominio": "#1f6aa5",
    "rango": "#1f6aa5",
    "raices": "#2fa572",
    "interseccion_y": "#2fa572",
    "maximos": "#e6590c",
    "minimos": "#e6590c",
    "puntos_criticos": "#e6590c",
    "crecimiento": "#12b886",
    "decrecimiento": "#e64980",
    "concavidad": "#845ef7",
    "derivada": "#1f6aa5",
    "integral": "#845ef7",
}

# Detecta si el texto ingresado corresponde a una FUNCIÓN matemática
# (contiene la variable "x" como token independiente).
_PATRON_VARIABLE_X = re.compile(r'(?<![a-zA-Z])x(?![a-zA-Z])')


def _es_funcion_matematica(texto):
    return bool(_PATRON_VARIABLE_X.search(texto or ""))


class PantallaResolver(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app

        # --- Estado interno del simulador ---
        self._ultima_funcion = ""
        self._ultimo_analisis = {}
        self._mantener_graficas = False
        self._mostrar_ejes = True
        self._mostrar_cuadricula = True
        self._lineas_datos = []  # [{"funcion":..., "x":[...], "y":[...], "color":...}, ...]
        self._indice_color = 0
        self._color_actual = _COLORES_GRAFICA[0]
        self.etiquetas_info = {}
        self._historial_zoom = []
        self._pan_active = False
        self._pan_x0 = None
        self._pan_y0 = None
        self._pan_xlim0 = None
        self._pan_ylim0 = None

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self._crear_panel_izquierdo()
        self._crear_encabezado()
        self._crear_panel_derecho()

    # ------------------------------------------------------------------
    # Panel izquierdo: navegación (mismo patrón y estilos que PantallaMenu)
    # ------------------------------------------------------------------
    def _crear_panel_izquierdo(self):
        barra = ctk.CTkFrame(self, width=250, corner_radius=0, fg_color=("gray95", "gray14"))
        barra.grid(row=0, column=0, rowspan=2, sticky="nsw")
        barra.grid_propagate(False)

        self.label_bienvenida = ctk.CTkLabel(
            barra, text="", font=ctk.CTkFont(size=20, weight="bold"),
            anchor="w", justify="left"
        )
        self.label_bienvenida.pack(pady=(28, 0), padx=22, anchor="w")

        # Alias por compatibilidad
        self.label_usuario_barra = self.label_bienvenida

        ctk.CTkLabel(
            barra, text="Simulador de Funciones Matemáticas",
            font=ctk.CTkFont(size=12), text_color="gray",
            anchor="w", justify="left", wraplength=200
        ).pack(pady=(2, 22), padx=22, anchor="w")

        opciones = [
            ("🏠  Dashboard / Menú", lambda: self.app.mostrar_pantalla("PantallaMenu"), False),
            ("📝  Resolver problema", None, True),
            ("📷  Escanear problema (cámara)", lambda: self.app.mostrar_pantalla("PantallaEscaner"), False),
            ("🕘  Historial", lambda: self.app.mostrar_pantalla("PantallaHistorial"), False),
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
    # Encabezado: título + alternar tema + avatar de usuario
    # ------------------------------------------------------------------
    def _crear_encabezado(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=1, sticky="ew", padx=24, pady=(20, 4))
        header.grid_columnconfigure(0, weight=1)

        bloque_titulo = ctk.CTkFrame(header, fg_color="transparent")
        bloque_titulo.grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(
            bloque_titulo, text="Simulador Inteligente de Funciones",
            font=ctk.CTkFont(size=26, weight="bold"),
            text_color=("#1f6aa5", "#4da3e0")
        ).pack(anchor="w")
        ctk.CTkLabel(
            bloque_titulo, text="Resolución paso a paso, análisis matemático y gráficas interactivas",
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

        self.label_usuario_encabezado = ctk.CTkLabel(
            bloque_acciones, text="", font=ctk.CTkFont(size=13),
            text_color="gray"
        )
        self.label_usuario_encabezado.pack(side="left", padx=(0, 10))

        self.avatar = ctk.CTkLabel(
            bloque_acciones, text="?", width=38, height=38, corner_radius=19,
            fg_color="#1f6aa5", text_color="white",
            font=ctk.CTkFont(size=15, weight="bold")
        )
        self.avatar.pack(side="left")

        # Alias por compatibilidad
        self.avatar_encabezado = self.avatar

    def _alternar_tema(self):
        modo_actual = ctk.get_appearance_mode()
        nuevo_modo = "Dark" if modo_actual == "Light" else "Light"
        ctk.set_appearance_mode(nuevo_modo)
        self.boton_tema.configure(text="☀️" if nuevo_modo == "Dark" else "🌙")

    # ------------------------------------------------------------------
    # Panel derecho: el simulador (contenido desplazable)
    # ------------------------------------------------------------------
    def _crear_panel_derecho(self):
        self.contenido = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.contenido.grid(row=1, column=1, sticky="nsew", padx=16, pady=(4, 14))
        self.contenido.grid_columnconfigure(0, weight=1)

        self._crear_tarjeta_entrada()
        self._crear_tarjeta_grafica()
        self._crear_tarjetas_info()
        self._crear_tarjeta_tabla_y_preview()
        self._crear_tarjeta_explicacion()
        self._crear_tarjeta_operacion()

    # --- Tarjeta 1: entrada de función + botones ---
    def _crear_tarjeta_entrada(self):
        tarjeta = ctk.CTkFrame(self.contenido, corner_radius=14)
        tarjeta.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        tarjeta.grid_columnconfigure(0, weight=1)

        ctk.CTkFrame(
            tarjeta, height=4, corner_radius=2, fg_color="#1f6aa5"
        ).grid(row=0, column=0, sticky="ew", padx=18, pady=(14, 8))

        ctk.CTkLabel(
            tarjeta, text="🧠  Simulador Inteligente de Funciones Matemáticas",
            font=ctk.CTkFont(size=17, weight="bold")
        ).grid(row=1, column=0, sticky="w", padx=18, pady=(0, 2))

        ctk.CTkLabel(
            tarjeta,
            text=(
                "Escribe una función (\"x^3 - 3x + 2\", \"sin(x)\", \"e^x\") para análisis completo con gráfica, "
                "o una operación (\"2+3\", \"√25\", \"log(100)\") para obtener el resultado con explicación de IA."
            ),
            font=ctk.CTkFont(size=12), text_color="gray",
            anchor="w", justify="left", wraplength=720
        ).grid(row=2, column=0, sticky="w", padx=18, pady=(0, 10))

        self.entrada_funcion = ctk.CTkEntry(
            tarjeta, placeholder_text="f(x) = x^3 - 3x + 2   |   sin(x)   |   2 + 3 * 5   |   calcula las raíces",
            height=52, font=ctk.CTkFont(family="Cambria", size=17), corner_radius=10
        )
        self.entrada_funcion.grid(row=3, column=0, sticky="ew", padx=18, pady=(0, 8))
        self.entrada_funcion.bind("<Return>", lambda _evento: self._click_resolver())

        ctk.CTkLabel(
            tarjeta,
            text="Ejemplos rápidos: x^3 - 3x + 2,  sin(x),  e^x,  ln(x),  sqrt(x),  2 + 3 * 5,  log(100)",
            font=ctk.CTkFont(size=11), text_color="gray", anchor="w", justify="left"
        ).grid(row=4, column=0, sticky="w", padx=18, pady=(0, 12))

        frame_botones = ctk.CTkFrame(tarjeta, fg_color="transparent")
        frame_botones.grid(row=5, column=0, sticky="w", padx=14, pady=(0, 8))

        self.boton_resolver = ctk.CTkButton(
            frame_botones, text="✅  Resolver con IA", height=40, width=160, corner_radius=10,
            font=ctk.CTkFont(size=13, weight="bold"), fg_color="#1f6aa5", hover_color="#185280",
            command=self._click_resolver
        )
        self.boton_resolver.pack(side="left", padx=4)

        self.boton_graficar = ctk.CTkButton(
            frame_botones, text="📈  Graficar función", height=40, width=160, corner_radius=10,
            font=ctk.CTkFont(size=13, weight="bold"), fg_color="#2fa572", hover_color="#248259",
            command=self._click_graficar
        )
        self.boton_graficar.pack(side="left", padx=4)

        self.boton_explicar = ctk.CTkButton(
            frame_botones, text="🗣️  Explicar IA", height=40, width=145, corner_radius=10,
            font=ctk.CTkFont(size=13, weight="bold"), fg_color="#e6590c", hover_color="#b84609",
            command=self._click_explicar
        )
        self.boton_explicar.pack(side="left", padx=4)

        self.boton_limpiar = ctk.CTkButton(
            frame_botones, text="🗑️  Limpiar", height=40, width=115, corner_radius=10,
            font=ctk.CTkFont(size=13), fg_color=("gray85", "gray25"), text_color=("gray10", "gray90"),
            hover_color=("gray75", "gray35"), command=self._click_limpiar
        )
        self.boton_limpiar.pack(side="left", padx=4)

        self.label_estado = ctk.CTkLabel(
            tarjeta, text="", text_color="gray", font=ctk.CTkFont(size=12),
            anchor="w", justify="left", wraplength=720
        )
        self.label_estado.grid(row=6, column=0, sticky="w", padx=18, pady=(2, 16))

    # --- Tarjeta 2: gráfica interactiva ---
    def _crear_tarjeta_grafica(self):
        tarjeta = ctk.CTkFrame(self.contenido, corner_radius=14)
        tarjeta.grid(row=1, column=0, sticky="ew", pady=(0, 12))
        tarjeta.grid_columnconfigure(0, weight=1)
        self.panel_grafica = tarjeta

        ctk.CTkFrame(
            tarjeta, height=4, corner_radius=2, fg_color="#1f6aa5"
        ).grid(row=0, column=0, sticky="ew", padx=18, pady=(14, 8))

        encabezado = ctk.CTkFrame(tarjeta, fg_color="transparent")
        encabezado.grid(row=1, column=0, sticky="ew", padx=18, pady=(0, 8))
        encabezado.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            encabezado, text="📉  Gráfica interactiva de la función",
            font=ctk.CTkFont(size=16, weight="bold")
        ).grid(row=0, column=0, sticky="w")

        self.switch_mantener = ctk.CTkSwitch(
            encabezado, text="Mantener varias gráficas", command=self._alternar_mantener
        )
        self.switch_mantener.grid(row=0, column=1, sticky="e")

        if not _GRAFICOS_DISPONIBLE:
            ctk.CTkLabel(
                tarjeta,
                text=(
                    "⚠️ Falta instalar los paquetes de gráficas.\n"
                    "Ejecuta: pip install -r requirements.txt\n"
                    f"(detalle: {_ERROR_IMPORTACION_GRAFICOS})"
                ),
                text_color="red", justify="center"
            ).grid(row=2, column=0, pady=20, padx=18)
            return

        self.figura = Figure(figsize=(7.0, 3.8), dpi=100)
        self.ax = self.figura.add_subplot(111)
        self._aplicar_estilo_grafica_vacia()

        contenedor_lienzo = ctk.CTkFrame(tarjeta, fg_color="transparent")
        contenedor_lienzo.grid(row=2, column=0, sticky="ew", padx=14, pady=(0, 6))

        self.lienzo = FigureCanvasTkAgg(self.figura, master=contenedor_lienzo)
        self.lienzo.get_tk_widget().pack(fill="both", expand=True)

        # Conectar eventos interactivos nativos de matplotlib para paneo y zoom por mouse
        self.lienzo.mpl_connect("scroll_event", self._on_scroll)
        self.lienzo.mpl_connect("button_press_event", self._on_press)
        self.lienzo.mpl_connect("motion_notify_event", self._on_motion)
        self.lienzo.mpl_connect("button_release_event", self._on_release)

        # Evitar que la rueda del mouse sobre la gráfica también desplace
        # el contenido de toda la pantalla: el panel derecho es un
        # CTkScrollableFrame que captura el scroll de forma global
        # (bind_all), así que sin esto cada scroll para hacer zoom en la
        # gráfica también mueve la página por fuera. Se agrega (add="+")
        # un manejador extra sobre el propio canvas que corta la
        # propagación del evento después de que matplotlib ya hizo su
        # zoom (self._on_scroll), sin tocar el binding original.
        widget_lienzo = self.lienzo.get_tk_widget()
        for secuencia in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            widget_lienzo.bind(secuencia, self._bloquear_scroll_pagina, add="+")

        frame_barra_mpl = ctk.CTkFrame(tarjeta, fg_color="transparent")
        frame_barra_mpl.grid(row=3, column=0, sticky="ew", padx=14, pady=(0, 6))
        self.barra_herramientas = NavigationToolbar2Tk(self.lienzo, frame_barra_mpl)
        self.barra_herramientas.update()

        frame_extra = ctk.CTkFrame(tarjeta, fg_color="transparent")
        frame_extra.grid(row=4, column=0, sticky="w", padx=14, pady=(2, 16))

        # Herramientas rápidas integradas (coexisten con la navegación por mouse)
        herramientas_zoom = [
            ("🔍+", "Zoom +", self._zoom_mas),
            ("🔍-", "Zoom -", self._zoom_menos),
            ("⛶", "Ajustar", self._ajustar_vista),
            ("↩", "Deshacer", self._deshacer_zoom),
        ]
        for icono, tooltip, accion in herramientas_zoom:
            ctk.CTkButton(
                frame_extra, text=f"{icono} {tooltip}", width=95, height=36, corner_radius=10,
                fg_color=("gray85", "gray25"), text_color=("gray10", "gray90"),
                hover_color=("gray75", "gray35"), font=ctk.CTkFont(size=12),
                command=accion
            ).pack(side="left", padx=3)

        ctk.CTkButton(
            frame_extra, text="🎨 Color", width=95, height=36, corner_radius=10,
            fg_color=("gray85", "gray25"), text_color=("gray10", "gray90"),
            hover_color=("gray75", "gray35"), command=self._cambiar_color
        ).pack(side="left", padx=3)

        ctk.CTkButton(
            frame_extra, text="📐 Ejes", width=85, height=36, corner_radius=10,
            fg_color=("gray85", "gray25"), text_color=("gray10", "gray90"),
            hover_color=("gray75", "gray35"), command=self._alternar_ejes
        ).pack(side="left", padx=3)

        ctk.CTkButton(
            frame_extra, text="▦ Cuadrícula", width=105, height=36, corner_radius=10,
            fg_color=("gray85", "gray25"), text_color=("gray10", "gray90"),
            hover_color=("gray75", "gray35"), command=self._alternar_cuadricula
        ).pack(side="left", padx=3)

        ctk.CTkButton(
            frame_extra, text="🖼️ Exportar PNG", width=125, height=36, corner_radius=10,
            fg_color=("gray85", "gray25"), text_color=("gray10", "gray90"),
            hover_color=("gray75", "gray35"), command=self._exportar_imagen
        ).pack(side="left", padx=3)

        ctk.CTkButton(
            frame_extra, text="📄 Guardar PDF", width=120, height=36, corner_radius=10,
            fg_color=("gray85", "gray25"), text_color=("gray10", "gray90"),
            hover_color=("gray75", "gray35"), command=self._guardar_pdf
        ).pack(side="left", padx=3)

    # --- Tarjeta 3: cuadrícula de tarjetas informativas ---
    def _crear_tarjetas_info(self):
        contenedor = ctk.CTkFrame(self.contenido, fg_color="transparent")
        contenedor.grid(row=2, column=0, sticky="ew", pady=(0, 12))
        for columna in range(4):
            contenedor.grid_columnconfigure(columna, weight=1)
        self.panel_info = contenedor

        for indice, (clave, titulo) in enumerate(_TARJETAS_INFO):
            fila, columna = divmod(indice, 4)
            tarjeta = ctk.CTkFrame(contenedor, corner_radius=12)
            tarjeta.grid(row=fila, column=columna, sticky="nsew", padx=5, pady=5)

            color_acento = _ACENTOS_INFO.get(clave, "#1f6aa5")

            ctk.CTkFrame(
                tarjeta, height=4, corner_radius=2, fg_color=color_acento
            ).pack(fill="x", padx=10, pady=(10, 6))

            ctk.CTkLabel(
                tarjeta, text=titulo, font=ctk.CTkFont(size=12, weight="bold"),
                text_color=color_acento, anchor="w"
            ).pack(anchor="w", padx=12, pady=(0, 2))

            etiqueta_valor = ctk.CTkLabel(
                tarjeta, text="—", font=ctk.CTkFont(size=12, weight="bold"), anchor="w", justify="left",
                wraplength=190, text_color=("gray20", "gray85")
            )
            etiqueta_valor.pack(anchor="w", padx=12, pady=(0, 10), fill="x")
            self.etiquetas_info[clave] = etiqueta_valor

    # --- Tarjeta 4: tabla de valores + vista previa ---
    def _crear_tarjeta_tabla_y_preview(self):
        contenedor = ctk.CTkFrame(self.contenido, fg_color="transparent")
        contenedor.grid(row=3, column=0, sticky="ew", pady=(0, 12))
        contenedor.grid_columnconfigure(0, weight=1)
        contenedor.grid_columnconfigure(1, weight=1)
        self.panel_tabla_preview = contenedor

        # Tarjeta Tabla
        tarjeta_tabla = ctk.CTkFrame(contenedor, corner_radius=14)
        tarjeta_tabla.grid(row=0, column=0, sticky="nsew", padx=(0, 6))

        ctk.CTkFrame(
            tarjeta_tabla, height=4, corner_radius=2, fg_color="#845ef7"
        ).pack(fill="x", padx=12, pady=(12, 6))

        ctk.CTkLabel(
            tarjeta_tabla, text="🔢  Tabla de valores", font=ctk.CTkFont(size=14, weight="bold"),
            text_color="#845ef7", anchor="w"
        ).pack(anchor="w", padx=14, pady=(0, 6))

        self.texto_tabla = ctk.CTkTextbox(
            tarjeta_tabla, height=170, font=ctk.CTkFont(family="Consolas", size=12),
            corner_radius=10
        )
        self.texto_tabla.pack(fill="both", expand=True, padx=14, pady=(0, 14))
        self.texto_tabla.configure(state="disabled")

        # Tarjeta Vista Previa
        tarjeta_preview = ctk.CTkFrame(contenedor, corner_radius=14)
        tarjeta_preview.grid(row=0, column=1, sticky="nsew", padx=(6, 0))

        ctk.CTkFrame(
            tarjeta_preview, height=4, corner_radius=2, fg_color="#12b886"
        ).pack(fill="x", padx=12, pady=(12, 6))

        ctk.CTkLabel(
            tarjeta_preview, text="👁️  Vista previa de f(x)", font=ctk.CTkFont(size=14, weight="bold"),
            text_color="#12b886", anchor="w"
        ).pack(anchor="w", padx=14, pady=(0, 6))

        self.texto_preview = ctk.CTkTextbox(
            tarjeta_preview, height=170, font=ctk.CTkFont(family="Consolas", size=13),
            corner_radius=10
        )
        self.texto_preview.pack(fill="both", expand=True, padx=14, pady=(0, 14))
        self.texto_preview.configure(state="disabled")

    # --- Tarjeta 5: explicación generada por la IA ---
    def _crear_tarjeta_explicacion(self):
        tarjeta = ctk.CTkFrame(self.contenido, corner_radius=14)
        tarjeta.grid(row=4, column=0, sticky="ew", pady=(0, 16))
        self.panel_explicacion = tarjeta

        ctk.CTkFrame(
            tarjeta, height=4, corner_radius=2, fg_color="#e6590c"
        ).pack(fill="x", padx=14, pady=(14, 6))

        ctk.CTkLabel(
            tarjeta, text="🗣️  Explicación didáctica de la IA",
            font=ctk.CTkFont(size=15, weight="bold"), text_color="#e6590c", anchor="w"
        ).pack(anchor="w", padx=16, pady=(0, 6))

        self.texto_explicacion = ctk.CTkTextbox(
            tarjeta, height=130, font=ctk.CTkFont(size=13), wrap="word", corner_radius=10
        )
        self.texto_explicacion.pack(fill="both", expand=True, padx=14, pady=(0, 14))
        self.texto_explicacion.configure(state="disabled")

    # --- Tarjeta 6: resultado de una operación sin variable -----------
    def _crear_tarjeta_operacion(self):
        tarjeta = ctk.CTkFrame(self.contenido, corner_radius=14)
        tarjeta.grid(row=1, column=0, sticky="ew", pady=(0, 12))
        tarjeta.grid_columnconfigure(0, weight=1)
        self.panel_operacion = tarjeta

        ctk.CTkFrame(
            tarjeta, height=4, corner_radius=2, fg_color="#1f6aa5"
        ).grid(row=0, column=0, sticky="ew", padx=20, pady=(16, 8))

        ctk.CTkLabel(
            tarjeta, text="🧮  Resultado de la operación",
            font=ctk.CTkFont(size=18, weight="bold"), text_color="#1f6aa5"
        ).grid(row=1, column=0, sticky="w", padx=20, pady=(0, 4))

        self.label_resultado_operacion = ctk.CTkLabel(
            tarjeta, text="—",
            font=ctk.CTkFont(size=32, weight="bold"),
            text_color=("#1f6aa5", "#4da3e0"), anchor="w", justify="left", wraplength=700
        )
        self.label_resultado_operacion.grid(row=2, column=0, sticky="w", padx=20, pady=(2, 14))

        ctk.CTkFrame(tarjeta, height=1, fg_color=("gray80", "gray25")).grid(
            row=3, column=0, sticky="ew", padx=20, pady=(0, 10)
        )

        ctk.CTkLabel(
            tarjeta, text="Explicación detallada generada por IA",
            font=ctk.CTkFont(size=14, weight="bold")
        ).grid(row=4, column=0, sticky="w", padx=20, pady=(0, 6))

        self.texto_explicacion_operacion = ctk.CTkTextbox(
            tarjeta, height=160, wrap="word", font=ctk.CTkFont(size=13), corner_radius=10
        )
        self.texto_explicacion_operacion.grid(row=5, column=0, sticky="ew", padx=20, pady=(0, 10))
        self.texto_explicacion_operacion.configure(state="disabled")

        self.label_meta_operacion = ctk.CTkLabel(
            tarjeta, text="", font=ctk.CTkFont(size=11), text_color="gray"
        )
        self.label_meta_operacion.grid(row=6, column=0, sticky="w", padx=20, pady=(0, 12))

        fila_acciones = ctk.CTkFrame(tarjeta, fg_color="transparent")
        fila_acciones.grid(row=7, column=0, sticky="w", padx=20, pady=(0, 18))

        ctk.CTkButton(
            fila_acciones, text="📋 Copiar resultado", width=160, height=38, corner_radius=10,
            fg_color="#1f6aa5", hover_color="#185280",
            command=self._copiar_resultado_operacion
        ).pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            fila_acciones, text="📋 Copiar explicación", width=170, height=38, corner_radius=10,
            fg_color="#1f6aa5", hover_color="#185280",
            command=self._copiar_explicacion_operacion
        ).pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            fila_acciones, text="💾 Guardar en historial", width=180, height=38, corner_radius=10,
            fg_color="transparent", border_width=1, border_color="#1f6aa5",
            text_color=("#1f6aa5", "#4da3e0"), hover_color=("gray85", "gray25"),
            command=self._confirmar_guardado_operacion
        ).pack(side="left")

        tarjeta.grid_remove()

    # ------------------------------------------------------------------
    # Ciclo de vida
    # ------------------------------------------------------------------
    def al_mostrar(self):
        nombre = self.app.usuario_actual or "usuario"
        self.label_bienvenida.configure(text=f"Hola, {nombre} 👋")
        self.label_usuario_encabezado.configure(text=nombre)
        self.avatar.configure(text=nombre[:1].upper() if nombre else "?")
        self.label_estado.configure(text="")

    # ------------------------------------------------------------------
    # Acciones de los botones principales
    # ------------------------------------------------------------------
    def _click_resolver(self):
        texto = self.entrada_funcion.get().strip()
        if not texto:
            self.label_estado.configure(text="⚠️ Escribe una función o una instrucción.", text_color="red")
            return

        if not _es_funcion_matematica(texto):
            self._set_estado_botones("disabled")
            self.label_estado.configure(text="🧮 Resolviendo la operación con IA...", text_color="gray")
            hilo = threading.Thread(target=self._hilo_resolver_operacion, args=(texto,), daemon=True)
            hilo.start()
            return

        self._set_estado_botones("disabled")
        self.label_estado.configure(text="🧠 Interpretando tu instrucción con IA...", text_color="gray")
        hilo = threading.Thread(target=self._hilo_resolver, args=(texto,), daemon=True)
        hilo.start()

    def _hilo_resolver(self, texto):
        usuario = self.app.usuario_actual
        exito, funcion, operacion, analisis, error = ProblemaController.interpretar_y_analizar(usuario, texto)
        self.after(0, self._procesar_resultado, exito, funcion, operacion, analisis, error)

    def _click_graficar(self):
        texto = self.entrada_funcion.get().strip()
        if not texto:
            self.label_estado.configure(text="⚠️ Escribe una función para graficar.", text_color="red")
            return

        self._set_estado_botones("disabled")
        self.label_estado.configure(text="📈 Calculando y graficando la función...", text_color="gray")
        hilo = threading.Thread(target=self._hilo_graficar, args=(texto,), daemon=True)
        hilo.start()

    def _hilo_graficar(self, texto):
        usuario = self.app.usuario_actual
        exito, analisis, error = ProblemaController.analizar_funcion_directa(usuario, texto)
        self.after(0, self._procesar_resultado, exito, texto, "graficar", analisis, error)

    def _hilo_resolver_operacion(self, texto):
        usuario = self.app.usuario_actual
        inicio = time.time()
        exito, procedimiento, resultado, error = ProblemaController.resolver_y_guardar(usuario, texto)
        tiempo_transcurrido = time.time() - inicio
        self.after(0, self._procesar_resultado_operacion, exito, resultado, procedimiento, tiempo_transcurrido, error)

    def _procesar_resultado_operacion(self, exito, resultado, explicacion, tiempo, error):
        self._set_estado_botones("normal")

        if not exito:
            self.label_estado.configure(text=f"❌ {error}", text_color="red")
            return

        self.label_estado.configure(
            text="✅ Operación resuelta (guardada en el historial)", text_color="green"
        )

        self._mostrar_modo_operacion()
        self.label_resultado_operacion.configure(text=resultado.strip() or "—")

        self.texto_explicacion_operacion.configure(state="normal")
        self.texto_explicacion_operacion.delete("1.0", "end")
        self.texto_explicacion_operacion.insert("1.0", explicacion.strip())
        self.texto_explicacion_operacion.configure(state="disabled")

        self.label_meta_operacion.configure(
            text=f"⏱ Tiempo de respuesta: {tiempo:.2f} s   •   🤖 Modelo: Groq (IA)"
        )
        self._animar_aparicion_operacion()

    def _copiar_resultado_operacion(self):
        self.clipboard_clear()
        self.clipboard_append(self.label_resultado_operacion.cget("text"))
        self.label_estado.configure(text="📋 Resultado copiado al portapapeles.", text_color="green")

    def _copiar_explicacion_operacion(self):
        self.clipboard_clear()
        self.clipboard_append(self.texto_explicacion_operacion.get("1.0", "end").strip())
        self.label_estado.configure(text="📋 Explicación copiada al portapapeles.", text_color="green")

    def _confirmar_guardado_operacion(self):
        self.label_estado.configure(text="✅ Ya está guardado en tu historial.", text_color="green")

    def _animar_aparicion_operacion(self, paso=0):
        colores = ["#1f6aa5", ("gray80", "gray25")]
        if paso >= 4:
            return
        self.after(110, lambda: self._animar_aparicion_operacion(paso + 1))

    # --- Cambio de modo: función/gráfica <-> operación sin variable ---
    def _mostrar_modo_funcion(self):
        self.panel_operacion.grid_remove()
        self.panel_grafica.grid()
        self.panel_info.grid()
        self.panel_tabla_preview.grid()
        self.panel_explicacion.grid()

    def _mostrar_modo_operacion(self):
        self.panel_grafica.grid_remove()
        self.panel_info.grid_remove()
        self.panel_tabla_preview.grid_remove()
        self.panel_explicacion.grid_remove()
        self.panel_operacion.grid()

    def _procesar_resultado(self, exito, funcion, operacion, analisis, error):
        self._set_estado_botones("normal")

        if not exito:
            self.label_estado.configure(text=f"❌ {error}", text_color="red")
            return

        self._mostrar_modo_funcion()

        self._ultima_funcion = funcion
        self._ultimo_analisis = analisis
        self.label_estado.configure(
            text=f"✅ Función interpretada: f(x) = {funcion}  (guardada en el historial)",
            text_color="green"
        )

        self._actualizar_tarjetas_info(analisis)
        self._actualizar_tabla_y_preview(analisis)
        self._graficar(analisis, funcion)

        if operacion == "explicar":
            self._click_explicar()

    def _click_explicar(self):
        if not self._ultima_funcion or not self._ultimo_analisis:
            self.label_estado.configure(
                text="⚠️ Primero pulsa 'Resolver' o 'Graficar' con una función.", text_color="red"
            )
            return

        self._set_estado_botones("disabled")
        self.label_estado.configure(text="🗣️ Generando explicación con IA...", text_color="gray")
        hilo = threading.Thread(target=self._hilo_explicar, daemon=True)
        hilo.start()

    def _hilo_explicar(self):
        exito, explicacion, error = ProblemaController.explicar_funcion(
            self._ultima_funcion, self._ultimo_analisis
        )
        self.after(0, self._mostrar_explicacion, exito, explicacion, error)

    def _mostrar_explicacion(self, exito, explicacion, error):
        self._set_estado_botones("normal")

        if not exito:
            self.label_estado.configure(text=f"❌ {error}", text_color="red")
            return

        self.label_estado.configure(text="✅ Explicación generada.", text_color="green")
        self.texto_explicacion.configure(state="normal")
        self.texto_explicacion.delete("1.0", "end")
        self.texto_explicacion.insert("1.0", explicacion)
        self.texto_explicacion.configure(state="disabled")

    def _click_limpiar(self):
        self._mostrar_modo_funcion()
        self.entrada_funcion.delete(0, "end")
        self.label_estado.configure(text="")
        self._ultima_funcion = ""
        self._ultimo_analisis = {}
        self._lineas_datos = []

        for etiqueta in self.etiquetas_info.values():
            etiqueta.configure(text="—")

        for caja in (self.texto_tabla, self.texto_preview, self.texto_explicacion):
            caja.configure(state="normal")
            caja.delete("1.0", "end")
            caja.configure(state="disabled")

        if _GRAFICOS_DISPONIBLE:
            self.ax.clear()
            self._aplicar_estilo_grafica_vacia()
            self.lienzo.draw()

    def _set_estado_botones(self, estado):
        for boton in (self.boton_resolver, self.boton_graficar, self.boton_explicar):
            boton.configure(state=estado)

    # ------------------------------------------------------------------
    # Actualización de tarjetas informativas / tabla / vista previa
    # ------------------------------------------------------------------
    def _actualizar_tarjetas_info(self, analisis):
        for clave, etiqueta in self.etiquetas_info.items():
            valor = analisis.get(clave, "—")
            if isinstance(valor, list):
                valor = ", ".join(str(v) for v in valor)
            etiqueta.configure(text=str(valor) if valor not in (None, "") else "—")

    def _actualizar_tabla_y_preview(self, analisis):
        filas = analisis.get("tabla_valores", [])
        texto_tabla = f"{'x':>6} | {'f(x)':>10}\n" + ("-" * 20) + "\n"
        for x_valor, y_valor in filas:
            texto_tabla += f"{x_valor:>6} | {y_valor:>10}\n"

        self.texto_tabla.configure(state="normal")
        self.texto_tabla.delete("1.0", "end")
        self.texto_tabla.insert("1.0", texto_tabla if filas else "Sin datos.")
        self.texto_tabla.configure(state="disabled")

        self.texto_preview.configure(state="normal")
        self.texto_preview.delete("1.0", "end")
        self.texto_preview.insert("1.0", analisis.get("funcion_pretty", ""))
        self.texto_preview.configure(state="disabled")

    # ------------------------------------------------------------------
    # Gráfica: dibujo, colores, ejes, cuadrícula, exportar
    # ------------------------------------------------------------------
    def _aplicar_estilo_grafica_vacia(self):
        self.ax.clear()
        self.ax.grid(self._mostrar_cuadricula, alpha=0.3)
        self.ax.set_xlabel("x")
        self.ax.set_ylabel("f(x)")
        self.ax.text(
            0.5, 0.5, "Resuelve o grafica una función para verla aquí",
            transform=self.ax.transAxes, ha="center", va="center", color="gray", fontsize=10
        )

    def _graficar(self, analisis, funcion_texto):
        if not _GRAFICOS_DISPONIBLE:
            return

        datos = analisis.get("datos_grafica", {})
        xs, ys = datos.get("x", []), datos.get("y", [])
        if not xs:
            return

        if not self._mantener_graficas:
            self._lineas_datos = []

        self._lineas_datos.append({
            "funcion": funcion_texto, "x": xs, "y": ys, "color": self._color_actual
        })
        self._redibujar()

        self._indice_color = (self._indice_color + 1) % len(_COLORES_GRAFICA)
        self._color_actual = _COLORES_GRAFICA[self._indice_color]

    def _redibujar(self):
        if not _GRAFICOS_DISPONIBLE:
            return

        self.ax.clear()
        for linea in self._lineas_datos:
            self.ax.plot(
                linea["x"], linea["y"], color=linea["color"], linewidth=2.2,
                label=f"f(x) = {linea['funcion']}"
            )

        self.ax.grid(self._mostrar_cuadricula, alpha=0.3)
        if self._mostrar_ejes:
            self.ax.axhline(0, color="gray", linewidth=1)
            self.ax.axvline(0, color="gray", linewidth=1)
        if len(self._lineas_datos) > 1:
            self.ax.legend(loc="best", fontsize=8)
        if not self._lineas_datos:
            self._aplicar_estilo_grafica_vacia()

        self.ax.set_xlabel("x")
        self.ax.set_ylabel("f(x)")
        self.figura.tight_layout()
        self.lienzo.draw()

    def _cambiar_color(self):
        if not _GRAFICOS_DISPONIBLE:
            return
        color_elegido = colorchooser.askcolor(color=self._color_actual, title="Elegir color de la gráfica")
        if color_elegido and color_elegido[1]:
            self._color_actual = color_elegido[1]
            if self._lineas_datos:
                self._lineas_datos[-1]["color"] = self._color_actual
                self._redibujar()

    def _alternar_ejes(self):
        if not _GRAFICOS_DISPONIBLE:
            return
        self._mostrar_ejes = not self._mostrar_ejes
        self._redibujar()

    def _alternar_cuadricula(self):
        if not _GRAFICOS_DISPONIBLE:
            return
        self._mostrar_cuadricula = not self._mostrar_cuadricula
        self._redibujar()

    def _alternar_mantener(self):
        self._mantener_graficas = bool(self.switch_mantener.get())

    def _exportar_imagen(self):
        if not _GRAFICOS_DISPONIBLE:
            return
        ruta = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("Imagen PNG", "*.png"), ("Todos los archivos", "*.*")],
            title="Exportar gráfica como imagen"
        )
        if not ruta:
            return
        try:
            self.figura.savefig(ruta, dpi=150, bbox_inches="tight")
            self.label_estado.configure(text=f"🖼️ Imagen guardada en: {ruta}", text_color="green")
        except Exception as error:
            self.label_estado.configure(text=f"❌ No se pudo exportar la imagen: {error}", text_color="red")

    def _guardar_pdf(self):
        if not _GRAFICOS_DISPONIBLE:
            return
        ruta = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("Documento PDF", "*.pdf"), ("Todos los archivos", "*.*")],
            title="Guardar gráfica como PDF"
        )
        if not ruta:
            return
        try:
            self.figura.savefig(ruta, format="pdf", bbox_inches="tight")
            self.label_estado.configure(text=f"📄 PDF guardado en: {ruta}", text_color="green")
        except Exception as error:
            self.label_estado.configure(text=f"❌ No se pudo guardar el PDF: {error}", text_color="red")

    # ------------------------------------------------------------------
    # Interacción de la gráfica: Paneo, Zoom con rueda y herramientas rápidas
    # ------------------------------------------------------------------
    def _guardar_estado_zoom(self):
        if _GRAFICOS_DISPONIBLE and hasattr(self, "ax"):
            if not hasattr(self, "_historial_zoom"):
                self._historial_zoom = []
            if len(self._historial_zoom) >= 30:
                self._historial_zoom.pop(0)
            self._historial_zoom.append((self.ax.get_xlim(), self.ax.get_ylim()))

    def _zoom_mas(self):
        if not _GRAFICOS_DISPONIBLE:
            return
        self._guardar_estado_zoom()
        self._aplicar_factor_zoom(0.8)

    def _zoom_menos(self):
        if not _GRAFICOS_DISPONIBLE:
            return
        self._guardar_estado_zoom()
        self._aplicar_factor_zoom(1.25)

    def _aplicar_factor_zoom(self, factor):
        x_min, x_max = self.ax.get_xlim()
        y_min, y_max = self.ax.get_ylim()
        cx, cy = (x_min + x_max) / 2, (y_min + y_max) / 2
        nuevo_ancho_x = (x_max - x_min) * factor / 2
        nuevo_ancho_y = (y_max - y_min) * factor / 2
        self.ax.set_xlim(cx - nuevo_ancho_x, cx + nuevo_ancho_x)
        self.ax.set_ylim(cy - nuevo_ancho_y, cy + nuevo_ancho_y)
        self.lienzo.draw_idle()

    def _ajustar_vista(self):
        if not _GRAFICOS_DISPONIBLE:
            return
        self._guardar_estado_zoom()
        self.ax.relim()
        self.ax.autoscale()
        self.lienzo.draw_idle()

    def _deshacer_zoom(self):
        if not _GRAFICOS_DISPONIBLE or not getattr(self, "_historial_zoom", []):
            return
        xlim, ylim = self._historial_zoom.pop()
        self.ax.set_xlim(xlim)
        self.ax.set_ylim(ylim)
        self.lienzo.draw_idle()

    def _bloquear_scroll_pagina(self, event):
        """Corta la propagación del scroll del mouse sobre la gráfica para
        que el CTkScrollableFrame del panel derecho no desplace toda la
        página al mismo tiempo que se hace zoom con la rueda."""
        return "break"

    def _on_scroll(self, event):
        """Zoom centrado exactamente en la posición del cursor (scroll_event)."""
        if not _GRAFICOS_DISPONIBLE or event.inaxes != self.ax:
            return
        if event.xdata is None or event.ydata is None:
            return

        self._guardar_estado_zoom()
        base_scale = 1.25
        if event.button == "up" or (hasattr(event, "step") and event.step > 0):
            scale_factor = 1.0 / base_scale
        elif event.button == "down" or (hasattr(event, "step") and event.step < 0):
            scale_factor = base_scale
        else:
            return

        cur_xlim = self.ax.get_xlim()
        cur_ylim = self.ax.get_ylim()
        xdata = event.xdata
        ydata = event.ydata

        new_xmin = xdata - (xdata - cur_xlim[0]) * scale_factor
        new_xmax = xdata + (cur_xlim[1] - xdata) * scale_factor
        new_ymin = ydata - (ydata - cur_ylim[0]) * scale_factor
        new_ymax = ydata + (cur_ylim[1] - ydata) * scale_factor

        self.ax.set_xlim(new_xmin, new_xmax)
        self.ax.set_ylim(new_ymin, new_ymax)
        self.lienzo.draw_idle()

    def _on_press(self, event):
        """Inicio de paneo arrastrando con el mouse (button_press_event)."""
        if not _GRAFICOS_DISPONIBLE or event.inaxes != self.ax:
            return
        if event.button in (1, 2, 3):
            self._pan_active = True
            self._pan_x0 = event.x
            self._pan_y0 = event.y
            self._pan_xlim0 = self.ax.get_xlim()
            self._pan_ylim0 = self.ax.get_ylim()
            self._guardar_estado_zoom()

    def _on_motion(self, event):
        """Movimiento de paneo continuo por arrastre (motion_notify_event)."""
        if not _GRAFICOS_DISPONIBLE or not getattr(self, "_pan_active", False):
            return
        if self._pan_x0 is None or self._pan_y0 is None:
            return

        dx_pixels = event.x - self._pan_x0
        dy_pixels = event.y - self._pan_y0

        bbox = self.ax.bbox
        if bbox.width == 0 or bbox.height == 0:
            return

        dx_data = dx_pixels * (self._pan_xlim0[1] - self._pan_xlim0[0]) / bbox.width
        dy_data = dy_pixels * (self._pan_ylim0[1] - self._pan_ylim0[0]) / bbox.height

        self.ax.set_xlim(self._pan_xlim0[0] - dx_data, self._pan_xlim0[1] - dx_data)
        self.ax.set_ylim(self._pan_ylim0[0] - dy_data, self._pan_ylim0[1] - dy_data)
        self.lienzo.draw_idle()

    def _on_release(self, event):
        """Fin de paneo (button_release_event)."""
        self._pan_active = False
        self._pan_x0 = None
        self._pan_y0 = None
