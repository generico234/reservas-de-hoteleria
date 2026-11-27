@echo off
cd /d "%~dp0"
echo Inicializando base de datos...
py database/init_db.py --reset
echo.
echo Iniciando servidor Flask...
echo Abre tu navegador en: http://localhost:5000
echo Presiona Ctrl+C para detener el servidor
echo.
py app.py
pause