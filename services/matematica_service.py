"""
matematica_service.py
Servicio de análisis matemático simbólico y numérico para el
Simulador Inteligente de Funciones Matemáticas.

Usa SymPy para el álgebra simbólica (derivadas, integrales, raíces,
dominio, concavidad, intervalos de crecimiento/decrecimiento) y NumPy
para generar la tabla de valores y los datos numéricos de la gráfica.

Estos cálculos son deterministas y exactos (no dependen de la IA), lo
que evita que la IA "invente" un resultado matemático incorrecto. La
IA (ver services/groq_service.py -> interpretar_funcion / explicar_funcion)
se usa solo para (1) interpretar lenguaje natural y extraer la función,
y (2) redactar una explicación en palabras a partir de estos resultados
ya calculados aquí.
"""

import numpy as np
import sympy as sp
from sympy.parsing.sympy_parser import (
    parse_expr, standard_transformations,
    implicit_multiplication_application, convert_xor
)

X = sp.symbols("x", real=True)

_TRANSFORMACIONES = standard_transformations + (
    implicit_multiplication_application, convert_xor
)


class MatematicaService:

    # ------------------------------------------------------------------
    # Parseo de la función escrita por el usuario (o extraída por la IA)
    # ------------------------------------------------------------------
    @staticmethod
    def limpiar_texto_funcion(texto):
        """Normaliza notación común antes de parsear con SymPy."""
        texto = (texto or "").strip()
        texto = texto.replace("²", "^2").replace("³", "^3")
        texto = texto.replace("√", "sqrt")
        texto = texto.replace("ln(", "log(")

        texto_sin_espacios = texto.lower().replace(" ", "")
        for prefijo in ("f(x)=", "y=", "g(x)=", "h(x)="):
            if texto_sin_espacios.startswith(prefijo) and "=" in texto:
                texto = texto.split("=", 1)[1]
                break

        return texto.strip()

    @staticmethod
    def parsear_funcion(texto_funcion):
        """
        Convierte el texto de la función en una expresión SymPy.
        Retorna (exito: bool, expresion_o_None, error: str).
        """
        texto = MatematicaService.limpiar_texto_funcion(texto_funcion)
        if not texto:
            return False, None, "La función no puede estar vacía."

        try:
            expresion = parse_expr(
                texto, transformations=_TRANSFORMACIONES,
                local_dict={"x": X, "e": sp.E, "pi": sp.pi}
            )
        except Exception as error:
            return False, None, f"No se pudo interpretar la función: {error}"

        variables_libres = expresion.free_symbols - {X}
        if variables_libres:
            nombres = ", ".join(str(v) for v in variables_libres)
            return False, None, (
                f"Solo se admiten funciones de una variable (x). "
                f"También se detectó: {nombres}."
            )

        return True, expresion, ""

    # ------------------------------------------------------------------
    # Análisis completo
    # ------------------------------------------------------------------
    @staticmethod
    def analizar_funcion(texto_funcion):
        """
        Análisis matemático completo de f(x): dominio, rango, raíces,
        intersecciones, máximos/mínimos, intervalos de crecimiento y
        decrecimiento, concavidad, puntos críticos, derivada, integral,
        tabla de valores y datos numéricos para graficar.

        Retorna un diccionario con todos los resultados, o
        {'error': '...'} si no se pudo interpretar la función.
        """
        exito, f, error = MatematicaService.parsear_funcion(texto_funcion)
        if not exito:
            return {"error": error}

        resultado = {
            "funcion_texto": str(f),
            "funcion_pretty": sp.pretty(sp.Eq(sp.Function("f")(X), f)),
        }

        # --- Derivada y segunda derivada ---
        try:
            derivada = sp.simplify(sp.diff(f, X))
        except Exception:
            derivada = None
        resultado["derivada"] = f"f'(x) = {derivada}" if derivada is not None else "No se pudo calcular"

        try:
            segunda_derivada = sp.simplify(sp.diff(f, X, 2)) if derivada is not None else None
        except Exception:
            segunda_derivada = None

        # --- Integral indefinida ---
        try:
            integral = sp.simplify(sp.integrate(f, X))
            resultado["integral"] = f"∫f(x)dx = {integral} + C"
        except Exception:
            resultado["integral"] = "No se pudo calcular"

        # --- Dominio ---
        try:
            dominio = sp.calculus.util.continuous_domain(f, X, sp.S.Reals)
            resultado["dominio"] = str(dominio)
        except Exception:
            resultado["dominio"] = "No se pudo determinar automáticamente"

        # --- Raíces (intersección con eje X) ---
        try:
            raices = sp.solve(sp.Eq(f, 0), X)
            raices_reales = [r for r in raices if getattr(r, "is_real", False)]
            resultado["raices"] = (
                [str(r) for r in raices_reales] if raices_reales else ["No tiene raíces reales"]
            )
        except Exception:
            resultado["raices"] = ["No se pudo calcular"]

        # --- Intersección con eje Y ---
        try:
            interseccion_y = sp.simplify(f.subs(X, 0))
            resultado["interseccion_y"] = (
                str(interseccion_y) if interseccion_y.is_real else "No definida en x = 0"
            )
        except Exception:
            resultado["interseccion_y"] = "No definida en x = 0"

        # --- Puntos críticos, máximos y mínimos ---
        maximos, minimos, criticos = [], [], []
        if derivada is not None:
            try:
                puntos_criticos = sp.solve(sp.Eq(derivada, 0), X)
                puntos_criticos = [p for p in puntos_criticos if getattr(p, "is_real", False)]
                for p in puntos_criticos:
                    criticos.append(str(p))
                    try:
                        valor_y = sp.simplify(f.subs(X, p))
                    except Exception:
                        valor_y = "?"
                    if segunda_derivada is not None:
                        try:
                            signo = sp.simplify(segunda_derivada.subs(X, p))
                            if signo.is_real:
                                if signo < 0:
                                    maximos.append(f"({p}, {valor_y})")
                                elif signo > 0:
                                    minimos.append(f"({p}, {valor_y})")
                        except Exception:
                            pass
            except Exception:
                pass

        resultado["puntos_criticos"] = criticos if criticos else ["No tiene puntos críticos reales"]
        resultado["maximos"] = maximos if maximos else ["No se detectaron máximos locales"]
        resultado["minimos"] = minimos if minimos else ["No se detectaron mínimos locales"]

        # --- Intervalos de crecimiento / decrecimiento y concavidad ---
        crecimiento, decrecimiento = MatematicaService._intervalos_monotonia(derivada)
        resultado["crecimiento"] = crecimiento
        resultado["decrecimiento"] = decrecimiento
        resultado["concavidad"] = MatematicaService._intervalos_concavidad(segunda_derivada)

        # --- Rango aproximado (numérico) ---
        resultado["rango"] = MatematicaService._rango_aproximado(f)

        # --- Tabla de valores y datos numéricos para graficar ---
        tabla, datos_x, datos_y = MatematicaService._tabla_y_datos(f)
        resultado["tabla_valores"] = tabla
        resultado["datos_grafica"] = {"x": datos_x, "y": datos_y}

        return resultado

    # ------------------------------------------------------------------
    # Helpers internos
    # ------------------------------------------------------------------
    @staticmethod
    def _intervalos_monotonia(derivada):
        if derivada is None:
            return "No se pudo determinar", "No se pudo determinar"
        try:
            crecientes = sp.solveset(derivada > 0, X, domain=sp.S.Reals)
            decrecientes = sp.solveset(derivada < 0, X, domain=sp.S.Reals)
            return str(crecientes), str(decrecientes)
        except Exception:
            return "No se pudo determinar", "No se pudo determinar"

    @staticmethod
    def _intervalos_concavidad(segunda_derivada):
        if segunda_derivada is None:
            return "No se pudo determinar"
        try:
            arriba = sp.solveset(segunda_derivada > 0, X, domain=sp.S.Reals)
            abajo = sp.solveset(segunda_derivada < 0, X, domain=sp.S.Reals)
            return f"Cóncava hacia arriba en {arriba} | Cóncava hacia abajo en {abajo}"
        except Exception:
            return "No se pudo determinar"

    @staticmethod
    def _rango_aproximado(f, ventana=10, puntos=800):
        try:
            f_num = sp.lambdify(X, f, modules=["numpy"])
            xs = np.linspace(-ventana, ventana, puntos)
            with np.errstate(all="ignore"):
                ys = f_num(xs)
            ys = np.asarray(ys, dtype=complex)
            ys_reales = ys.real[(np.abs(ys.imag) < 1e-9) & np.isfinite(ys.real)]
            if ys_reales.size == 0:
                return "No se pudo determinar"
            return (
                f"Aproximadamente [{ys_reales.min():.2f}, {ys_reales.max():.2f}] "
                f"(estimado para x en [-{ventana}, {ventana}])"
            )
        except Exception:
            return "No se pudo determinar"

    @staticmethod
    def _tabla_y_datos(f, valores_tabla=range(-5, 6), ventana_grafica=10, puntos_grafica=400):
        try:
            f_num = sp.lambdify(X, f, modules=["numpy"])
        except Exception:
            return [], [], []

        tabla = []
        for valor in valores_tabla:
            try:
                y = complex(f_num(valor))
                if abs(y.imag) > 1e-9 or not np.isfinite(y.real):
                    tabla.append((valor, "no definido"))
                else:
                    tabla.append((valor, round(float(y.real), 4)))
            except Exception:
                tabla.append((valor, "no definido"))

        datos_x, datos_y = [], []
        try:
            xs = np.linspace(-ventana_grafica, ventana_grafica, puntos_grafica)
            with np.errstate(all="ignore"):
                ys = f_num(xs)
            ys = np.asarray(ys, dtype=complex)
            for xv, yv in zip(xs, ys):
                datos_x.append(float(xv))
                if abs(yv.imag) < 1e-9 and np.isfinite(yv.real):
                    datos_y.append(float(yv.real))
                else:
                    datos_y.append(float("nan"))
        except Exception:
            pass

        return tabla, datos_x, datos_y
