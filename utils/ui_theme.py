"""
ui_theme.py
Tema visual centralizado del proyecto (rediseño de interfaz).

Este módulo NO contiene lógica de negocio: solo constantes de estilo
(colores, tipografía, radios) y pequeñas funciones auxiliares de
CustomTkinter para que todas las pantallas luzcan consistentes, con
una estética inspirada en Notion / Visual Studio Code / apps de
escritorio profesionales (fondo gris muy claro, tarjetas blancas,
bordes suaves, esquinas redondeadas, sombra simulada y tipografía
Segoe UI / Inter).

Se importa desde cada pantalla en interfaces/, pero ninguna pantalla
cambia su lógica, nombres de clases, funciones o variables: solo se
reemplazan los valores de color/fuente/espaciado y se usa
crear_tarjeta() en vez de crear un CTkFrame "pelado" para las
tarjetas, para lograr el efecto de sombra simulada.
"""

import customtkinter as ctk

# ----------------------------------------------------------------------
# Paleta de colores (modo claro, estilo "workspace" profesional)
# ----------------------------------------------------------------------
COLOR_FONDO_APP = "#F5F7FA"        # fondo general de la aplicación
COLOR_FONDO_BARRA = "#FFFFFF"      # fondo de barras laterales / superiores
COLOR_TARJETA = "#FFFFFF"          # fondo de las tarjetas (cards)
COLOR_TARJETA_ALT = "#FAFBFC"      # variante sutil para sub-bloques
COLOR_SOMBRA = "#E7EAF0"           # marco que simula la sombra de una tarjeta
COLOR_BORDE = "#E4E7EC"            # borde suave de tarjetas / inputs
COLOR_BORDE_FUERTE = "#D8DCE3"     # borde para hover / separadores marcados
COLOR_DIVISOR = "#EAECF0"          # líneas divisorias finas

COLOR_TEXTO_PRIMARIO = "#1A1F27"
COLOR_TEXTO_SECUNDARIO = "#6B7280"
COLOR_TEXTO_TERCIARIO = "#9AA1AC"

COLOR_PRIMARIO = "#2563EB"         # azul de acento (botones principales)
COLOR_PRIMARIO_HOVER = "#1D4ED8"
COLOR_PRIMARIO_SUAVE = "#EEF3FF"   # fondo para estados activos/seleccionados

COLOR_PELIGRO = "#E03131"
COLOR_EXITO = "#2F9E44"

# Acentos usados en tarjetas de resumen (se conservan los mismos tonos
# ya definidos en el proyecto original para no cambiar la identidad
# de color de cada tipo de dato matemático).
COLOR_ACENTO_INFO = "#1f6aa5"
COLOR_ACENTO_RAICES = "#2fa572"
COLOR_ACENTO_EXTREMOS = "#e6590c"
COLOR_ACENTO_TABLA = "#845ef7"
COLOR_ACENTO_3D = "#12b886"

# ----------------------------------------------------------------------
# Tipografía
# ----------------------------------------------------------------------
FAMILIA_FUENTE = "Segoe UI"        # con fallback automático de Tk/CTk
FAMILIA_FUENTE_MONO = "Consolas"

# ----------------------------------------------------------------------
# Geometría
# ----------------------------------------------------------------------
RADIO_TARJETA = 16
RADIO_TARJETA_PEQUENA = 12
RADIO_BOTON = 10
RADIO_INPUT = 10
PADDING_TARJETA = 20


def fuente(tamano=13, weight="normal", mono=False):
    """Devuelve un CTkFont con la tipografía estándar de la app."""
    familia = FAMILIA_FUENTE_MONO if mono else FAMILIA_FUENTE
    return ctk.CTkFont(family=familia, size=tamano, weight=weight)


def crear_tarjeta(parent, radio=RADIO_TARJETA, color=COLOR_TARJETA,
                   borde=COLOR_BORDE, grosor_borde=1):
    """
    Crea una "tarjeta" (card) blanca con esquinas redondeadas, borde
    suave y una sombra simulada mediante un CTkFrame contenedor de
    color ligeramente más oscuro que asoma un par de píxeles debajo
    y a la derecha de la tarjeta real.

    Devuelve (marco_sombra, tarjeta):
      - marco_sombra: el frame que se debe posicionar con .grid()/.pack()
        en el layout (ocupa el espacio total, incluida la "sombra").
      - tarjeta: el frame blanco donde se agregan los widgets de
        contenido, exactamente igual que antes.
    """
    marco_sombra = ctk.CTkFrame(parent, corner_radius=radio + 2, fg_color=COLOR_SOMBRA)
    tarjeta = ctk.CTkFrame(
        marco_sombra, corner_radius=radio, fg_color=color,
        border_width=grosor_borde, border_color=borde
    )
    tarjeta.pack(fill="both", expand=True, padx=(0, 3), pady=(0, 3))
    return marco_sombra, tarjeta


def estilo_boton_primario():
    """Botón de acción principal: relleno azul, esquinas redondeadas, hover."""
    return dict(
        corner_radius=RADIO_BOTON, height=40,
        fg_color=COLOR_PRIMARIO, hover_color=COLOR_PRIMARIO_HOVER,
        text_color="#FFFFFF", font=fuente(13, "bold"),
    )


def estilo_boton_secundario():
    """Botón secundario: contorno suave sobre fondo blanco, hover gris claro."""
    return dict(
        corner_radius=RADIO_BOTON, height=40,
        fg_color="transparent", hover_color=COLOR_TARJETA_ALT,
        text_color=COLOR_TEXTO_PRIMARIO, border_width=1, border_color=COLOR_BORDE_FUERTE,
        font=fuente(13, "normal"),
    )


def estilo_boton_sidebar(activo=False):
    """Botón de navegación de barra lateral, estilo Notion (fila con hover)."""
    return dict(
        corner_radius=RADIO_BOTON, height=42,
        anchor="w",
        fg_color=COLOR_PRIMARIO_SUAVE if activo else "transparent",
        hover_color=COLOR_TARJETA_ALT if not activo else COLOR_PRIMARIO_SUAVE,
        text_color=COLOR_PRIMARIO if activo else COLOR_TEXTO_PRIMARIO,
        font=fuente(13, "bold" if activo else "normal"),
    )


def estilo_entry():
    """Campo de texto moderno: fondo blanco, borde suave, esquinas redondeadas."""
    return dict(
        corner_radius=RADIO_INPUT, height=40, border_width=1,
        border_color=COLOR_BORDE_FUERTE, fg_color=COLOR_TARJETA_ALT,
        text_color=COLOR_TEXTO_PRIMARIO, font=fuente(13),
    )


def centrar_ventana(ventana, ancho=None, alto=None):
    """
    Centra la ventana en la pantalla del usuario manteniendo sus dimensiones.
    Calcula la posición exacta usando winfo_screenwidth() y winfo_screenheight().
    """
    ventana.update_idletasks()
    if ancho is None:
        ancho = ventana.winfo_width()
        if ancho <= 1:
            from utils.config import WINDOW_WIDTH
            ancho = WINDOW_WIDTH
    if alto is None:
        alto = ventana.winfo_height()
        if alto <= 1:
            from utils.config import WINDOW_HEIGHT
            alto = WINDOW_HEIGHT

    pantalla_w = ventana.winfo_screenwidth()
    pantalla_h = ventana.winfo_screenheight()

    pos_x = max(0, int((pantalla_w - ancho) / 2))
    pos_y = max(0, int((pantalla_h - alto) / 2))

    ventana.geometry(f"{ancho}x{alto}+{pos_x}+{pos_y}")

