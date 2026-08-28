"""
pantalla_menu.py
Dashboard principal (Paso 7), visible después del login.

Rediseño visual: esta pantalla ahora se ve y funciona como el Dashboard
de referencia (sidebar azul con navegación + tarjetas de resumen y
acceso rápido). Se conserva el 100% del patrón de navegación original
(mismas pantallas, mismos comandos self.app.mostrar_pantalla / 
cerrar_sesion / _cerrar_aplicacion) y NO se toca pantalla_resolver.py:
el botón "Resolver problema" del sidebar sigue llevando al simulador
completo (con IA, varias gráficas, exportar imagen/PDF, etc.).

Lo nuevo aquí es un mini-simulador de "acceso rápido" (Graficar función
+ tarjetas de Información clave / Raíces / Extremos / Tabla de valores
/ Vista previa 3D) para que el usuario vea resultados sin salir del
Dashboard. Usa los mismos servicios ya existentes y probados
(ProblemaController -> MatematicaService), así que el cálculo
matemático es el mismo que en el simulador completo.
"""

import re
import threading
import customtkinter as ctk
from utils.config import APP_VERSION
from controllers.problema_controller import ProblemaController

# Igual que en pantalla_resolver.py: los gráficos son opcionales en
# tiempo de import, para no tumbar la app si falta 'pip install -r
# requirements.txt'.
try:
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    _GRAFICOS_DISPONIBLE = True
    _ERROR_IMPORTACION_GRAFICOS = ""
except ImportError as _err:
    _GRAFICOS_DISPONIBLE = False
    _ERROR_IMPORTACION_GRAFICOS = str(_err)

try:
    import numpy as np
    from mpl_toolkits.mplot3d import Axes3D  # noqa: F401  (registra la proyección '3d')
    _VISTA_3D_DISPONIBLE = _GRAFICOS_DISPONIBLE
except ImportError:
    _VISTA_3D_DISPONIBLE = False

try:
    from services.matematica_service import MatematicaService, X as _X_SIMBOLO
    import sympy as sp
    _MATEMATICA_DISPONIBLE = True
except ImportError:
    _MATEMATICA_DISPONIBLE = False


# (fondo tarjeta, color de acento superior) para cada tarjeta de resumen
_ACENTOS_TARJETAS = {
    "info": "#1f6aa5",
    "raices": "#2fa572",
    "extremos": "#e6590c",
    "tabla": "#845ef7",
    "preview3d": "#12b886",
}

# Este Dashboard es SOLO para funciones (usa MatematicaService/SymPy).
# Para operaciones sin variable ("2+3", "log(100)", etc.) el usuario
# debe ir a "Resolver problema" (pantalla_resolver.py), que sí tiene el
# camino con IA para ese caso. Este patrón detecta si el texto contiene
# la variable "x" como token independiente (evita falsos positivos como
# "exp(2)", que no es una función pese a tener una "x" en el nombre).
_PATRON_VARIABLE_X = re.compile(r'(?<![a-zA-Z])x(?![a-zA-Z])')


def _es_funcion_matematica(texto):
    return bool(_PATRON_VARIABLE_X.search(texto or ""))


