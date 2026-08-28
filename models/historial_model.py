"""
historial_model.py
Modelo de datos para la tabla 'historial'.
Registra y consulta las consultas matemáticas realizadas por cada usuario.
"""

from database.db_connection import obtener_conexion


class HistorialModel:

    @staticmethod
    def registrar_consulta(usuario, problema, respuesta, fecha, hora):
        """Guarda una nueva consulta en el historial (Paso 10)."""
        conexion = obtener_conexion()
        cursor = conexion.cursor()
        cursor.execute(
            """INSERT INTO historial (usuario, problema, respuesta, fecha, hora)
               VALUES (?, ?, ?, ?, ?)""",
            (usuario, problema, respuesta, fecha, hora)
        )
        conexion.commit()
        conexion.close()

    @staticmethod
    def obtener_historial_usuario(usuario):
        """Retorna todas las consultas de un usuario, más recientes primero
        (Paso 11: mostrar el historial)."""
        conexion = obtener_conexion()
        cursor = conexion.cursor()
        cursor.execute(
            """SELECT id, problema, respuesta, fecha, hora
               FROM historial
               WHERE usuario = ?
               ORDER BY id DESC""",
            (usuario,)
        )
        resultados = cursor.fetchall()
        conexion.close()
        return resultados
