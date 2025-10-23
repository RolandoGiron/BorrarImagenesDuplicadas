@echo off
REM Script optimizado para escanear 24,782 imágenes / 141 GB
REM Configurado para el caso de uso de FotosCumple3Antonella

echo ================================================================================
echo         ESCANER DE DUPLICADOS - OPTIMIZADO PARA 24K+ IMAGENES
echo ================================================================================
echo.
echo Este script esta optimizado para procesar grandes colecciones de imagenes.
echo Incluye guardado automatico de progreso cada 500 archivos.
echo.
echo ================================================================================
echo.

:MENU
echo Selecciona una opcion:
echo.
echo 1. Escaneo RAPIDO (solo duplicados exactos) - 15-25 minutos
echo 2. Escaneo COMPLETO (incluye similares visuales) - 60-120 minutos
echo 3. REANUDAR escaneo interrumpido
echo 4. Escaneo RAPIDO (solo imagenes grandes, sin thumbnails)
echo 5. Ver ayuda
echo 6. Salir
echo.

set /p choice="Ingresa tu opcion (1-6): "

if "%choice%"=="1" goto FAST
if "%choice%"=="2" goto FULL
if "%choice%"=="3" goto RESUME
if "%choice%"=="4" goto FAST_LARGE
if "%choice%"=="5" goto HELP
if "%choice%"=="6" goto END

echo Opcion invalida. Intenta de nuevo.
goto MENU

:FAST
echo.
echo ================================================================================
echo MODO RAPIDO - Solo duplicados exactos (100%% identicos)
echo ================================================================================
echo.
set /p folder="Ingresa la ruta de la carpeta a escanear: "
echo.
echo Iniciando escaneo rapido de: %folder%
echo Esto tomara aproximadamente 15-25 minutos para 24,782 imagenes...
echo.
python find_duplicates.py "%folder%" --method hash
echo.
echo LISTO! Revisa el archivo de reporte generado.
pause
goto END

:FULL
echo.
echo ================================================================================
echo MODO COMPLETO - Duplicados exactos + similares visuales
echo ================================================================================
echo.
set /p folder="Ingresa la ruta de la carpeta a escanear: "
echo.
echo Iniciando escaneo completo de: %folder%
echo Esto tomara aproximadamente 60-120 minutos para 24,782 imagenes...
echo El progreso se guarda cada 500 archivos. Puedes cancelar y reanudar despues.
echo.
python find_duplicates.py "%folder%" --method auto --similarity 90
echo.
echo LISTO! Revisa el archivo de reporte generado.
pause
goto END

:RESUME
echo.
echo ================================================================================
echo REANUDAR ESCANEO - Continuar desde donde se interrumpio
echo ================================================================================
echo.
set /p folder="Ingresa la ruta de la carpeta (la misma que antes): "
echo.
echo Reanudando escaneo de: %folder%
echo Cargando progreso guardado...
echo.
python find_duplicates.py "%folder%" --resume
echo.
echo LISTO! Revisa el archivo de reporte generado.
pause
goto END

:FAST_LARGE
echo.
echo ================================================================================
echo MODO RAPIDO - Solo imagenes grandes (ignorar thumbnails)
echo ================================================================================
echo.
set /p folder="Ingresa la ruta de la carpeta a escanear: "
echo.
echo Iniciando escaneo rapido de: %folder%
echo (Ignorando archivos menores a 50 KB)
echo.
python find_duplicates.py "%folder%" --method hash --min-size 51200
echo.
echo LISTO! Revisa el archivo de reporte generado.
pause
goto END

:HELP
echo.
echo ================================================================================
echo                              AYUDA Y CONSEJOS
echo ================================================================================
echo.
echo MODOS DE ESCANEO:
echo -----------------
echo 1. RAPIDO (hash): Encuentra archivos 100%% identicos. Muy rapido y preciso.
echo    Recomendado para primera pasada.
echo.
echo 2. COMPLETO (auto): Encuentra exactos + similares (redimensionados, comprimidos)
echo    Mas lento pero encuentra mas duplicados.
echo.
echo 3. REANUDAR: Si el escaneo se interrumpio, continua donde quedo.
echo    El progreso se guarda automaticamente cada 500 archivos.
echo.
echo DURANTE EL ESCANEO:
echo -------------------
echo - Veras actualizaciones de progreso cada 100 archivos
echo - Muestra velocidad de procesamiento (archivos/segundo)
echo - Muestra tiempo estimado restante (ETA)
echo - NO cierres la ventana, pero puedes minimizarla
echo.
echo SI SE INTERRUMPE:
echo -----------------
echo - NO hay problema! El progreso esta guardado
echo - Usa la opcion 3 (REANUDAR) para continuar
echo.
echo DESPUES DEL ESCANEO:
echo --------------------
echo - Se genera un archivo de reporte con todos los duplicados
echo - El script NUNCA borra archivos automaticamente
echo - Revisa el reporte cuidadosamente antes de borrar
echo - Se recomienda hacer backup antes de borrar masivamente
echo.
echo METRICAS PARA 24,782 IMAGENES (141 GB):
echo ----------------------------------------
echo - Memoria RAM usada: ~300-500 MB
echo - Tiempo modo RAPIDO: 15-25 minutos
echo - Tiempo modo COMPLETO: 60-120 minutos
echo - Espacio recuperable tipico: 2-10%% (3-14 GB)
echo.
echo Para mas informacion, lee: GUIA_24K_IMAGENES.md
echo.
pause
goto MENU

:END
echo.
echo Gracias por usar el Escaner de Duplicados!
echo.
pause
