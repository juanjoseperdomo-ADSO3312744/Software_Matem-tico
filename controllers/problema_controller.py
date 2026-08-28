"""
problema_controller.py
Controlador que conecta la interfaz "Resolver problema" con el servicio
de Groq (IA) y con el registro del historial (Pasos 8, 9 y 10).
"""

from datetime import datetime
from services.groq_service import GroqService
from models.historial_model import HistorialModel

# MatematicaService (Simulador Inteligente de Funciones) depende de
# SymPy/NumPy. Se importa de forma opcional para que, si esas librerías
# no están instaladas todavía (falta 'pip install -r requirements.txt'),
# el resto del controlador (resolver texto, escanear imagen) siga
# funcionando con normalidad, igual que se hace con cv2/PIL en la
# pantalla del escáner.
try:
    from services.matematica_service import MatematicaService
    _MATEMATICA_DISPONIBLE = True
except ImportError:
    MatematicaService = None
    _MATEMATICA_DISPONIBLE = False


class ProblemaController:

    @staticmethod
    def resolver_y_guardar(usuario, problema_texto):
        """
        Envía el problema a la IA, y si la respuesta es exitosa,
        la guarda automáticamente en el historial.

        Retorna (exito: bool, procedimiento: str, resultado: str, error: str)
        """
        exito, procedimiento, resultado, error = GroqService.resolver_problema(
            problema_texto
        )

        if exito:
            ahora = datetime.now()
            HistorialModel.registrar_consulta(
                usuario=usuario,
                problema=problema_texto.strip(),
                respuesta=f"{procedimiento}\n\nRESULTADO: {resultado}",
                fecha=ahora.strftime("%Y-%m-%d"),
                hora=ahora.strftime("%H:%M:%S"),
            )

        return exito, procedimiento, resultado, error

    @staticmethod
    def resolver_imagen_y_guardar(usuario, imagen_bytes):
        """
        Envía la foto de un problema (tomada con la cámara del celular,
        Paso 8-B) a la IA, y si la respuesta es exitosa, guarda en el
        historial tanto el enunciado detectado como la respuesta.

        Retorna (exito: bool, enunciado: str, procedimiento: str, resultado: str, error: str)
        """
        exito, enunciado, procedimiento, resultado, error = GroqService.resolver_problema_imagen(
            imagen_bytes
        )

        if exito:
            ahora = datetime.now()
            HistorialModel.registrar_consulta(
                usuario=usuario,
                problema=f"[📷 Escaneado] {enunciado.strip()}",
                respuesta=f"{procedimiento}\n\nRESULTADO: {resultado}",
                fecha=ahora.strftime("%Y-%m-%d"),
                hora=ahora.strftime("%H:%M:%S"),
            )

        return exito, enunciado, procedimiento, resultado, error

    @staticmethod
    def obtener_historial(usuario):
        """Retorna el historial de consultas de un usuario."""
        return HistorialModel.obtener_historial_usuario(usuario)

    # ------------------------------------------------------------------
    # NUEVO: Simulador Inteligente de Funciones Matemáticas.
    # Estos métodos se agregan sin modificar los anteriores.
    # ------------------------------------------------------------------
    @staticmethod
    def interpretar_y_analizar(usuario, texto_usuario):
        """
        Botón 'Resolver' del simulador de funciones: interpreta una
        instrucción en lenguaje natural con la IA (detecta la función y
        la operación pedida) y luego analiza la función con SymPy/NumPy
        (MatematicaService), que es quien hace el cálculo matemático real.

        Retorna (exito, funcion, operacion, analisis: dict, error).
        """
        if not _MATEMATICA_DISPONIBLE:
            return False, "", "", {}, (
                "Faltan paquetes para el simulador de funciones. "
                "Ejecuta: pip install -r requirements.txt"
            )

        exito, funcion, operacion, error = GroqService.interpretar_funcion(texto_usuario)
        if not exito:
            return False, "", "", {}, error

        analisis = MatematicaService.analizar_funcion(funcion)
        if "error" in analisis:
            return False, funcion, operacion, {}, analisis["error"]

        ProblemaController._guardar_analisis_en_historial(usuario, funcion, analisis)
        return True, funcion, operacion, analisis, ""

    @staticmethod
    def analizar_funcion_directa(usuario, funcion_texto):
        """
        Botón 'Graficar' del simulador de funciones: analiza directamente
        el texto de la función (sin pasar por la IA de interpretación),
        para cuando el usuario ya escribió la función tal cual.

        Retorna (exito, analisis: dict, error).
        """
        if not _MATEMATICA_DISPONIBLE:
            return False, {}, (
                "Faltan paquetes para el simulador de funciones. "
                "Ejecuta: pip install -r requirements.txt"
            )

        analisis = MatematicaService.analizar_funcion(funcion_texto)
        if "error" in analisis:
            return False, {}, analisis["error"]

        ProblemaController._guardar_analisis_en_historial(usuario, funcion_texto, analisis)
        return True, analisis, ""

    @staticmethod
    def explicar_funcion(funcion_texto, analisis):
        """
        Botón 'Explicar' del simulador de funciones: pide a la IA una
        explicación en palabras a partir de un análisis ya calculado.

        Retorna (exito, explicacion, error).
        """
        return GroqService.explicar_funcion(funcion_texto, analisis)

    @staticmethod
    def _guardar_analisis_en_historial(usuario, funcion_texto, analisis):
        """Guarda un resumen del análisis de la función en el historial,
        siguiendo el mismo patrón usado por resolver_y_guardar."""
        ahora = datetime.now()
        resumen = (
            f"Dominio: {analisis.get('dominio')} | Rango: {analisis.get('rango')} | "
            f"Raíces: {analisis.get('raices')} | Derivada: {analisis.get('derivada')} | "
            f"Integral: {analisis.get('integral')}"
        )
        HistorialModel.registrar_consulta(
            usuario=usuario,
            problema=f"[📈 Función] f(x) = {funcion_texto}",
            respuesta=resumen,
            fecha=ahora.strftime("%Y-%m-%d"),
            hora=ahora.strftime("%H:%M:%S"),
        )
