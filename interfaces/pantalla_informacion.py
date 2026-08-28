"""
pantalla_informacion.py
Pantalla informativa sobre el sistema, fundamentos matemáticos, fórmulas utilizadas,
guía de entradas válidas por módulo, interpretación de resultados y arquitectura técnica.
"""

import customtkinter as ctk
from utils.config import APP_NAME, APP_VERSION


class PantallaInformacion(ctk.CTkFrame):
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
            ("ℹ️  Información", None, True),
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
            bloque_titulo, text="ℹ️  Información y Guía del Sistema",
            font=ctk.CTkFont(size=26, weight="bold"),
            text_color=("#1f6aa5", "#4da3e0")
        ).pack(anchor="w")

        ctk.CTkLabel(
            bloque_titulo, text="Fundamentos matemáticos, sintaxis de entrada, interpretación de métricas y arquitectura",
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
    # Contenido principal estructurado en tarjetas informativas
    # ------------------------------------------------------------------
    def _crear_contenido(self):
        contenido = ctk.CTkScrollableFrame(self, fg_color="transparent")
        contenido.grid(row=1, column=1, sticky="nsew", padx=16, pady=(4, 14))

        # ==============================================================
        # TARJETA 1: Descripción General y Propósito del Proyecto
        # ==============================================================
        tarjeta_general = ctk.CTkFrame(contenido, corner_radius=14)
        tarjeta_general.pack(fill="x", pady=(0, 14))

        ctk.CTkFrame(
            tarjeta_general, height=4, corner_radius=2, fg_color="#1f6aa5"
        ).pack(fill="x", padx=16, pady=(14, 8))

        ctk.CTkLabel(
            tarjeta_general, text=f"🧮  {APP_NAME} — Propósito del Sistema",
            font=ctk.CTkFont(size=17, weight="bold"), text_color=("#1f6aa5", "#4da3e0")
        ).pack(anchor="w", padx=18, pady=(0, 2))

        ctk.CTkLabel(
            tarjeta_general,
            text=f"Versión {APP_VERSION}  •  Sistema Integral de Simulación, Cálculo Simbólico y Razonamiento con IA",
            font=ctk.CTkFont(size=12), text_color="gray"
        ).pack(anchor="w", padx=18, pady=(0, 10))

        texto_general = (
            "El Software Matemático Inteligente es una plataforma de escritorio de alto rendimiento orientada al "
            "aprendizaje interactivo, el análisis riguroso y la resolución asistida de funciones y operaciones matemáticas.\n\n"
            "Combina un motor analítico de cálculo simbólico y numérico exacto (SymPy y NumPy) con modelos avanzados de "
            "Inteligencia Artificial generativa y visión computacional (Groq - Llama 3 Multimodal y OpenCV), permitiendo "
            "desglosar problemas paso a paso, generar representaciones gráficas interactivas bidimensionales/tridimensionales "
            "y digitalizar ejercicios manuscritos en tiempo real."
        )
        ctk.CTkLabel(
            tarjeta_general, text=texto_general, font=ctk.CTkFont(size=13),
            wraplength=840, justify="left"
        ).pack(anchor="w", padx=18, pady=(0, 14))

        # Subsección SENA
        caja_sena = ctk.CTkFrame(tarjeta_general, corner_radius=10, fg_color=("gray90", "gray18"))
        caja_sena.pack(fill="x", padx=18, pady=(0, 16))

        detalles_sena = (
            "🎓  Programa Académico: Análisis y Desarrollo de Software (ADSO)\n"
            "📌  Ficha de Caracterización: 3312744  |  Entidad: Servicio Nacional de Aprendizaje (SENA)\n"
            "📋  Propósito Formativo: Evidencia de transferencia de conocimiento — Instructivo No. 1 - Estudio de caso."
        )
        ctk.CTkLabel(
            caja_sena, text=detalles_sena, font=ctk.CTkFont(size=12),
            wraplength=820, justify="left"
        ).pack(anchor="w", padx=14, pady=10)

        # ==============================================================
        # TARJETA 2: Métodos Matemáticos y Fórmulas del Motor de Cálculo
        # ==============================================================
        tarjeta_metodos = ctk.CTkFrame(contenido, corner_radius=14)
        tarjeta_metodos.pack(fill="x", pady=(0, 14))

        ctk.CTkFrame(
            tarjeta_metodos, height=4, corner_radius=2, fg_color="#2fa572"
        ).pack(fill="x", padx=16, pady=(14, 8))

        ctk.CTkLabel(
            tarjeta_metodos, text="📐  Métodos Matemáticos y Fórmulas de Análisis",
            font=ctk.CTkFont(size=17, weight="bold"), text_color="#2fa572"
        ).pack(anchor="w", padx=18, pady=(0, 4))

        ctk.CTkLabel(
            tarjeta_metodos,
            text="El software implementa algoritmos analíticos exactos basados en el Cálculo Diferencial e Integral:",
            font=ctk.CTkFont(size=12), text_color="gray"
        ).pack(anchor="w", padx=18, pady=(0, 12))

        metodos = [
            ("1. Dominio y Rango (Df y Rf):",
             "• Dominio: Conjunto de valores de x en R para los cuales f(x) está definida. Se determinan restricciones: denominadores ≠ 0, radicandos de índice par ≥ 0 y argumentos logarítmicos > 0.\n"
             "• Rango: Conjunto de imágenes {y ∈ R : ∃ x ∈ Df tal que y = f(x)} calculadas analíticamente y confirmadas por extremos locales y asíntotas."),
            ("2. Raíces o Ceros de la Función:",
             "• Puntos donde la gráfica corta el eje horizontal: f(x) = 0.\n"
             "• Se calculan mediante factorización simbólica, resolución algebraica polinómica o aproximación numérica de raíces."),
            ("3. Primera Derivada y Puntos Críticos:",
             "• Derivada f'(x) = df/dx: Mide la tasa de cambio instantánea y la pendiente de la recta tangente a la curva.\n"
             "• Puntos Críticos: Valores x₀ en el dominio donde f'(x₀) = 0 o donde f'(x₀) no existe."),
            ("4. Extremos Relativos (Máximos y Mínimos):",
             "• Criterio de la Segunda Derivada: Si x₀ es punto crítico:\n"
             "   - Si f''(x₀) < 0  ➔  Existe un Máximo Relativo en (x₀, f(x₀)).\n"
             "   - Si f''(x₀) > 0  ➔  Existe un Mínimo Relativo en (x₀, f(x₀)).\n"
             "   - Si f''(x₀) = 0  ➔  Se evalúa el criterio de la primera derivada en vecindades de x₀."),
            ("5. Intervalos de Monotonía (Crecimiento y Decrecimiento):",
             "• Creciente en intervalos donde f'(x) > 0 (la curva asciende de izquierda a derecha).\n"
             "• Decreciente en intervalos donde f'(x) < 0 (la curva desciende de izquierda a derecha)."),
            ("6. Concavidad y Puntos de Inflexión:",
             "• Cóncava hacia arriba (∪): En intervalos donde f''(x) > 0.\n"
             "• Cóncava hacia abajo (∩): En intervalos donde f''(x) < 0.\n"
             "• Puntos de Inflexión: Puntos donde la curva cambia de concavidad y f''(x) = 0 o no existe."),
            ("7. Integral Indefinida (Antiderivada):",
             "• ∫ f(x) dx = F(x) + C, tal que F'(x) = f(x). Representa la familia de antiderivadas y la base para el cálculo de áreas bajo la curva."),
            ("8. Intersección con el Eje Y:",
             "• Punto coordenado (0, f(0)), evaluando la función exactamente en x = 0 si 0 ∈ Df.")
        ]

        for titulo_m, desc_m in metodos:
            bloque_m = ctk.CTkFrame(tarjeta_metodos, corner_radius=8, fg_color=("gray92", "gray17"))
            bloque_m.pack(fill="x", padx=18, pady=4)
            ctk.CTkLabel(
                bloque_m, text=titulo_m, font=ctk.CTkFont(size=13, weight="bold"),
                text_color=("#1f6aa5", "#4da3e0"), anchor="w"
            ).pack(anchor="w", padx=12, pady=(6, 2))
            ctk.CTkLabel(
                bloque_m, text=desc_m, font=ctk.CTkFont(size=12),
                wraplength=800, justify="left"
            ).pack(anchor="w", padx=12, pady=(0, 8))

        ctk.CTkFrame(tarjeta_metodos, height=8, fg_color="transparent").pack()

        # ==============================================================
        # TARJETA 3: Guía de Entradas Válidas y Sintaxis por Módulo
        # ==============================================================
        tarjeta_sintaxis = ctk.CTkFrame(contenido, corner_radius=14)
        tarjeta_sintaxis.pack(fill="x", pady=(0, 14))

        ctk.CTkFrame(
            tarjeta_sintaxis, height=4, corner_radius=2, fg_color="#e6590c"
        ).pack(fill="x", padx=16, pady=(14, 8))

        ctk.CTkLabel(
            tarjeta_sintaxis, text="⌨️  Guía de Entradas Válidas y Sintaxis de Expresiones",
            font=ctk.CTkFont(size=17, weight="bold"), text_color="#e6590c"
        ).pack(anchor="w", padx=18, pady=(0, 4))

        ctk.CTkLabel(
            tarjeta_sintaxis,
            text="Consulta qué tipo de expresiones acepta cada módulo y cómo formularlas:",
            font=ctk.CTkFont(size=12), text_color="gray"
        ).pack(anchor="w", padx=18, pady=(0, 10))

        # Apartado 1: Resolver problema y Dashboard
        caja_resolver = ctk.CTkFrame(tarjeta_sintaxis, corner_radius=10, fg_color=("gray92", "gray17"))
        caja_resolver.pack(fill="x", padx=18, pady=6)

        ctk.CTkLabel(
            caja_resolver, text="📌  Módulo: Resolver Problema & Dashboard",
            font=ctk.CTkFont(size=14, weight="bold"), text_color=("#1f6aa5", "#4da3e0"), anchor="w"
        ).pack(anchor="w", padx=14, pady=(8, 4))

        sintaxis_resolver = (
            "Acepta tanto funciones con la variable independiente 'x' como operaciones numéricas directas:\n\n"
            "• Funciones Polinómicas: x^3 - 3*x + 2   |   2*x^2 - 4*x + 1   |   (x-1)*(x+2)\n"
            "• Funciones Trigonométricas: sin(x)   |   cos(2*x)   |   tan(x)   |   sin(x)^2 + cos(x)\n"
            "• Funciones Exponenciales y Logarítmicas: e^x   |   exp(-x^2)   |   ln(x)   |   log(x, 10)   |   2^x\n"
            "• Funciones Racionales y Radicales: 1/(x-2)   |   (x^2 - 1)/(x + 1)   |   sqrt(x)   |   sqrt(x^2 + 4)\n"
            "• Operaciones Directas (con IA): 2 + 3 * 5   |   sqrt(144) + 10   |   log(100) * 3   |   calcula las raíces de x^2 - 9"
        )
        ctk.CTkLabel(
            caja_resolver, text=sintaxis_resolver, font=ctk.CTkFont(family="Consolas", size=12),
            wraplength=800, justify="left"
        ).pack(anchor="w", padx=14, pady=(0, 10))

        # Apartado 2: Escanear problema con cámara
        caja_escaner = ctk.CTkFrame(tarjeta_sintaxis, corner_radius=10, fg_color=("gray92", "gray17"))
        caja_escaner.pack(fill="x", padx=18, pady=6)

        ctk.CTkLabel(
            caja_escaner, text="📷  Módulo: Escanear Problema (Cámara con Visión IA)",
            font=ctk.CTkFont(size=14, weight="bold"), text_color="#e6590c", anchor="w"
        ).pack(anchor="w", padx=14, pady=(8, 4))

        sintaxis_escaner = (
            "Permite capturar imágenes en vivo de problemas manuscritos o impresos mediante webcam o celular conectado por USB:\n\n"
            "• Tipos de problemas soportados: Ecuaciones algebraicas, operaciones aritméticas, límites, derivadas, integrales y sistemas de ecuaciones.\n"
            "• Buenas prácticas para un escaneo óptimo:\n"
            "   1. Escribe con trazo claro y tinta oscura sobre papel blanco o cuaderno de fondo uniforme.\n"
            "   2. Asegura una buena iluminación frontal evitando sombras intensas o reflejos directos.\n"
            "   3. Centra la ecuación en la vista previa antes de pulsar 'Capturar foto' para asegurar nitidez."
        )
        ctk.CTkLabel(
            caja_escaner, text=sintaxis_escaner, font=ctk.CTkFont(size=12),
            wraplength=800, justify="left"
        ).pack(anchor="w", padx=14, pady=(0, 10))

        ctk.CTkFrame(tarjeta_sintaxis, height=8, fg_color="transparent").pack()

        # ==============================================================
        # TARJETA 4: Interpretación de Resultados y Métricas
        # ==============================================================
        tarjeta_resultados = ctk.CTkFrame(contenido, corner_radius=14)
        tarjeta_resultados.pack(fill="x", pady=(0, 14))

        ctk.CTkFrame(
            tarjeta_resultados, height=4, corner_radius=2, fg_color="#845ef7"
        ).pack(fill="x", padx=16, pady=(14, 8))

        ctk.CTkLabel(
            tarjeta_resultados, text="📊  Explicación de Resultados y Métricas del Sistema",
            font=ctk.CTkFont(size=17, weight="bold"), text_color="#845ef7"
        ).pack(anchor="w", padx=18, pady=(0, 4))

        ctk.CTkLabel(
            tarjeta_resultados,
            text="Detalle de los bloques informativos y gráficos mostrados en pantalla:",
            font=ctk.CTkFont(size=12), text_color="gray"
        ).pack(anchor="w", padx=18, pady=(0, 10))

        resultados_info = [
            ("ℹ️ Información Clave", "Condensa el dominio, rango, corte con el eje Y, intervalos de crecimiento/decrecimiento y concavidad analítica de la función."),
            ("🎯 Raíces (Ceros)", "Lista de valores x donde f(x) = 0. Representan las intersecciones exactas de la curva con el eje horizontal X."),
            ("🔺 Extremos Relativos", "Coordenadas (x, y) de los máximos locales (crestas) y mínimos locales (valles), junto con la expresión de la primera derivada y la antiderivada."),
            ("🔢 Tabla de Valores", "Tabulación discreta de pares ordenados (x, f(x)) evaluados a paso regular, útil para comprobar tendencias numéricas."),
            ("📉 Gráfica 2D Interactiva", "Lienzo vectorial en Matplotlib con soporte de paneo continuo (arrastrar mouse), zoom con rueda centrado en el cursor, superposición de curvas y exportación a PNG/PDF."),
            ("🌐 Vista Previa 3D", "Superficie de revolución decorativa generada a partir de z = f(x)·cos(y), que proporciona una perspectiva tridimensional del comportamiento de la función."),
            ("🗣️ Explicación Didáctica IA", "Desglose conceptual detallado generado por el modelo Groq, explicando el porqué de cada resultado en lenguaje claro y educativo.")
        ]

        for tit_res, desc_res in resultados_info:
            fila_res = ctk.CTkFrame(tarjeta_resultados, corner_radius=8, fg_color=("gray92", "gray17"))
            fila_res.pack(fill="x", padx=18, pady=4)
            ctk.CTkLabel(
                fila_res, text=tit_res, font=ctk.CTkFont(size=13, weight="bold"),
                text_color=("#1f6aa5", "#4da3e0"), anchor="w"
            ).pack(anchor="w", padx=12, pady=(6, 2))
            ctk.CTkLabel(
                fila_res, text=desc_res, font=ctk.CTkFont(size=12),
                wraplength=800, justify="left"
            ).pack(anchor="w", padx=12, pady=(0, 8))

        ctk.CTkFrame(tarjeta_resultados, height=8, fg_color="transparent").pack()

        # ==============================================================
        # TARJETA 5: Tecnologías y Arquitectura del Sistema
        # ==============================================================
        tarjeta_tech = ctk.CTkFrame(contenido, corner_radius=14)
        tarjeta_tech.pack(fill="x", pady=(0, 16))

        ctk.CTkFrame(
            tarjeta_tech, height=4, corner_radius=2, fg_color="#12b886"
        ).pack(fill="x", padx=16, pady=(14, 8))

        ctk.CTkLabel(
            tarjeta_tech, text="🛠️  Arquitectura Tecnológica del Software",
            font=ctk.CTkFont(size=17, weight="bold"), text_color="#12b886"
        ).pack(anchor="w", padx=18, pady=(0, 4))

        tech_items = (
            "• Frontend Desktop: Python 3 con CustomTkinter 5.2.2 (tema claro/oscuro y componentes modernos).\n"
            "• Gráficas Científicas: Matplotlib 2D & 3D embebido mediante FigureCanvasTkAgg con eventos nativos.\n"
            "• Motor Matemático: SymPy (Cálculo Simbólico Formal) + NumPy (Muestreo Numérico Vectorizado).\n"
            "• Visión Computacional: OpenCV (detección y captura de cámaras de video / USB) + Pillow.\n"
            "• Inteligencia Artificial: Groq Cloud API (inferencia de modelos Llama 3 Multimodal y Texto).\n"
            "• Base de Datos Local: SQLite3 relacional con gestión segura de sesiones e historial persistente."
        )
        ctk.CTkLabel(
            tarjeta_tech, text=tech_items, font=ctk.CTkFont(size=12),
            wraplength=820, justify="left"
        ).pack(anchor="w", padx=18, pady=(0, 16))

    # ------------------------------------------------------------------
    # Ciclo de vida
    # ------------------------------------------------------------------
    def al_mostrar(self):
        usuario = self.app.usuario_actual or "usuario"
        if hasattr(self, "label_bienvenida"):
            self.label_bienvenida.configure(text=f"Hola, {usuario} 👋")
        if hasattr(self, "avatar"):
            self.avatar.configure(text=usuario[:1].upper() if usuario else "?")
