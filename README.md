# Software Matemático Inteligente (con IA)

Aplicación de escritorio desarrollada en Python + CustomTkinter que permite
plantear problemas matemáticos de nivel intermedio y obtener su solución
mediante la API de Groq, mostrando el procedimiento y el resultado, y
guardando un historial de consultas en SQLite.

**Programa:** Análisis y Desarrollo de Software (ADSO) — Ficha 3312744
**Instructivo:** No. 1 — Estudio de caso (CGDSS)

## Estructura del proyecto

```
SoftwareMatematicoIA
├── database/        # Conexión y creación de la BD SQLite
├── interfaces/       # Pantallas de CustomTkinter (vistas)
├── controllers/       # Lógica entre interfaces, modelos y servicios
├── models/           # Acceso a datos (tablas usuarios / historial)
├── services/          # Consumo de la API de Groq (IA)
├── utils/             # Configuración y carga de variables de entorno
├── images/             # Recursos gráficos (logo, íconos)
├── docs/                # Documento técnico y manual de usuario
├── executable/          # Ejecutable .exe generado con PyInstaller
└── main.py               # Punto de entrada de la aplicación
```

## Instalación

1. Crea un entorno virtual (recomendado):
   ```
   python -m venv venv
   venv\Scripts\activate      (Windows)
   ```

2. Instala las dependencias:
   ```
   pip install -r requirements.txt
   ```

3. Configura tu API Key de Groq:
   - Copia `.env.example` como `.env`
   - Consigue tu clave gratis en https://console.groq.com/keys
   - Pega tu clave en el archivo `.env`

4. Ejecuta la aplicación:
   ```
   python main.py
   ```

## Escanear un problema con la cámara del celular (Paso 8-B)

Además de escribir el problema, ahora se puede **fotografiarlo** con la
cámara del celular conectado al PC por cable USB. La app usa la cámara
como si fuera cualquier webcam (a través de OpenCV), así que el celular
debe configurarse primero para "aparecer" como una cámara del sistema:

1. Conecta el celular al PC con el cable USB.
2. Instala en el celular una app que exponga su cámara como webcam por
   USB, por ejemplo:
   - **DroidCam** (Android/iOS) — modo de conexión "USB".
   - **Iriun Webcam** (Android/iOS).
   - En Windows 11, la función de cámara de **Enlace a tu Celular /
     Phone Link** también sirve como alternativa.
3. Instala el driver/cliente de escritorio de esa misma app en el PC
   (lo piden DroidCam e Iriun) y deja la app corriendo.
4. Abre **Software Matemático Inteligente → Escanear problema (cámara)**,
   pulsa **"Buscar cámaras"**, elige la que corresponde al celular
   (normalmente no es la "Cámara 0", que suele ser la webcam del PC) y
   pulsa **"Conectar cámara"**.
5. Enfoca el problema escrito, pulsa **"Capturar foto"** y luego
   **"Resolver con esta foto"**. La IA transcribe el enunciado y
   devuelve procedimiento y resultado, igual que en el modo de texto,
   y también queda guardado en el historial.

Esta funcionalidad usa un modelo de Groq con soporte de visión
(`qwen/qwen3.6-27b`, configurable en `utils/config.py`) y requiere las
librerías `opencv-python` y `pillow` (ya incluidas en
`requirements.txt`).

## Generar el ejecutable (.exe)

Ejecuta el script incluido (desde Windows, con el entorno virtual activado):

```
build_exe.bat
```

Esto genera el ícono, empaqueta el `.exe` y arma automáticamente la carpeta
`dist/SoftwareMatematicoIA/` con el ejecutable + `images/` + `database/` +
`.env` juntos (necesarios para que la app funcione y para que tu historial
y usuarios persistan entre una ejecución y otra). Copia esa carpeta completa
a `executable/` para la entrega final.

Si prefieres ejecutar el comando manualmente:

```
pyinstaller --noconfirm --onefile --windowed --name SoftwareMatematicoIA --icon "images\icono.ico" main.py
```

En ese caso, recuerda copiar tú mismo las carpetas `images/`, `database/`
(vacía) y tu archivo `.env` junto al `.exe` generado en `dist/`.


