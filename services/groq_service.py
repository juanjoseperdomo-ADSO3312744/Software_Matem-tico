"""
groq_service.py
Servicio encargado de consumir la API de Groq (Paso 9 del instructivo)
para resolver problemas matemáticos de segundo nivel.

Requiere la librería 'requests' (incluida en requirements.txt).
"""

import base64
import json
import requests
from utils.config import GROQ_API_KEY, GROQ_API_URL, GROQ_MODEL, GROQ_VISION_MODEL

# --- Prompt del "Simulador Inteligente de Funciones Matemáticas" ---
# Este prompt es nuevo (no reemplaza a ningún otro) y se usa solo para
# interpretar instrucciones en lenguaje natural sobre funciones f(x)
# (ej. "grafica x^2+3x+2", "encuentra las raíces de x^2-4") y extraer
# de ahí la función y la operación solicitada. Los cálculos matemáticos
# en sí los hace MatematicaService (SymPy), no la IA, para que sean
# exactos.
PROMPT_SISTEMA_INTENCION_FUNCION = (
    "Eres un asistente que interpreta solicitudes de estudiantes sobre "
    "funciones matemáticas de una sola variable (x). A partir del texto "
    "del usuario debes responder EXCLUSIVAMENTE con un JSON válido (sin "
    "texto adicional, sin comentarios, sin bloques de markdown) con "
    "exactamente esta forma:\n"
    '{"funcion": "<la función matemática en notación estándar de Python, '
    'ej. x**2+3*x+2>", "operacion": "<una de: graficar, raices, derivada, '
    'integral, dominio, rango, maximos_minimos, explicar, '
    'analisis_completo>"}\n'
    "Reglas:\n"
    "- Usa siempre '**' para potencias y escribe las multiplicaciones "
    "explícitas con '*' (ej. '3*x', no '3x') en el campo 'funcion'.\n"
    "- Si el usuario solo escribió una función sin pedir una operación "
    "puntual (ej. 'x^2-4'), usa operacion='analisis_completo'.\n"
    "- Si pide graficar o dibujar, usa 'graficar'. Si pide raíces, ceros "
    "o intersecciones con el eje X, usa 'raices'. Si pide la derivada, "
    "usa 'derivada'. Si pide la integral o antiderivada, usa 'integral'. "
    "Si pide que le expliques la función o su comportamiento, usa "
    "'explicar'.\n"
    "- Si el usuario no menciona ninguna función matemática reconocible, "
    "deja \"funcion\": \"\"."
)

# Prompt de sistema: le indica a la IA cómo debe responder.
# Se le pide un formato separado en "Procedimiento" y "Resultado"
# para poder mostrarlo organizado en la interfaz (Paso 8).
PROMPT_SISTEMA = (
    "Eres un tutor de matemáticas para estudiantes de un programa técnico. "
    "Responde SIEMPRE y EXCLUSIVAMENTE en español claro y sencillo. "
    "Nunca respondas en inglés. "
    "Cuando recibas un problema matemático, responde SIEMPRE con dos "
    "secciones claramente tituladas exactamente así:\n"
    "PROCEDIMIENTO:\n<explicación paso a paso, clara y breve>\n"
    "RESULTADO:\n<el resultado final, directo y sin texto adicional>"
)

# Prompt para el modo "escanear con cámara" (Paso 8-B): además de resolver,
# se le pide transcribir primero el enunciado que detecta en la foto, para
# poder guardarlo en el historial igual que si el usuario lo hubiera escrito.
PROMPT_SISTEMA_IMAGEN = (
    "Eres un tutor de matemáticas para estudiantes de un programa técnico. "
    "Responde SIEMPRE y EXCLUSIVAMENTE en español. "
    "Nunca respondas en inglés. "
    "Vas a recibir la foto de un problema matemático escrito a mano o "
    "impreso, tomada con la cámara de un celular. Primero identifica "
    "ÚNICAMENTE la operación u expresión matemática que aparece en la "
    "imagen y luego resuélvela. Responde SIEMPRE con tres secciones "
    "tituladas exactamente así:\n"
    "ENUNCIADO:\n<escribe SOLO la operación/expresión matemática tal como "
    "aparece en la imagen, en forma corta y simbólica, SIN frases de "
    "contexto ni texto adicional. Ejemplos válidos: '24 + 15', '√144', "
    "'(3/4) + (1/2)', '2x + 5 = 15', '35% de 200'>\n"
    "PROCEDIMIENTO:\n<explicación paso a paso, clara y breve, que termine "
    "explicando cómo se llega al resultado final>\n"
    "RESULTADO:\n<el resultado final, directo y sin texto adicional>\n"
    "Si la imagen no contiene un problema matemático legible, responde "
    "ENUNCIADO:\nNO_DETECTADO\nPROCEDIMIENTO:\n-\nRESULTADO:\n-"
)


