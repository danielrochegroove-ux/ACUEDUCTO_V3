@echo off
setlocal
chcp 65001 >nul
set "ROOT=D:\ACUEDUCTO_V3"
set "PYTHONIOENCODING=utf-8"
set "PYTHONUTF8=1"

echo ================================================
echo ACUEDUCTO V3 - activacion del viernes
echo ================================================
echo.

if not exist "%ROOT%" (
    echo ERROR: no existe %ROOT%
    pause
    exit /b 1
)

cd /d "%ROOT%"
set "PYTHONPATH=%ROOT%\src;%PYTHONPATH%"
if not exist outputs mkdir outputs

where python >nul 2>&1
if not "%ERRORLEVEL%"=="0" (
    echo ERROR: no se encontro Python en el PATH.
    pause
    exit /b 1
)

echo [1/1] Actualizando todo (FRED, NY Fed, COT, panel, diagnostico, informe, auditoria)...
python -m acueducto_v3.activar > outputs\activacion.log 2>&1
set "S=%ERRORLEVEL%"
type outputs\activacion.log
echo.

if not "%S%"=="0" (
    echo ERROR: la actualizacion fallo. No se abre ningun informe viejo.
    echo Revisa el mensaje de arriba o outputs\activacion.log
    pause
    exit /b 1
)

if not exist outputs\informe.html (
    echo ERROR: la activacion termino pero no existe outputs\informe.html
    pause
    exit /b 1
)

start "" "%ROOT%\outputs\informe.html"
echo Listo: ACUEDUCTO V3 actualizado y abierto en el navegador.
echo.
pause
exit /b 0
