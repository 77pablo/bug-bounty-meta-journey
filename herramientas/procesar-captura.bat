@echo off
REM Procesa una captura de Burp: sanea + analiza en un solo paso.
REM Uso: procesar-captura.bat capturas\grant-acceso-raw.txt

if "%~1"=="" (
    echo Uso: procesar-captura.bat archivo-captura.txt
    exit /b 1
)

echo.
echo ========================================
echo  PASO 1: ANALISIS DE LA MUTACION
echo ========================================
python "%~dp0analizar-mutacion.py" "%~1"

echo.
echo ========================================
echo  PASO 2: VERSION SANEADA (sin secretos)
echo ========================================
python "%~dp0sanear-peticion.py" "%~1"

echo.
echo ========================================
echo  LISTO - Pega la version saneada a Claude
echo ========================================