class GroqService:

    @staticmethod
    def resolver_problema(problema_texto):
        """
        Envía el problema matemático a la API de Groq y retorna una
        tupla (exito: bool, procedimiento: str, resultado: str, error: str)

        Maneja los errores que pide el instructivo (Paso 12/13):
        error de conexión, error de la API, respuesta inesperada.
        """
        if not GROQ_API_KEY:
            return False, "", "", (
                "No se encontró la API Key de Groq. Verifica tu archivo .env "
                "(copia .env.example como .env y coloca tu clave)."
            )

        if not problema_texto or not problema_texto.strip():
            return False, "", "", "El problema no puede estar vacío."

        headers = {
            "Authorization": f"Bearer {GROQ_API_KEY}",
            "Content-Type": "application/json"
        }

        cuerpo = {
            "model": GROQ_MODEL,
            "messages": [
                {"role": "system", "content": PROMPT_SISTEMA},
                {"role": "user", "content": problema_texto.strip()}
            ],
            "temperature": 0.2,
            "reasoning_format": "hidden",
            "max_tokens": 3000
        }

        try:
            respuesta = requests.post(
                GROQ_API_URL, headers=headers, json=cuerpo, timeout=30
            )
            respuesta.raise_for_status()
            datos = respuesta.json()

            contenido = datos["choices"][0]["message"]["content"]
            procedimiento, resultado = GroqService._separar_respuesta(contenido)
            return True, procedimiento, resultado, ""

        except requests.exceptions.ConnectionError:
            return False, "", "", "Error de conexión a Internet. Verifica tu red."
        except requests.exceptions.Timeout:
            return False, "", "", "La API tardó demasiado en responder. Intenta de nuevo."
        except requests.exceptions.HTTPError as error:
            return False, "", "", f"Error de la API de Groq: {error}"
        except (KeyError, IndexError):
            return False, "", "", "La API devolvió una respuesta inesperada."
        except Exception as error:
            return False, "", "", f"Error inesperado: {error}"

    @staticmethod
    def resolver_problema_imagen(imagen_bytes):
        """
        Envía la foto de un problema matemático (capturada con la cámara
        del celular conectado por USB, Paso 8-B) a la API de Groq usando
        un modelo con soporte de visión, y retorna una tupla
        (exito: bool, enunciado: str, procedimiento: str, resultado: str, error: str)

        Reutiliza el mismo manejo de errores del método de texto
        (Paso 12/13: conexión, API, respuesta inesperada).
        """
        if not GROQ_API_KEY:
            return False, "", "", "", (
                "No se encontró la API Key de Groq. Verifica tu archivo .env "
                "(copia .env.example como .env y coloca tu clave)."
            )

        if not imagen_bytes:
            return False, "", "", "", "No se capturó ninguna foto para analizar."

        imagen_base64 = base64.b64encode(imagen_bytes).decode("utf-8")

        headers = {
            "Authorization": f"Bearer {GROQ_API_KEY}",
            "Content-Type": "application/json"
        }

        cuerpo = {
            "model": GROQ_VISION_MODEL,
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": PROMPT_SISTEMA_IMAGEN},
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{imagen_base64}"
                            }
                        }
                    ]
                }
            ],
            "temperature": 0.2,
            "reasoning_format": "hidden",
            "max_tokens": 3000
        }

        try:
            respuesta = requests.post(
                GROQ_API_URL, headers=headers, json=cuerpo, timeout=45
            )
            respuesta.raise_for_status()
            datos = respuesta.json()

            contenido = datos["choices"][0]["message"]["content"]
            enunciado, procedimiento, resultado = GroqService._separar_respuesta_imagen(contenido)

            if enunciado.strip().upper() == "NO_DETECTADO":
                return False, "", "", "", (
                    "No se detectó un problema matemático legible en la foto. "
                    "Acerca más la cámara y procura buena iluminación."
                )

            return True, enunciado, procedimiento, resultado, ""

        except requests.exceptions.ConnectionError:
            return False, "", "", "", "Error de conexión a Internet. Verifica tu red."
        except requests.exceptions.Timeout:
            return False, "", "", "", "La API tardó demasiado en responder. Intenta de nuevo."
        except requests.exceptions.HTTPError as error:
            return False, "", "", "", f"Error de la API de Groq: {error}"
        except (KeyError, IndexError):
            return False, "", "", "", "La API devolvió una respuesta inesperada."
        except Exception as error:
            return False, "", "", "", f"Error inesperado: {error}"

    @staticmethod
    def _separar_respuesta_imagen(contenido):
        """Divide la respuesta de la IA (modo imagen) en 'enunciado',
        'procedimiento' y 'resultado' según las etiquetas del prompt."""
        enunciado, resto = "", contenido

        if "ENUNCIADO:" in contenido and "PROCEDIMIENTO:" in contenido:
            partes = contenido.split("PROCEDIMIENTO:", 1)
            enunciado = partes[0].replace("ENUNCIADO:", "").strip()
            resto = "PROCEDIMIENTO:" + partes[1]

        procedimiento, resultado = GroqService._separar_respuesta(resto)
        return enunciado, procedimiento, resultado

    @staticmethod
    def _separar_respuesta(contenido):
        """Divide el texto de la IA en 'procedimiento' y 'resultado'
        según las etiquetas definidas en el prompt del sistema."""
        procedimiento = contenido
        resultado = ""

        if "RESULTADO:" in contenido:
            partes = contenido.split("RESULTADO:")
            procedimiento = partes[0].replace("PROCEDIMIENTO:", "").strip()
            resultado = partes[1].strip()

        return procedimiento, resultado

    # ------------------------------------------------------------------
    # NUEVO: Simulador Inteligente de Funciones Matemáticas.
    # Estos métodos se agregan sin modificar los anteriores.
    # ------------------------------------------------------------------
    @staticmethod
    def interpretar_funcion(texto_usuario):
        """
        Usa la IA para interpretar una instrucción en lenguaje natural
        sobre una función matemática (ej. "grafica x^2+3x+2", "encuentra
        las raíces de x^2-4") y extraer (a) la función y (b) la operación
        solicitada.

        Retorna (exito: bool, funcion: str, operacion: str, error: str).
        Los cálculos matemáticos NO se hacen aquí; los hace
        MatematicaService (SymPy) a partir de la función extraída, para
        que el resultado sea exacto y no dependa de la IA.
        """
        if not GROQ_API_KEY:
            return False, "", "", (
                "No se encontró la API Key de Groq. Verifica tu archivo .env "
                "(copia .env.example como .env y coloca tu clave)."
            )

        if not texto_usuario or not texto_usuario.strip():
            return False, "", "", "Escribe una función o una instrucción."

        headers = {
            "Authorization": f"Bearer {GROQ_API_KEY}",
            "Content-Type": "application/json"
        }

        cuerpo = {
            "model": GROQ_MODEL,
            "messages": [
                {"role": "system", "content": PROMPT_SISTEMA_INTENCION_FUNCION},
                {"role": "user", "content": texto_usuario.strip()}
            ],
            "temperature": 0.1,
            "reasoning_format": "hidden",
            "max_tokens": 3000
        }

        try:
            respuesta = requests.post(
                GROQ_API_URL, headers=headers, json=cuerpo, timeout=30
            )
            respuesta.raise_for_status()
            datos = respuesta.json()
            contenido = datos["choices"][0]["message"]["content"].strip()

            # La IA a veces envuelve el JSON en bloques ```json ... ```
            # aunque se le pida que no lo haga; lo limpiamos por seguridad.
            contenido = contenido.strip()
            if contenido.startswith("```"):
                contenido = contenido.strip("`")
                if contenido.lower().startswith("json"):
                    contenido = contenido[4:]
                contenido = contenido.strip()

            info = json.loads(contenido)
            funcion = str(info.get("funcion", "")).strip()
            operacion = str(info.get("operacion", "analisis_completo")).strip().lower()

            if not funcion:
                return False, "", "", (
                    "No se detectó ninguna función matemática en el texto. "
                    "Intenta algo como 'grafica x^2+3x+2'."
                )

            return True, funcion, operacion, ""

        except requests.exceptions.ConnectionError:
            return False, "", "", "Error de conexión a Internet. Verifica tu red."
        except requests.exceptions.Timeout:
            return False, "", "", "La API tardó demasiado en responder. Intenta de nuevo."
        except requests.exceptions.HTTPError as error:
            return False, "", "", f"Error de la API de Groq: {error}"
        except (KeyError, IndexError, json.JSONDecodeError):
            return False, "", "", "La IA devolvió una respuesta inesperada al interpretar la función."
        except Exception as error:
            return False, "", "", f"Error inesperado: {error}"

    @staticmethod
    def explicar_funcion(funcion_texto, analisis):
        """
        Pide a la IA una explicación en palabras sencillas de la función,
        usando los resultados YA CALCULADOS por MatematicaService (para
        que la IA no invente ni contradiga ningún valor matemático).

        Retorna (exito: bool, explicacion: str, error: str).
        """
        if not GROQ_API_KEY:
            return False, "", (
                "No se encontró la API Key de Groq. Verifica tu archivo .env "
                "(copia .env.example como .env y coloca tu clave)."
            )

        resumen = (
            f"Función: f(x) = {funcion_texto}\n"
            f"Dominio: {analisis.get('dominio')}\n"
            f"Rango: {analisis.get('rango')}\n"
            f"Raíces: {analisis.get('raices')}\n"
            f"Intersección con eje Y: {analisis.get('interseccion_y')}\n"
            f"Derivada: {analisis.get('derivada')}\n"
            f"Integral: {analisis.get('integral')}\n"
            f"Máximos: {analisis.get('maximos')}\n"
            f"Mínimos: {analisis.get('minimos')}\n"
            f"Creciente en: {analisis.get('crecimiento')}\n"
            f"Decreciente en: {analisis.get('decrecimiento')}\n"
            f"Concavidad: {analisis.get('concavidad')}\n"
        )

        headers = {
            "Authorization": f"Bearer {GROQ_API_KEY}",
            "Content-Type": "application/json"
        }

        cuerpo = {
            "model": GROQ_MODEL,
            "messages": [
                {"role": "system", "content": (
                    "Eres un tutor de matemáticas para estudiantes. "
                    "Responde SIEMPRE y EXCLUSIVAMENTE en español. "
                    "Nunca respondas en inglés. "
                    "Utiliza un lenguaje claro, sencillo y fácil de entender. "
                    "Vas a recibir una función y sus propiedades YA CALCULADAS. "
                    "No las recalcules ni las contradigas; tómalas como ciertas. "
                    "Explica en 4 a 6 líneas qué significa esta función y su "
                    "comportamiento: su forma general, dónde crece y decrece, "
                    "dónde tiene máximos o mínimos, y qué representan su "
                    "derivada y su integral."
                )},
                {"role": "user", "content": resumen}
            ],
            "temperature": 0.4,
            "reasoning_format": "hidden",
            "max_tokens": 3000
        }

        try:
            respuesta = requests.post(
                GROQ_API_URL, headers=headers, json=cuerpo, timeout=30
            )
            respuesta.raise_for_status()
            datos = respuesta.json()
            explicacion = datos["choices"][0]["message"]["content"].strip()
            return True, explicacion, ""

        except requests.exceptions.ConnectionError:
            return False, "", "Error de conexión a Internet. Verifica tu red."
        except requests.exceptions.Timeout:
            return False, "", "La API tardó demasiado en responder. Intenta de nuevo."
        except requests.exceptions.HTTPError as error:
            return False, "", f"Error de la API de Groq: {error}"
        except (KeyError, IndexError):
            return False, "", "La API devolvió una respuesta inesperada."
        except Exception as error:
            return False, "", f"Error inesperado: {error}"
