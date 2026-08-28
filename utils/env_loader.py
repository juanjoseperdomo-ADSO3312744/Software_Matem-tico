"""
env_loader.py
Carga variables de entorno desde un archivo .env ubicado en la raíz
del proyecto, para que config.py pueda leer GROQ_API_KEY sin exponerla
en el código fuente.

Uso:
    Crear un archivo llamado ".env" en la raíz del proyecto con:
        GROQ_API_KEY=tu_clave_aqui

    Este módulo se importa automáticamente antes que config.py
    (ver main.py) para que la variable quede disponible con
    os.environ.get("GROQ_API_KEY").
"""

import os
import sys

# Misma lógica que utils/config.py: en modo empaquetado (.exe), la base
# es la carpeta del ejecutable; en desarrollo, la raíz del proyecto.
if getattr(sys, "frozen", False):
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

ENV_PATH = os.path.join(BASE_DIR, ".env")


def cargar_env(ruta=ENV_PATH):
    """Lee un archivo .env simple (clave=valor por línea) y lo carga
    en os.environ si las variables aún no existen."""
    if not os.path.exists(ruta):
        return

    with open(ruta, "r", encoding="utf-8") as archivo:
        for linea in archivo:
            linea = linea.strip()
            if not linea or linea.startswith("#") or "=" not in linea:
                continue
            clave, valor = linea.split("=", 1)
            clave = clave.strip()
            valor = valor.strip().strip('"').strip("'")
            os.environ.setdefault(clave, valor)
