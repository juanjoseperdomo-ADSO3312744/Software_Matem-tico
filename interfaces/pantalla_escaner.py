"""
pantalla_escaner.py
Pantalla "Escanear problema" (Paso 8-B, solicitado por el instructor):
permite usar la cámara de un celular conectado al PC (por cable USB,
mediante una app que expone la cámara como webcam, p. ej. DroidCam,
Iriun Webcam o "Cámara de conexión USB" de Windows) para tomar una foto
de un problema matemático escrito en papel/tablero. La foto se envía a
la IA (Groq, modelo con visión) que transcribe SOLO la operación
detectada y devuelve procedimiento + resultado, igual que en
PantallaResolver, pero organizado en tarjetas.

Flujo de la pantalla:
1. Buscar cámaras disponibles (índices detectados por OpenCV).
2. Conectar la cámara elegida y mostrar la vista previa en vivo.
3. Capturar una foto (congela el cuadro actual).
4. Enviar la foto a la IA y mostrar la operación detectada y el
procedimiento con el resultado explicado.

Sigue el mismo patrón de hilos que PantallaResolver: la llamada a la API
corre en un hilo aparte para no congelar la interfaz.

Nota de diseño: todo el contenido de la pantalla vive dentro de un
CTkScrollableFrame, para que si la ventana queda pequeña (o hay poco
espacio porque la vista previa + resultados no caben) el usuario pueda
desplazarse en vez de que los cuadros se vean amontonados o cortados.
"""

import threading
import customtkinter as ctk
from utils.config import (
    APP_VERSION, CAMARA_INDICES_A_PROBAR, CAMARA_ANCHO_PREVIEW, CAMARA_ALTO_PREVIEW
)
from controllers.problema_controller import ProblemaController

# OpenCV y Pillow son opcionales en tiempo de import: si no están
# instalados (falta 'pip install -r requirements.txt'), la pantalla
# igual carga y explica al usuario qué le falta, en vez de tumbar
# toda la aplicación (buena práctica pedida en el Paso 12/13).
try:
    import cv2
    from PIL import Image
    _CAMARA_DISPONIBLE = True
    _ERROR_IMPORTACION = ""
except ImportError as _err:
    _CAMARA_DISPONIBLE = False
    _ERROR_IMPORTACION = str(_err)


