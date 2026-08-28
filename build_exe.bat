@echo off
REM ============================================================
REM  build_exe.bat
REM  Genera el ejecutable de Software Matematico Inteligente,
REM  con el icono "fx" aplicado y la carpeta de entrega lista
REM  para distribuir (dist/SoftwareMatematicoIA/).
REM
REM  Ejecutar este archivo DESDE LA RAIZ DEL PROYECTO, con el
REM  entorno virtual activado (mismo lugar donde esta main.py).
REM ============================================================

echo.
echo === Limpiando compilaciones anteriores ===
rmdir /s /q build 2>nul
rmdir /s /q dist 2>nul
del /q SoftwareMatematicoIA.spec 2>nul

echo.
echo === Generando el ejecutable (esto puede tardar unos minutos) ===
pyinstaller --noconfirm --onefile --windowed ^
  --name SoftwareMatematicoIA ^
  --icon "images\icono.ico" ^
  --add-data "images;images" ^
  main.py

if not exist "dist\SoftwareMatematicoIA.exe" (
    echo.
    echo *** ERROR: no se genero el ejecutable. Revisa el mensaje anterior. ***
    pause
    exit /b 1
)

echo.
echo === Armando la carpeta de entrega en dist\SoftwareMatematicoIA ===
mkdir "dist\SoftwareMatematicoIA" 2>nul
move /y "dist\SoftwareMatematicoIA.exe" "dist\SoftwareMatematicoIA\" >nul

REM La base de datos y las imagenes deben quedar JUNTO al .exe (no
REM empaquetadas por dentro), para que los datos del usuario (login,
REM historial) persistan entre una ejecucion y otra.
xcopy /e /i /y "images" "dist\SoftwareMatematicoIA\images" >nul
mkdir "dist\SoftwareMatematicoIA\database" 2>nul

REM Copia tu .env real (con tu API Key) junto al ejecutable.
REM Si no existe todavia, se copia la plantilla para que la completes.
if exist ".env" (
    copy /y ".env" "dist\SoftwareMatematicoIA\.env" >nul
) else (
    copy /y ".env.example" "dist\SoftwareMatematicoIA\.env" >nul
    echo.
    echo *** Recuerda abrir dist\SoftwareMatematicoIA\.env y poner tu API Key real ***
)

echo.
echo ============================================================
echo  LISTO. Tu aplicacion esta en:
echo  dist\SoftwareMatematicoIA\SoftwareMatematicoIA.exe
echo.
echo  Para entregar o mover el programa a otro PC, copia COMPLETA
echo  la carpeta dist\SoftwareMatematicoIA (el .exe solo, sin la
echo  carpeta images y el .env de al lado, no va a funcionar).
echo ============================================================
echo.
pause
