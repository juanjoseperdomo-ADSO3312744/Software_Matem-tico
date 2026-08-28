"""
main.py
Punto de entrada del proyecto SoftwareMatematicoIA.

Flujo de arranque:
1. Carga las variables de entorno (.env -> GROQ_API_KEY).
2. Inicializa la base de datos SQLite (crea tablas si no existen).
3. Lanza la ventana principal de la aplicación.
"""

from utils.env_loader import cargar_env
cargar_env()  # Debe ejecutarse ANTES de importar config/servicios que usan la API Key

from database.db_connection import inicializar_base_datos
from interfaces.app import App


def main():
    inicializar_base_datos()
    app = App()
    app.mainloop()


if __name__ == "__main__":
    main()
