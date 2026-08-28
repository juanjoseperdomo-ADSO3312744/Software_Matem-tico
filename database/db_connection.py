"""
db_connection.py
Gestiona la conexión a la base de datos SQLite y la creación automática
de las tablas 'usuarios' e 'historial' (Paso 3 y Paso 5 del instructivo).
"""

import sqlite3
import os
from utils.config import DATABASE_PATH, DATABASE_DIR


def obtener_conexion():
    """Retorna una conexión a la base de datos SQLite.
    Crea la carpeta 'database' si no existe."""
    os.makedirs(DATABASE_DIR, exist_ok=True)
    conexion = sqlite3.connect(DATABASE_PATH)
    conexion.execute("PRAGMA foreign_keys = ON")
    return conexion


def inicializar_base_datos():
    """Crea las tablas necesarias si no existen todavía.
    Se debe llamar una sola vez al iniciar la aplicación (main.py)."""
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    # Tabla Usuarios
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            usuario TEXT NOT NULL UNIQUE,
            contrasena TEXT NOT NULL
        )
    """)

    # Tabla Historial (relacionada con usuarios mediante llave foránea)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS historial (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario TEXT NOT NULL,
            problema TEXT NOT NULL,
            respuesta TEXT NOT NULL,
            fecha TEXT NOT NULL,
            hora TEXT NOT NULL,
            FOREIGN KEY (usuario) REFERENCES usuarios (usuario)
        )
    """)

    conexion.commit()
    conexion.close()
    print("[OK] Base de datos inicializada correctamente en:", DATABASE_PATH)


if __name__ == "__main__":
    # Permite ejecutar este archivo directamente para probar
    # la creación de la base de datos (Paso 5: verificar que se
    # cree automáticamente y se creen las tablas).
    inicializar_base_datos()
