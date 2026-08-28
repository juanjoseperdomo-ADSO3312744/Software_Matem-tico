"""
usuario_model.py
Modelo de datos para la tabla 'usuarios'.
Contiene las operaciones CRUD básicas relacionadas con usuarios.
"""

from database.db_connection import obtener_conexion


class UsuarioModel:

    @staticmethod
    def crear_usuario(nombre, usuario, contrasena_hash):
        """Inserta un nuevo usuario. Retorna True si fue exitoso,
        False si el usuario ya existe (duplicado)."""
        conexion = obtener_conexion()
        cursor = conexion.cursor()
        try:
            cursor.execute(
                "INSERT INTO usuarios (nombre, usuario, contrasena) VALUES (?, ?, ?)",
                (nombre, usuario, contrasena_hash)
            )
            conexion.commit()
            return True
        except Exception as error:
            # Captura, por ejemplo, IntegrityError por usuario duplicado
            print(f"[ERROR] No se pudo crear el usuario: {error}")
            return False
        finally:
            conexion.close()

    @staticmethod
    def obtener_por_usuario(usuario):
        """Busca un usuario por su nombre de usuario.
        Retorna una tupla (id, nombre, usuario, contrasena) o None."""
        conexion = obtener_conexion()
        cursor = conexion.cursor()
        cursor.execute(
            "SELECT id, nombre, usuario, contrasena FROM usuarios WHERE usuario = ?",
            (usuario,)
        )
        resultado = cursor.fetchone()
        conexion.close()
        return resultado

    @staticmethod
    def existe_usuario(usuario):
        """Retorna True si el nombre de usuario ya está registrado."""
        return UsuarioModel.obtener_por_usuario(usuario) is not None
