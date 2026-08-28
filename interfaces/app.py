"""
app.py
Ventana principal (App) que actúa como contenedor y gestiona el cambio
entre las distintas pantallas (frames) de la aplicación:
bienvenida -> login/registro -> menú -> resolver/historial/información.

Este patrón de "frames apilados" es el mismo que usaste en el proyecto
Monitor DHT22, así que te va a resultar familiar.
"""

import tkinter as tk
import customtkinter as ctk
from utils.config import (
    APP_NAME, WINDOW_WIDTH, WINDOW_HEIGHT, CTK_APPEARANCE_MODE, CTK_COLOR_THEME,
    ICONO_ICO_PATH, ICONO_PNG_PATH
)
from utils.ui_theme import centrar_ventana

ctk.set_appearance_mode(CTK_APPEARANCE_MODE)
ctk.set_default_color_theme(CTK_COLOR_THEME)


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title(APP_NAME)
        self._aplicar_icono()
        self.minsize(700, 500)
        centrar_ventana(self, WINDOW_WIDTH, WINDOW_HEIGHT)

        # Guarda el usuario que inició sesión (se llena en login)
        self.usuario_actual = None
        self.nombre_actual = None

        # Contenedor donde se apilan todas las pantallas
        self.contenedor = ctk.CTkFrame(self, fg_color="transparent")
        self.contenedor.pack(fill="both", expand=True)

        self.frames = {}
        self._registrar_pantallas()
        self.mostrar_pantalla("PantallaBienvenida")

        # Si la cámara del escáner (Paso 8-B) quedó conectada, hay que
        # liberarla al cerrar la ventana; si no, la app del celular usada
        # como webcam (DroidCam/Iriun) puede quedar bloqueada.
        self.protocol("WM_DELETE_WINDOW", self._cerrar_aplicacion)

    def _cerrar_aplicacion(self):
        pantalla_escaner = self.frames.get("PantallaEscaner")
        if pantalla_escaner is not None and hasattr(pantalla_escaner, "_detener_camara"):
            pantalla_escaner._detener_camara()
        self.destroy()

    def _aplicar_icono(self):
        """Coloca el ícono 'fx' en la barra de tareas y en la esquina
        superior de la ventana. Se usa el .ico (necesario en Windows
        para que también se vea en la barra de tareas) y, como
        respaldo, el .png (para otros sistemas operativos donde
        iconbitmap con .ico no está soportado)."""
        try:
            self.iconbitmap(ICONO_ICO_PATH)
        except Exception:
            pass
        try:
            self._icono_ref = tk.PhotoImage(file=ICONO_PNG_PATH)
            self.iconphoto(True, self._icono_ref)
        except Exception:
            pass

    def _registrar_pantallas(self):
        """Importa y crea una instancia de cada pantalla.
        Se importan aquí (y no arriba) para evitar imports circulares,
        ya que cada pantalla necesita referenciar a 'self' (la App)."""
        from interfaces.pantalla_bienvenida import PantallaBienvenida
        from interfaces.pantalla_login import PantallaLogin
        from interfaces.pantalla_registro import PantallaRegistro
        from interfaces.pantalla_menu import PantallaMenu
        from interfaces.pantalla_resolver import PantallaResolver
        from interfaces.pantalla_escaner import PantallaEscaner
        from interfaces.pantalla_historial import PantallaHistorial
        from interfaces.pantalla_informacion import PantallaInformacion
        from interfaces.pantalla_configuracion import PantallaConfiguracion

        clases = [
            PantallaBienvenida, PantallaLogin, PantallaRegistro,
            PantallaMenu, PantallaResolver, PantallaEscaner, PantallaHistorial,
            PantallaInformacion, PantallaConfiguracion
        ]

        for Clase in clases:
            frame = Clase(self.contenedor, self)
            self.frames[Clase.__name__] = frame
            frame.place(x=0, y=0, relwidth=1, relheight=1)

    def mostrar_pantalla(self, nombre_pantalla):
        """Trae al frente la pantalla solicitada por su nombre de clase."""
        frame = self.frames[nombre_pantalla]
        frame.tkraise()
        if hasattr(frame, "al_mostrar"):
            frame.al_mostrar()
        self.update_idletasks()

    def cerrar_sesion(self):
        self.usuario_actual = None
        self.nombre_actual = None
        self.mostrar_pantalla("PantallaLogin")
