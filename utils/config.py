"""
config.py
Configuración centralizada del proyecto SoftwareMatematicoIA.

IMPORTANTE:
No se debe escribir la API Key directamente en el código.
Se recomienda usar un archivo .env (ver utils/env_loader.py) o una
variable de entorno del sistema operativo.
"""

import os
import sys


def _calcular_base_dir():
    """Determina la carpeta base del proyecto.
    - En desarrollo (python main.py): la carpeta raíz del proyecto
      (dos niveles arriba de este archivo, utils/config.py).
    - Empaquetado con PyInstaller (.exe): la carpeta donde está el
      ejecutable. Esto es clave para que 'images/', 'database/' y el
      archivo '.env' se lean y escriban junto al .exe (de forma
      persistente) y no dentro de la carpeta temporal que PyInstaller
      crea y borra en cada ejecución (sys._MEIPASS).
    """
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


# --- Rutas base del proyecto ---
BASE_DIR = _calcular_base_dir()
DATABASE_DIR = os.path.join(BASE_DIR, "database")
IMAGES_DIR = os.path.join(BASE_DIR, "images")
DOCS_DIR = os.path.join(BASE_DIR, "docs")

DATABASE_PATH = os.path.join(DATABASE_DIR, "software_matematico.db")

# --- Ícono de la aplicación (barra de tareas y esquina de la ventana) ---
ICONO_ICO_PATH = os.path.join(IMAGES_DIR, "icono.ico")   # usado en Windows
ICONO_PNG_PATH = os.path.join(IMAGES_DIR, "icono.png")   # respaldo multiplataforma

# --- Configuración de la API de Groq ---
# La clave se lee desde la variable de entorno GROQ_API_KEY.
# Nunca subas tu API Key real a un repositorio público.
GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "")
GROQ_MODEL = "qwen/qwen3.6-27b" # Modelo recomendado para razonamiento matemático
# Modelo multimodal (texto + imagen) usado por el escáner de problemas con
# cámara (Paso 8-B). Debe ser un modelo de Groq con soporte de visión.
GROQ_VISION_MODEL = "qwen/qwen3.6-27b"
GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"

# --- Configuración del escáner por cámara (celular conectado por USB) ---
# Cantidad de índices de cámara que se probarán al buscar dispositivos
# conectados (0 = cámara del PC, 1, 2... = cámaras externas/celular).
CAMARA_INDICES_A_PROBAR = 5
CAMARA_ANCHO_PREVIEW = 480
CAMARA_ALTO_PREVIEW = 360

# --- Configuración general de la app ---
APP_NAME = "Software Matemático Inteligente"
APP_VERSION = "1.0.0"
WINDOW_WIDTH = 1320
WINDOW_HEIGHT = 820

# --- Tema visual de CustomTkinter ---
CTK_APPEARANCE_MODE = "System"   # "System", "Dark", "Light"
CTK_COLOR_THEME = "blue"         # "blue", "green", "dark-blue"
