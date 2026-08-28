"""
auth_controller.py
Controlador de autenticación: registro e inicio de sesión (Paso 6).
Usa hashlib para no guardar contraseñas en texto plano.
"""

import hashlib
from models.usuario_model import UsuarioModel


def _hash_contrasena(contrasena):
    """Convierte la contraseña en un hash SHA-256 antes de guardarla."""
    return hashlib.sha256(contrasena.encode("utf-8")).hexdigest()


class AuthController:

    @staticmethod
    def registrar(nombre, usuario, contrasena):
        """
        Registra un nuevo usuario.
        Retorna (exito: bool, mensaje: str)
        """
        if not nombre or not usuario or not contrasena:
            return False, "Todos los campos son obligatorios."

        if UsuarioModel.existe_usuario(usuario):
            return False, "Ese nombre de usuario ya está registrado."

        contrasena_hash = _hash_contrasena(contrasena)
        exito = UsuarioModel.crear_usuario(nombre, usuario, contrasena_hash)

        if exito:
            return True, "Usuario registrado correctamente."
        return False, "No se pudo registrar el usuario. Intenta de nuevo."

    @staticmethod
    def iniciar_sesion(usuario, contrasena):
        """
        Valida las credenciales.
        Retorna (exito: bool, mensaje: str)
        """
        if not usuario or not contrasena:
            return False, "Debes ingresar usuario y contraseña."

        datos_usuario = UsuarioModel.obtener_por_usuario(usuario)

        if datos_usuario is None:
            return False, "El usuario no existe."

        _, nombre, usuario_bd, contrasena_hash_bd = datos_usuario

        if _hash_contrasena(contrasena) != contrasena_hash_bd:
            return False, "Contraseña incorrecta."

        return True, f"Bienvenido, {nombre}."
