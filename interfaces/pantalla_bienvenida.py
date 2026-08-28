"""
pantalla_bienvenida.py
Pantalla de bienvenida (Splash Screen) con animación GIF y temporizador de 3 segundos.
"""

import os
import customtkinter as ctk
from PIL import Image, ImageSequence
from utils.config import APP_NAME, APP_VERSION, IMAGES_DIR


class PantallaBienvenida(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self._after_timer_id = None
        self._after_frame_id = None
        self._after_progress_id = None
        self._indice_frame = 0
        self._frames = []
        self._animando = False
        self._progreso = 0.0

        # Cargar los fotogramas del GIF de bienvenida
        self._cargar_frames_gif()

        # Contenedor central tipo tarjeta consistente con el tema
        tarjeta = ctk.CTkFrame(self, corner_radius=16, width=440)
        tarjeta.place(relx=0.5, rely=0.5, anchor="center")

        # Barra superior de acento
        ctk.CTkFrame(
            tarjeta, height=4, corner_radius=2, fg_color="#1f6aa5"
        ).pack(fill="x", padx=16, pady=(16, 12))

        # Contenedor de la animación GIF
        self.label_gif = ctk.CTkLabel(tarjeta, text="", width=180, height=180)
        self.label_gif.pack(pady=(6, 8))

        # Título y descripción
        ctk.CTkLabel(
            tarjeta, text=APP_NAME,
            font=ctk.CTkFont(size=24, weight="bold"),
            text_color=("#1f6aa5", "#4da3e0")
        ).pack(pady=(0, 4), padx=20)

        ctk.CTkLabel(
            tarjeta, text="Simulador de Funciones & Asistente Matemático con IA",
            font=ctk.CTkFont(size=13), text_color="gray", justify="center", wraplength=380
        ).pack(pady=(0, 16), padx=20)

        # Barra de progreso moderna y animada
        self.progress_bar = ctk.CTkProgressBar(
            tarjeta, width=320, height=8, corner_radius=4,
            progress_color="#1f6aa5"
        )
        self.progress_bar.pack(pady=(0, 8))
        self.progress_bar.set(0.0)

        # Indicador de estado y carga
        self.label_cargando = ctk.CTkLabel(
            tarjeta, text="Iniciando sistema...",
            font=ctk.CTkFont(size=11), text_color="gray"
        )
        self.label_cargando.pack(pady=(0, 14))

        # Botón para omitir / continuar inmediatamente
        self.boton_continuar = ctk.CTkButton(
            tarjeta, text="Comenzar ahora  ➔", width=200, height=38, corner_radius=10,
            fg_color="#1f6aa5", hover_color="#185280", font=ctk.CTkFont(size=13, weight="bold"),
            command=self._avanzar_a_login
        )
        self.boton_continuar.pack(pady=(0, 14))

        # Versión de la app
        ctk.CTkLabel(
            tarjeta, text=f"Versión {APP_VERSION}  •  ADSO",
            font=ctk.CTkFont(size=10), text_color="gray"
        ).pack(pady=(0, 14))

    def _cargar_frames_gif(self):
        """Lee el archivo splash.gif y prepara los frames para CustomTkinter."""
        ruta_gif = os.path.join(IMAGES_DIR, "splash.gif")
        if os.path.exists(ruta_gif):
            try:
                gif_pil = Image.open(ruta_gif)
                for frame in ImageSequence.Iterator(gif_pil):
                    frame_rgba = frame.convert("RGBA").resize((160, 160), Image.Resampling.LANCZOS)
                    ctk_img = ctk.CTkImage(light_image=frame_rgba, dark_image=frame_rgba, size=(160, 160))
                    self._frames.append(ctk_img)
            except Exception as e:
                print(f"[Aviso] No se pudo cargar el GIF: {e}")

    def al_mostrar(self):
        """Inicia el GIF, la barra de progreso y el temporizador de 3 segundos exactos."""
        self._cancelar_temporizadores()
        self._indice_frame = 0
        self._progreso = 0.0
        self.progress_bar.set(0.0)
        self.label_cargando.configure(text="Cargando módulos matemáticos...")

        # Iniciar animación del GIF
        self._animar_gif()

        # Iniciar animación de la barra de progreso (30 pasos de 100ms = 3000ms)
        self._actualizar_progreso()

        # Temporizador de exactamente 3000 ms (3 segundos) para avanzar a login
        self._after_timer_id = self.after(3000, self._avanzar_a_login)

    def _animar_gif(self):
        """Avanza de fotograma en fotograma para el efecto animado."""
        if self._frames:
            self.label_gif.configure(image=self._frames[self._indice_frame])
            self._indice_frame = (self._indice_frame + 1) % len(self._frames)
            self._after_frame_id = self.after(60, self._animar_gif)
        else:
            self.label_gif.configure(text="🧮", font=ctk.CTkFont(size=56))

    def _actualizar_progreso(self):
        """Incrementa gradualmente la barra durante los 3 segundos."""
        self._progreso += (1.0 / 30.0)
        if self._progreso > 1.0:
            self._progreso = 1.0
        self.progress_bar.set(self._progreso)

        if self._progreso >= 0.7:
            self.label_cargando.configure(text="Listo para comenzar...")
        elif self._progreso >= 0.35:
            self.label_cargando.configure(text="Conectando servicios de IA...")

        if self._progreso < 1.0:
            self._after_progress_id = self.after(100, self._actualizar_progreso)

    def _cancelar_temporizadores(self):
        """Limpia los callbacks after pendientes para no disparar transiciones duplicadas."""
        if self._after_timer_id is not None:
            self.after_cancel(self._after_timer_id)
            self._after_timer_id = None
        if self._after_frame_id is not None:
            self.after_cancel(self._after_frame_id)
            self._after_frame_id = None
        if self._after_progress_id is not None:
            self.after_cancel(self._after_progress_id)
            self._after_progress_id = None

    def _avanzar_a_login(self):
        """Pasa a la pantalla de Login y cancela los temporizadores activos."""
        self._cancelar_temporizadores()
        self.app.mostrar_pantalla("PantallaLogin")