class PantallaEscaner(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app

        self._camara = None
        self._indice_actual = None
        self._id_after_preview = None
        self._frame_capturado = None  # cuadro (numpy array BGR) ya congelado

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
            ("🏠  Dashboard / Menú", lambda: self._navegar_a("PantallaMenu"), False),
            ("📝  Resolver problema", lambda: self._navegar_a("PantallaResolver"), False),
            ("📷  Escanear problema (cámara)", None, True),
            ("🕘  Historial", lambda: self._navegar_a("PantallaHistorial"), False),
            ("ℹ️  Información", lambda: self._navegar_a("PantallaInformacion"), False),
            ("⚙️  Configuración", self._abrir_configuracion, False),
            ("🚪  Cerrar sesión", self._cerrar_sesion_segura, False),
            ("❌  Salir", self._salir_aplicacion, False),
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

    def _navegar_a(self, nombre_pantalla):
        self._detener_camara()
        self.app.mostrar_pantalla(nombre_pantalla)

    def _abrir_configuracion(self):
        if "PantallaConfiguracion" in self.app.frames:
            self._navegar_a("PantallaConfiguracion")

    def _cerrar_sesion_segura(self):
        self._detener_camara()
        self.app.cerrar_sesion()

    def _salir_aplicacion(self):
        self._detener_camara()
        self.app._cerrar_aplicacion()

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
            bloque_titulo, text="📷  Escanear Problema con Cámara",
            font=ctk.CTkFont(size=26, weight="bold"),
            text_color=("#1f6aa5", "#4da3e0")
        ).pack(anchor="w")

        ctk.CTkLabel(
            bloque_titulo, text="Enfoca una ecuación u operación en papel para resolverla con IA",
            font=ctk.CTkFont(size=13), text_color="gray"
        ).pack(anchor="w")

        bloque_acciones = ctk.CTkFrame(header, fg_color="transparent")
        bloque_acciones.grid(row=0, column=1, sticky="e")

        ctk.CTkButton(
            bloque_acciones, text="⬅️ Menú", width=88, height=38, corner_radius=10,
            fg_color=("gray85", "gray25"), text_color=("gray10", "gray90"),
            hover_color=("gray75", "gray35"), command=self._volver_al_menu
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
    # Contenido principal centrado
    # ------------------------------------------------------------------
    def _crear_contenido(self):
        self.contenido = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.contenido.grid(row=1, column=1, sticky="nsew", padx=16, pady=(4, 14))

        # Marco central que agrupa todo y lo mantiene perfectamente centrado
        marco_central = ctk.CTkFrame(self.contenido, fg_color="transparent")
        marco_central.pack(anchor="center", fill="x", padx=10)
        marco_central.grid_columnconfigure(0, weight=1)

        # --- Tarjeta 1: Cámara y Controles ---
        tarjeta_camara = ctk.CTkFrame(marco_central, corner_radius=14)
        tarjeta_camara.pack(fill="x", pady=(0, 12))

        ctk.CTkFrame(
            tarjeta_camara, height=4, corner_radius=2, fg_color="#1f6aa5"
        ).pack(fill="x", padx=18, pady=(14, 8))

        ctk.CTkLabel(
            tarjeta_camara, text="🎥  Conexión y Captura de Cámara",
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(anchor="w", padx=18, pady=(0, 2))

        ctk.CTkLabel(
            tarjeta_camara,
            text=(
                "Conecta tu celular al PC por USB (DroidCam, Iriun Webcam o Enlace Móvil) "
                "o usa la cámara web integrada de tu equipo."
            ),
            font=ctk.CTkFont(size=12), text_color="gray", anchor="w", justify="left"
        ).pack(anchor="w", padx=18, pady=(0, 10))

        if not _CAMARA_DISPONIBLE:
            ctk.CTkLabel(
                tarjeta_camara,
                text=(
                    "⚠️ Falta instalar los paquetes de cámara.\n"
                    "Ejecuta: pip install -r requirements.txt\n"
                    f"(detalle: {_ERROR_IMPORTACION})"
                ),
                text_color="red", justify="center"
            ).pack(pady=20, padx=18)
            return

        # Fila de selección y conexión de cámara
        frame_controles = ctk.CTkFrame(tarjeta_camara, fg_color="transparent")
        frame_controles.pack(anchor="center", pady=(0, 8))

        self.combo_camaras = ctk.CTkOptionMenu(
            frame_controles, values=["(sin buscar)"], width=190, height=36, corner_radius=10
        )
        self.combo_camaras.pack(side="left", padx=6)

        self.boton_buscar = ctk.CTkButton(
            frame_controles, text="🔄  Buscar cámaras", width=155, height=36, corner_radius=10,
            fg_color="#1f6aa5", hover_color="#185280", font=ctk.CTkFont(size=13, weight="bold"),
            command=self._buscar_camaras
        )
        self.boton_buscar.pack(side="left", padx=6)

        self.boton_conectar = ctk.CTkButton(
            frame_controles, text="🔌  Conectar cámara", width=155, height=36, corner_radius=10,
            fg_color="#2fa572", hover_color="#248259", font=ctk.CTkFont(size=13, weight="bold"),
            command=self._conectar_camara
        )
        self.boton_conectar.pack(side="left", padx=6)

        self.label_estado_camara = ctk.CTkLabel(
            tarjeta_camara, text="", text_color="gray", font=ctk.CTkFont(size=12)
        )
        self.label_estado_camara.pack(pady=(0, 6))

        # Visor de video / foto capturada
        frame_visor = ctk.CTkFrame(tarjeta_camara, corner_radius=10, fg_color=("gray85", "gray20"))
        frame_visor.pack(anchor="center", padx=18, pady=(0, 10))

        self.label_video = ctk.CTkLabel(
            frame_visor, text="Sin cámara conectada",
            width=CAMARA_ANCHO_PREVIEW, height=CAMARA_ALTO_PREVIEW,
            font=ctk.CTkFont(size=13), text_color="gray"
        )
        self.label_video.pack(padx=6, pady=6)

        # Fila de acciones de foto
        frame_acciones_foto = ctk.CTkFrame(tarjeta_camara, fg_color="transparent")
        frame_acciones_foto.pack(anchor="center", pady=(0, 8))

        self.boton_capturar = ctk.CTkButton(
            frame_acciones_foto, text="📸  Capturar foto", width=160, height=38, corner_radius=10,
            fg_color="#1f6aa5", hover_color="#185280", font=ctk.CTkFont(size=13, weight="bold"),
            state="disabled", command=self._capturar_foto
        )
        self.boton_capturar.pack(side="left", padx=6)

        self.boton_repetir = ctk.CTkButton(
            frame_acciones_foto, text="🔁  Tomar otra foto", width=160, height=38, corner_radius=10,
            fg_color="#e6590c", hover_color="#b84609", font=ctk.CTkFont(size=13, weight="bold"),
            state="disabled", command=self._repetir_foto
        )
        self.boton_repetir.pack(side="left", padx=6)

        self.boton_resolver = ctk.CTkButton(
            frame_acciones_foto, text="✅  Resolver con esta foto", width=190, height=38, corner_radius=10,
            fg_color="#2fa572", hover_color="#248259", font=ctk.CTkFont(size=13, weight="bold"),
            state="disabled", command=self._resolver_foto
        )
        self.boton_resolver.pack(side="left", padx=6)

        self.label_estado = ctk.CTkLabel(
            tarjeta_camara, text="", text_color="gray", font=ctk.CTkFont(size=12),
            wraplength=600, justify="center"
        )
        self.label_estado.pack(pady=(0, 14))

        # --- Tarjeta 2: Resultados IA (2 columnas lado a lado) ---
        contenedor_resultados = ctk.CTkFrame(marco_central, fg_color="transparent")
        contenedor_resultados.pack(fill="x", pady=(0, 14))
        contenedor_resultados.grid_columnconfigure(0, weight=1)
        contenedor_resultados.grid_columnconfigure(1, weight=1)

        # Tarjeta Izquierda: Enunciado / Operación detectada
        tarjeta_enunciado = ctk.CTkFrame(contenedor_resultados, corner_radius=14)
        tarjeta_enunciado.grid(row=0, column=0, sticky="nsew", padx=(0, 6))

        ctk.CTkFrame(
            tarjeta_enunciado, height=4, corner_radius=2, fg_color="#1f6aa5"
        ).pack(fill="x", padx=14, pady=(14, 6))

        ctk.CTkLabel(
            tarjeta_enunciado, text="🔎  Operación detectada",
            font=ctk.CTkFont(size=14, weight="bold"), text_color="#1f6aa5", anchor="w"
        ).pack(anchor="w", padx=16, pady=(0, 6))

        self.texto_enunciado = ctk.CTkTextbox(
            tarjeta_enunciado, height=150, font=ctk.CTkFont(family="Consolas", size=13),
            wrap="word", corner_radius=10
        )
        self.texto_enunciado.pack(padx=14, pady=(0, 14), fill="both", expand=True)
        self.texto_enunciado.configure(state="disabled")

        # Tarjeta Derecha: Procedimiento y resultado
        tarjeta_procedimiento = ctk.CTkFrame(contenedor_resultados, corner_radius=14)
        tarjeta_procedimiento.grid(row=0, column=1, sticky="nsew", padx=(6, 0))

        ctk.CTkFrame(
            tarjeta_procedimiento, height=4, corner_radius=2, fg_color="#2fa572"
        ).pack(fill="x", padx=14, pady=(14, 6))

        ctk.CTkLabel(
            tarjeta_procedimiento, text="🧮  Procedimiento y resultado",
            font=ctk.CTkFont(size=14, weight="bold"), text_color="#2fa572", anchor="w"
        ).pack(anchor="w", padx=16, pady=(0, 6))

        self.texto_procedimiento = ctk.CTkTextbox(
            tarjeta_procedimiento, height=150, font=ctk.CTkFont(size=13),
            wrap="word", corner_radius=10
        )
        self.texto_procedimiento.pack(padx=14, pady=(0, 14), fill="both", expand=True)
        self.texto_procedimiento.configure(state="disabled")

    # ------------------------------------------------------------------
    # Ciclo de vida de la pantalla
    # ------------------------------------------------------------------
    def al_mostrar(self):
        usuario = self.app.usuario_actual or "usuario"
        if hasattr(self, "label_bienvenida"):
            self.label_bienvenida.configure(text=f"Hola, {usuario} 👋")
        if hasattr(self, "avatar"):
            self.avatar.configure(text=usuario[:1].upper() if usuario else "?")
        self._limpiar_resultado()
        self.label_estado.configure(text="")
        if _CAMARA_DISPONIBLE and self.combo_camaras.cget("values") == ["(sin buscar)"]:
            self._buscar_camaras()

    def _volver_al_menu(self):
        self._detener_camara()
        self.app.mostrar_pantalla("PantallaMenu")

    # ------------------------------------------------------------------
    # Búsqueda y conexión de la cámara (celular por USB o cámara del PC)
    # ------------------------------------------------------------------
    def _buscar_camaras(self):
        self.label_estado_camara.configure(text="Buscando cámaras conectadas...", text_color="gray")
        self.boton_buscar.configure(state="disabled")
        hilo = threading.Thread(target=self._detectar_indices, daemon=True)
        hilo.start()

    def _detectar_indices(self):
        disponibles = []
        for indice in range(CAMARA_INDICES_A_PROBAR):
            captura = cv2.VideoCapture(indice)
            if captura.isOpened():
                disponibles.append(indice)
            captura.release()
        self.after(0, self._mostrar_camaras_encontradas, disponibles)

    def _mostrar_camaras_encontradas(self, disponibles):
        self.boton_buscar.configure(state="normal")
        if not disponibles:
            self.combo_camaras.configure(values=["(ninguna encontrada)"])
            self.combo_camaras.set("(ninguna encontrada)")
            self.label_estado_camara.configure(
                text="❌ No se detectó ninguna cámara. Conecta el celular y actívalo como webcam.",
                text_color="red"
            )
            return

        valores = [f"Cámara {i} (índice {i})" for i in disponibles]
        self.combo_camaras.configure(values=valores)
        # Si hay más de una cámara, la más alta suele ser la última conectada
        # (frecuentemente el celular), así que la dejamos preseleccionada.
        self.combo_camaras.set(valores[-1])
        self.label_estado_camara.configure(
            text=f"✅ Se encontraron {len(disponibles)} cámara(s). Elige una y pulsa 'Conectar cámara'.",
            text_color="green"
        )

    def _conectar_camara(self):
        seleccion = self.combo_camaras.get()
        if "índice" not in seleccion:
            self.label_estado_camara.configure(
                text="⚠️ Primero busca y selecciona una cámara válida.", text_color="red"
            )
            return

        indice = int(seleccion.split("índice")[1].strip(" )"))
        self._detener_camara()

        self._camara = cv2.VideoCapture(indice)
        if not self._camara.isOpened():
            self.label_estado_camara.configure(
                text="❌ No se pudo abrir esa cámara. ¿Sigue conectada?", text_color="red"
            )
            self._camara = None
            return

        self._indice_actual = indice
        self._frame_capturado = None
        self.boton_capturar.configure(state="normal")
        self.boton_repetir.configure(state="disabled")
        self.boton_resolver.configure(state="disabled")
        self.label_estado_camara.configure(
            text=f"🎥 Cámara {indice} conectada. Enfoca el problema y pulsa 'Capturar foto'.",
            text_color="green"
        )
        self._actualizar_preview()

    def _detener_camara(self):
        if self._id_after_preview is not None:
            self.after_cancel(self._id_after_preview)
            self._id_after_preview = None
        if self._camara is not None:
            self._camara.release()
            self._camara = None

    # ------------------------------------------------------------------
    # Vista previa en vivo
    # ------------------------------------------------------------------
    def _actualizar_preview(self):
        if self._camara is None:
            return

        ok, frame = self._camara.read()
        if ok:
            self._mostrar_frame(frame)

        self._id_after_preview = self.after(33, self._actualizar_preview)  # ~30 fps

    def _mostrar_frame(self, frame_bgr):
        frame_rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
        imagen_pil = Image.fromarray(frame_rgb)
        ctk_imagen = ctk.CTkImage(
            light_image=imagen_pil, dark_image=imagen_pil,
            size=(CAMARA_ANCHO_PREVIEW, CAMARA_ALTO_PREVIEW)
        )
        self.label_video.configure(image=ctk_imagen, text="")
        self.label_video.image = ctk_imagen  # evita que el recolector de basura la borre

    # ------------------------------------------------------------------
    # Captura de la foto
    # ------------------------------------------------------------------
    def _capturar_foto(self):
        if self._camara is None:
            return

        ok, frame = self._camara.read()
        if not ok:
            self.label_estado.configure(text="⚠️ No se pudo leer la cámara, intenta de nuevo.", text_color="red")
            return

        # Congelamos el video: dejamos de pedir nuevos cuadros.
        if self._id_after_preview is not None:
            self.after_cancel(self._id_after_preview)
            self._id_after_preview = None

        self._frame_capturado = frame
        self._mostrar_frame(frame)

        self.boton_capturar.configure(state="disabled")
        self.boton_repetir.configure(state="normal")
        self.boton_resolver.configure(state="normal")
        self.label_estado_camara.configure(text="📷 Foto capturada.", text_color="green")

    def _repetir_foto(self):
        self._frame_capturado = None
        self._limpiar_resultado()
        self.label_estado.configure(text="")
        self.boton_capturar.configure(state="normal")
        self.boton_repetir.configure(state="disabled")
        self.boton_resolver.configure(state="disabled")
        self._actualizar_preview()

    # ------------------------------------------------------------------
    # Envío de la foto a la IA
    # ------------------------------------------------------------------
    def _resolver_foto(self):
        if self._frame_capturado is None:
            return

        exito_codificacion, buffer = cv2.imencode(".jpg", self._frame_capturado)
        if not exito_codificacion:
            self.label_estado.configure(text="⚠️ No se pudo procesar la foto capturada.", text_color="red")
            return

        imagen_bytes = buffer.tobytes()

        self._limpiar_resultado()
        self.boton_resolver.configure(state="disabled", text="Resolviendo...")
        self.label_estado.configure(text="Analizando la foto y consultando a la IA...", text_color="gray")

        hilo = threading.Thread(target=self._consultar_ia, args=(imagen_bytes,), daemon=True)
        hilo.start()

    def _consultar_ia(self, imagen_bytes):
        usuario = self.app.usuario_actual
        exito, enunciado, procedimiento, resultado, error = ProblemaController.resolver_imagen_y_guardar(
            usuario, imagen_bytes
        )
        self.after(0, self._mostrar_respuesta, exito, enunciado, procedimiento, resultado, error)

    def _mostrar_respuesta(self, exito, enunciado, procedimiento, resultado, error):
        self.boton_resolver.configure(state="normal", text="✅ Resolver con esta foto")

        if not exito:
            self.label_estado.configure(text=f"❌ {error}", text_color="red")
            return

        self.label_estado.configure(text="✅ Respuesta recibida y guardada en el historial.", text_color="green")

        # Tarjeta izquierda: solo la operación detectada por la IA.
        self.texto_enunciado.configure(state="normal")
        self.texto_enunciado.insert("1.0", enunciado)
        self.texto_enunciado.configure(state="disabled")

        # Tarjeta derecha: procedimiento seguido de la explicación/valor
        # del resultado, todo en un solo bloque para que quede más claro
        # y organizado en vez de tener un tercer cuadro separado.
        texto_combinado = procedimiento.strip()
        if resultado.strip():
            texto_combinado += f"\n\n✅ Resultado: {resultado.strip()}"

        self.texto_procedimiento.configure(state="normal")
        self.texto_procedimiento.insert("1.0", texto_combinado)
        self.texto_procedimiento.configure(state="disabled")

    def _limpiar_resultado(self):
        for caja in (self.texto_enunciado, self.texto_procedimiento):
            caja.configure(state="normal")
            caja.delete("1.0", "end")
            caja.configure(state="disabled")