class PantallaMenu(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app

        # --- Estado interno del Dashboard ---
        self._analisis_actual = {}
        self._funcion_actual = ""
        self._historial_zoom = []  # pila de (xlim, ylim) para "Deshacer"
        self._angulo_3d = 35
        self._pan_active = False
        self._pan_x0 = None
        self._pan_y0 = None
        self._pan_xlim0 = None
        self._pan_ylim0 = None

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self._crear_sidebar()
        self._crear_header()
        self._crear_contenido()

    # ------------------------------------------------------------------
    # Sidebar (columna izquierda, fija) — misma navegación de siempre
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
            ("🏠  Dashboard / Menú", None, True),
            ("📝  Resolver problema", lambda: self.app.mostrar_pantalla("PantallaResolver"), False),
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
    # Encabezado: título Dashboard + modo oscuro/claro + avatar
    # ------------------------------------------------------------------
    def _crear_header(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=1, sticky="ew", padx=24, pady=(20, 4))
        header.grid_columnconfigure(0, weight=1)

        bloque_titulo = ctk.CTkFrame(header, fg_color="transparent")
        bloque_titulo.grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(
            bloque_titulo, text="Representación de Funciones", font=ctk.CTkFont(size=26, weight="bold"),
            text_color=("#1f6aa5", "#4da3e0")
        ).pack(anchor="w")
        ctk.CTkLabel(
            bloque_titulo, text="Resumen general y acceso rápido",
            font=ctk.CTkFont(size=13), text_color="gray"
        ).pack(anchor="w")

        bloque_acciones = ctk.CTkFrame(header, fg_color="transparent")
        bloque_acciones.grid(row=0, column=1, sticky="e")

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
        modo_actual = ctk.get_appearance_mode()  # "Light" o "Dark"
        nuevo_modo = "Dark" if modo_actual == "Light" else "Light"
        ctk.set_appearance_mode(nuevo_modo)
        self.boton_tema.configure(text="☀️" if nuevo_modo == "Dark" else "🌙")

    # ------------------------------------------------------------------
    # Contenido (columna derecha, desplazable)
    # ------------------------------------------------------------------
    def _crear_contenido(self):
        self.contenido = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.contenido.grid(row=1, column=1, sticky="nsew", padx=16, pady=(4, 14))
        self.contenido.grid_columnconfigure(0, weight=0, minsize=360)
        self.contenido.grid_columnconfigure(1, weight=1)

        self._crear_tarjeta_resolver()
        self._crear_tarjeta_herramientas()
        self._crear_tarjeta_grafica()
        self._crear_tarjetas_resumen()

    # --- Tarjeta: Resolver problema (columna izquierda) ---
    def _crear_tarjeta_resolver(self):
        tarjeta = ctk.CTkFrame(self.contenido, corner_radius=14)
        tarjeta.grid(row=0, column=0, sticky="new", padx=(0, 10), pady=(0, 12))
        tarjeta.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            tarjeta, text="Resolver problema", font=ctk.CTkFont(size=17, weight="bold")
        ).grid(row=0, column=0, sticky="w", padx=18, pady=(16, 0))
        ctk.CTkLabel(
            tarjeta, text="Ingresa la función matemática",
            font=ctk.CTkFont(size=12), text_color="gray"
        ).grid(row=1, column=0, sticky="w", padx=18, pady=(0, 10))

        self.entrada_funcion = ctk.CTkEntry(
            tarjeta, placeholder_text="f(x) = x^3 - 3x + 2",
            height=52, font=ctk.CTkFont(family="Cambria", size=18)
        )
        self.entrada_funcion.grid(row=2, column=0, sticky="ew", padx=18, pady=(0, 8))
        self.entrada_funcion.bind("<Return>", lambda _evento: self._click_graficar())

        ctk.CTkLabel(
            tarjeta, text="Ejemplos: x^2 + 2x - 1, sin(x), e^x, ln(x), sqrt(x)",
            font=ctk.CTkFont(size=11), text_color="gray", anchor="w", justify="left", wraplength=310
        ).grid(row=3, column=0, sticky="w", padx=18, pady=(0, 14))

        self.boton_graficar_rapido = ctk.CTkButton(
            tarjeta, text="📈  Graficar función", height=40, font=ctk.CTkFont(size=14, weight="bold"),
            command=self._click_graficar
        )
        self.boton_graficar_rapido.grid(row=4, column=0, sticky="ew", padx=18, pady=(0, 8))

        self.label_estado = ctk.CTkLabel(
            tarjeta, text="", text_color="gray", anchor="w", justify="left", wraplength=310
        )
        self.label_estado.grid(row=5, column=0, sticky="w", padx=18, pady=(0, 16))

    # --- Tarjeta: Herramientas rápidas (debajo de la anterior) ---
    def _crear_tarjeta_herramientas(self):
        tarjeta = ctk.CTkFrame(self.contenido, corner_radius=14)
        tarjeta.grid(row=1, column=0, sticky="new", padx=(0, 10), pady=(0, 12))

        ctk.CTkLabel(
            tarjeta, text="Herramientas rápidas", font=ctk.CTkFont(size=15, weight="bold")
        ).pack(anchor="w", padx=18, pady=(14, 10))

        fila = ctk.CTkFrame(tarjeta, fg_color="transparent")
        fila.pack(padx=18, pady=(0, 18))

        herramientas = [
            ("🔍+", "Zoom +", self._zoom_mas),
            ("🔍-", "Zoom -", self._zoom_menos),
            ("⛶", "Ajustar", self._ajustar_vista),
            ("↩", "Deshacer", self._deshacer_zoom),
            ("🗑️", "Limpiar", self._click_limpiar),
        ]
        for icono, etiqueta, accion in herramientas:
            columna = ctk.CTkFrame(fila, fg_color="transparent")
            columna.pack(side="left", padx=6)
            ctk.CTkButton(
                columna, text=icono, width=46, height=40, corner_radius=10, command=accion
            ).pack()
            ctk.CTkLabel(columna, text=etiqueta, font=ctk.CTkFont(size=10), text_color="gray").pack(pady=(4, 0))

    # --- Tarjeta: Gráfica de la función (columna derecha, más grande) ---
    def _crear_tarjeta_grafica(self):
        tarjeta = ctk.CTkFrame(self.contenido, corner_radius=14)
        tarjeta.grid(row=0, column=1, rowspan=2, sticky="nsew", padx=(10, 0), pady=(0, 12))
        tarjeta.grid_columnconfigure(0, weight=1)
        tarjeta.grid_rowconfigure(1, weight=1)

        encabezado = ctk.CTkFrame(tarjeta, fg_color="transparent")
        encabezado.grid(row=0, column=0, sticky="ew", padx=18, pady=(14, 6))
        encabezado.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(
            encabezado, text="Gráfica de la función", font=ctk.CTkFont(size=16, weight="bold")
        ).grid(row=0, column=0, sticky="w")

        self.check_fx = ctk.CTkCheckBox(encabezado, text="f(x)", width=20, command=self._redibujar)
        self.check_fx.select()
        self.check_fx.grid(row=0, column=1, padx=(6, 12))

        self.check_ejes = ctk.CTkCheckBox(encabezado, text="Ejes", width=20, command=self._redibujar)
        self.check_ejes.select()
        self.check_ejes.grid(row=0, column=2)

        if not _GRAFICOS_DISPONIBLE:
            ctk.CTkLabel(
                tarjeta,
                text=(
                    "⚠️ Falta instalar los paquetes de gráficas.\n"
                    "Ejecuta: pip install -r requirements.txt\n"
                    f"(detalle: {_ERROR_IMPORTACION_GRAFICOS})"
                ),
                text_color="red", justify="center"
            ).grid(row=1, column=0, pady=30, padx=18)
            return

        self.figura = Figure(figsize=(6.2, 4.6), dpi=100)
        self.ax = self.figura.add_subplot(111)
        self._aplicar_estilo_grafica_vacia()

        contenedor_lienzo = ctk.CTkFrame(tarjeta, fg_color="transparent")
        contenedor_lienzo.grid(row=1, column=0, sticky="nsew", padx=12, pady=(0, 14))
        contenedor_lienzo.grid_columnconfigure(0, weight=1)
        contenedor_lienzo.grid_rowconfigure(0, weight=1)

        self.lienzo = FigureCanvasTkAgg(self.figura, master=contenedor_lienzo)
        self.lienzo.get_tk_widget().grid(row=0, column=0, sticky="nsew")

        # Conectar eventos interactivos nativos de matplotlib para paneo y zoom por mouse
        self.lienzo.mpl_connect("scroll_event", self._on_scroll)
        self.lienzo.mpl_connect("button_press_event", self._on_press)
        self.lienzo.mpl_connect("motion_notify_event", self._on_motion)
        self.lienzo.mpl_connect("button_release_event", self._on_release)

    # --- Tarjetas de resumen (fila inferior, todo el ancho) ---
    def _crear_tarjetas_resumen(self):
        contenedor = ctk.CTkFrame(self.contenido, fg_color="transparent")
        contenedor.grid(row=2, column=0, columnspan=2, sticky="ew")
        for columna in range(5):
            contenedor.grid_columnconfigure(columna, weight=1)

        self.tarjeta_info = self._nueva_tarjeta_resumen(contenedor, 0, "Información clave", "info")
        self.tarjeta_raices = self._nueva_tarjeta_resumen(contenedor, 1, "Raíces (ceros)", "raices")
        self.tarjeta_extremos = self._nueva_tarjeta_resumen(contenedor, 2, "Extremos", "extremos")
        self.tarjeta_tabla = self._nueva_tarjeta_resumen(contenedor, 3, "Tabla de valores", "tabla",
                                                          fuente_mono=True)
        self.tarjeta_preview3d = self._nueva_tarjeta_vista3d(contenedor, 4)

    def _nueva_tarjeta_resumen(self, contenedor, columna, titulo, clave_color, fuente_mono=False):
        tarjeta = ctk.CTkFrame(contenedor, corner_radius=12)
        tarjeta.grid(row=0, column=columna, sticky="nsew", padx=6, pady=6)

        ctk.CTkFrame(
            tarjeta, height=4, corner_radius=2, fg_color=_ACENTOS_TARJETAS[clave_color]
        ).pack(fill="x", padx=10, pady=(10, 8))

        ctk.CTkLabel(
            tarjeta, text=titulo, font=ctk.CTkFont(size=13, weight="bold"),
            text_color=_ACENTOS_TARJETAS[clave_color], anchor="w"
        ).pack(anchor="w", padx=14)

        texto = ctk.CTkTextbox(
            tarjeta, height=150, width=190,
            font=ctk.CTkFont(family="Consolas" if fuente_mono else None, size=12)
        )
        texto.pack(fill="both", expand=True, padx=12, pady=(6, 14))
        texto.configure(state="disabled")
        return texto

    def _nueva_tarjeta_vista3d(self, contenedor, columna):
        tarjeta = ctk.CTkFrame(contenedor, corner_radius=12)
        tarjeta.grid(row=0, column=columna, sticky="nsew", padx=6, pady=6)
        tarjeta.grid_columnconfigure(0, weight=1)

        ctk.CTkFrame(
            tarjeta, height=4, corner_radius=2, fg_color=_ACENTOS_TARJETAS["preview3d"]
        ).grid(row=0, column=0, columnspan=2, sticky="ew", padx=10, pady=(10, 8))

        ctk.CTkLabel(
            tarjeta, text="Vista previa 3D", font=ctk.CTkFont(size=13, weight="bold"),
            text_color=_ACENTOS_TARJETAS["preview3d"], anchor="w"
        ).grid(row=1, column=0, sticky="w", padx=14)

        ctk.CTkButton(
            tarjeta, text="🔄", width=26, height=26, corner_radius=13,
            command=self._refrescar_vista_3d
        ).grid(row=1, column=1, sticky="e", padx=10)

        self.frame_preview3d = ctk.CTkFrame(tarjeta, fg_color="transparent", height=150, width=190)
        self.frame_preview3d.grid(row=2, column=0, columnspan=2, sticky="nsew", padx=12, pady=(6, 14))
        self.frame_preview3d.grid_propagate(False)

        self.figura_3d = None
        self.lienzo_3d = None
        if _VISTA_3D_DISPONIBLE:
            self.figura_3d = Figure(figsize=(2.2, 2.0), dpi=100)
            self.lienzo_3d = FigureCanvasTkAgg(self.figura_3d, master=self.frame_preview3d)
            self.lienzo_3d.get_tk_widget().pack(fill="both", expand=True)
        else:
            ctk.CTkLabel(
                self.frame_preview3d, text="Vista 3D no disponible\n(falta numpy/matplotlib)",
                text_color="gray", font=ctk.CTkFont(size=10), justify="center"
            ).pack(expand=True)
        return tarjeta

    # ------------------------------------------------------------------
    # Ciclo de vida
    # ------------------------------------------------------------------
    def al_mostrar(self):
        nombre = self.app.usuario_actual or "usuario"
        self.label_bienvenida.configure(text=f"Hola, {nombre} 👋")
        self.avatar.configure(text=nombre[:1].upper() if nombre else "?")
        self.label_estado.configure(text="")

    # ------------------------------------------------------------------
    # Botón "Graficar función" (usa el mismo análisis matemático que el
    # simulador completo de pantalla_resolver.py, vía ProblemaController)
    # ------------------------------------------------------------------
    def _click_graficar(self):
        texto = self.entrada_funcion.get().strip()
        if not texto:
            self.label_estado.configure(text="⚠️ Escribe una función.", text_color="red")
            return

        # Este Dashboard es solo para funciones (debe contener la
        # variable x). Las operaciones sin variable se resuelven en
        # "Resolver problema", que tiene el camino con IA para eso.
        if not _es_funcion_matematica(texto):
            self.label_estado.configure(
                text="⚠️ Esto es solo para funciones (debe contener 'x'). "
                     "Para operaciones ve a 'Resolver problema'.",
                text_color="red"
            )
            return

        self.boton_graficar_rapido.configure(state="disabled")
        self.label_estado.configure(text="📈 Calculando y graficando...", text_color="gray")
        hilo = threading.Thread(target=self._hilo_graficar, args=(texto,), daemon=True)
        hilo.start()

    def _hilo_graficar(self, texto):
        usuario = self.app.usuario_actual
        exito, analisis, error = ProblemaController.analizar_funcion_directa(usuario, texto)
        self.after(0, self._procesar_resultado, exito, texto, analisis, error)

    def _procesar_resultado(self, exito, funcion, analisis, error):
        self.boton_graficar_rapido.configure(state="normal")

        if not exito:
            self.label_estado.configure(text=f"❌ {error}", text_color="red")
            return

        self._funcion_actual = funcion
        self._analisis_actual = analisis
        self._historial_zoom = []
        self.label_estado.configure(
            text=f"✅ f(x) = {funcion}  (guardado en el historial)", text_color="green"
        )

        self._actualizar_tarjetas_resumen(analisis)
        self._graficar(analisis, funcion)
        self._refrescar_vista_3d()

    def _click_limpiar(self):
        self.entrada_funcion.delete(0, "end")
        self.label_estado.configure(text="")
        self._funcion_actual = ""
        self._analisis_actual = {}
        self._historial_zoom = []

        for caja in (self.tarjeta_info, self.tarjeta_raices, self.tarjeta_extremos, self.tarjeta_tabla):
            caja.configure(state="normal")
            caja.delete("1.0", "end")
            caja.configure(state="disabled")

        if _GRAFICOS_DISPONIBLE:
            self.ax.clear()
            self._aplicar_estilo_grafica_vacia()
            self.lienzo.draw()
        if _VISTA_3D_DISPONIBLE and self.figura_3d is not None:
            self.figura_3d.clear()
            self.lienzo_3d.draw()

    # ------------------------------------------------------------------
    # Tarjetas de resumen: texto plano derivado del mismo análisis
    # (dominio, rango, raíces, extremos, tabla) que ya calcula
    # MatematicaService en services/matematica_service.py.
    # ------------------------------------------------------------------
    def _actualizar_tarjetas_resumen(self, analisis):
        def _texto(caja, contenido):
            caja.configure(state="normal")
            caja.delete("1.0", "end")
            caja.insert("1.0", contenido)
            caja.configure(state="disabled")

        info = (
            f"Dominio:\n  {analisis.get('dominio', '—')}\n\n"
            f"Rango:\n  {analisis.get('rango', '—')}\n\n"
            f"Intersección eje Y:\n  {analisis.get('interseccion_y', '—')}\n\n"
            f"Creciente en:\n  {analisis.get('crecimiento', '—')}\n\n"
            f"Decreciente en:\n  {analisis.get('decrecimiento', '—')}\n\n"
            f"Concavidad:\n  {analisis.get('concavidad', '—')}"
        )
        _texto(self.tarjeta_info, info)

        raices = analisis.get("raices", ["—"])
        _texto(self.tarjeta_raices, "\n".join(f"• x = {r}" for r in raices))

        maximos = analisis.get("maximos", ["—"])
        minimos = analisis.get("minimos", ["—"])
        extremos = (
            "Máximos relativos:\n" + "\n".join(f"  {m}" for m in maximos) +
            "\n\nMínimos relativos:\n" + "\n".join(f"  {m}" for m in minimos) +
            f"\n\nPuntos críticos:\n  {', '.join(analisis.get('puntos_criticos', ['—']))}\n\n" +
            f"{analisis.get('derivada', '')}\n{analisis.get('integral', '')}"
        )
        _texto(self.tarjeta_extremos, extremos)

        filas = analisis.get("tabla_valores", [])
        texto_tabla = f"{'x':>6} | {'f(x)':>10}\n" + ("-" * 20) + "\n"
        for x_valor, y_valor in filas:
            texto_tabla += f"{x_valor:>6} | {y_valor:>10}\n"
        _texto(self.tarjeta_tabla, texto_tabla if filas else "Sin datos.")

    # ------------------------------------------------------------------
    # Gráfica 2D (checkboxes f(x) / Ejes)
    # ------------------------------------------------------------------
    def _aplicar_estilo_grafica_vacia(self):
        self.ax.clear()
        self.ax.grid(True, alpha=0.3)
        self.ax.set_xlabel("x")
        self.ax.set_ylabel("f(x)")
        self.ax.text(
            0.5, 0.5, "Grafica una función para verla aquí",
            transform=self.ax.transAxes, ha="center", va="center", color="gray", fontsize=10
        )

    def _graficar(self, analisis, funcion_texto):
        if not _GRAFICOS_DISPONIBLE:
            return
        datos = analisis.get("datos_grafica", {})
        self._datos_x = datos.get("x", [])
        self._datos_y = datos.get("y", [])
        self._etiqueta_funcion = funcion_texto
        self._redibujar()

    def _redibujar(self):
        if not _GRAFICOS_DISPONIBLE:
            return
        self.ax.clear()
        if getattr(self, "_datos_x", None) and self.check_fx.get():
            self.ax.plot(
                self._datos_x, self._datos_y, color="#1f6aa5", linewidth=2.2,
                label=f"f(x) = {self._etiqueta_funcion}"
            )
            self.ax.legend(loc="best", fontsize=8)
        else:
            self._aplicar_estilo_grafica_vacia()

        self.ax.grid(True, alpha=0.3)
        if self.check_ejes.get():
            self.ax.axhline(0, color="gray", linewidth=1)
            self.ax.axvline(0, color="gray", linewidth=1)

        self.ax.set_xlabel("x")
        self.ax.set_ylabel("f(x)")
        self.figura.tight_layout()
        self.lienzo.draw()

    # ------------------------------------------------------------------
    # Herramientas rápidas de la gráfica
    # ------------------------------------------------------------------
    def _guardar_estado_zoom(self):
        if _GRAFICOS_DISPONIBLE:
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
        self.lienzo.draw()

    def _ajustar_vista(self):
        if not _GRAFICOS_DISPONIBLE:
            return
        self._guardar_estado_zoom()
        self.ax.relim()
        self.ax.autoscale()
        self.lienzo.draw()

    def _deshacer_zoom(self):
        if not _GRAFICOS_DISPONIBLE or not self._historial_zoom:
            return
        xlim, ylim = self._historial_zoom.pop()
        self.ax.set_xlim(xlim)
        self.ax.set_ylim(ylim)
        self.lienzo.draw()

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

    # ------------------------------------------------------------------
    # Vista previa 3D (decorativa): superficie z = f(x)*cos(y) generada
    # a partir de la misma función analizada, solo para dar una
    # perspectiva visual adicional en el Dashboard.
    # ------------------------------------------------------------------
    def _refrescar_vista_3d(self):
        if not (_VISTA_3D_DISPONIBLE and _MATEMATICA_DISPONIBLE and self._funcion_actual):
            return
        try:
            exito, expresion, _error = MatematicaService.parsear_funcion(self._funcion_actual)
            if not exito:
                return
            f_num = sp.lambdify(_X_SIMBOLO, expresion, modules=["numpy"])

            malla_x = np.linspace(-5, 5, 40)
            malla_y = np.linspace(-5, 5, 40)
            X_grid, Y_grid = np.meshgrid(malla_x, malla_y)
            with np.errstate(all="ignore"):
                Z_grid = np.nan_to_num(f_num(X_grid) * np.cos(Y_grid), nan=0.0, posinf=0.0, neginf=0.0)

            self.figura_3d.clear()
            ejes_3d = self.figura_3d.add_subplot(111, projection="3d")
            ejes_3d.plot_surface(X_grid, Y_grid, Z_grid, cmap="rainbow", linewidth=0, antialiased=True)
            ejes_3d.set_xticklabels([])
            ejes_3d.set_yticklabels([])
            ejes_3d.set_zticklabels([])
            self._angulo_3d = (self._angulo_3d + 15) % 360
            ejes_3d.view_init(elev=28, azim=self._angulo_3d)
            self.figura_3d.tight_layout(pad=0)
            self.lienzo_3d.draw()
        except Exception:
            # La vista 3D es decorativa: si algo falla, simplemente no
            # se actualiza, sin afectar el resto del Dashboard.
            pass