# Guía para Procesar 24,782 Imágenes (141 GB)

## Nuevas Características para Grandes Volúmenes

El script ahora incluye optimizaciones especiales para tu caso:

### 1. **Guardado Automático de Progreso**
- Guarda el progreso cada 500 archivos
- Si se interrumpe, NO pierdes el trabajo realizado
- Archivo de caché: `.duplicate_finder_cache.pkl`

### 2. **Capacidad de Reanudar**
- Si el proceso se interrumpe, puedes continuar donde quedó
- Usa el flag `--resume`

### 3. **Tiempo Estimado (ETA)**
- Muestra cuánto falta para terminar
- Actualiza velocidad de procesamiento en tiempo real
- Progreso cada 100 archivos

### 4. **Mejor Manejo de Memoria**
- Optimizado para ~25K imágenes
- Uso estimado de RAM: 300-500 MB
- No habrá problemas de memoria

## Recomendaciones Específicas para tu Caso

### Paso 1: Instalación
```bash
pip install -r requirements.txt
```

### Paso 2: Primera Ejecución (Modo Recomendado)

Para 24,782 imágenes, te recomiendo usar **modo `hash`** primero (más rápido):

```bash
python find_duplicates.py C:\FotosCumple3Antonella --method hash --output duplicados_exactos.txt
```

**Tiempo estimado**: 15-25 minutos
**Encuentra**: Archivos 100% idénticos (mismo contenido)

### Paso 3: Segunda Ejecución (Opcional - Similares)

Si quieres encontrar también imágenes similares (redimensionadas, comprimidas):

```bash
python find_duplicates.py C:\FotosCumple3Antonella --method perceptual --similarity 92 --output duplicados_similares.txt
```

**Tiempo estimado**: 60-120 minutos
**Encuentra**: Imágenes visualmente similares

## Durante la Ejecución Verás:

```
Scanning directory: C:\FotosCumple3Antonella
Detection method: hash
Found 24782 image files. Processing...

Progress: 100/24782 files | Speed: 15.3 files/sec | ETA: 26m 52s | Found: 98 valid images
Progress: 200/24782 files | Speed: 16.1 files/sec | ETA: 25m 23s | Found: 197 valid images
...
Progress: 24700/24782 files | Speed: 15.8 files/sec | ETA: 5s | Found: 24650 valid images

Finished scanning 24650 files in 26m 12s

Analyzing for duplicates...
Found 45 groups of duplicates
Total duplicate files: 127
Wasted space: 1.23 GB

Report generated: duplicados_exactos.txt
```

## Si se Interrumpe el Proceso

### El proceso se detuvo (error, corte de luz, etc.)

**NO PROBLEM!** El progreso está guardado automáticamente.

Para continuar:
```bash
python find_duplicates.py C:\FotosCumple3Antonella --method hash --resume
```

Verás:
```
Loaded cache: 12450 files already processed
Resuming: 12450 already processed, 12332 remaining
```

## Consejos para Tu Caso Específico

### 1. Ejecuta en Horario Conveniente
- El proceso tomará entre 15-120 minutos (según método)
- Puedes dejar la computadora trabajando
- Si usas laptop, conéctala a la corriente

### 2. No Cierres la Terminal
- Déjala abierta mientras procesa
- Puedes minimizarla y hacer otras cosas
- Si la cierras accidentalmente, usa `--resume`

### 3. Revisa el Reporte con Cuidado
- El script NO borra nada automáticamente
- Genera un archivo de texto con:
  - Grupos de duplicados
  - Cuál mantener (el más antiguo)
  - Cuáles borrar (los duplicados)
  - Lista de rutas para copiar/pegar

### 4. Filtros Útiles para 141 GB

Ignorar imágenes muy pequeñas (thumbnails):
```bash
python find_duplicates.py C:\FotosCumple3Antonella --method hash --min-size 51200
```
(Solo procesa imágenes > 50KB)

Solo procesar JPG (ignorar PNG, GIF, etc):
```bash
python find_duplicates.py C:\FotosCumple3Antonella --method hash --extensions jpg,jpeg
```

## Ejemplo Completo del Flujo

```bash
# 1. Primera pasada - Solo duplicados exactos (RÁPIDO)
python find_duplicates.py C:\FotosCumple3Antonella --method hash

# 2. Revisar el reporte generado
# duplicates_report_20250123_143022.txt

# 3. Si se interrumpió, reanudar:
python find_duplicates.py C:\FotosCumple3Antonella --method hash --resume

# 4. (Opcional) Segunda pasada - Similares visuales (LENTO)
python find_duplicates.py C:\FotosCumple3Antonella --method perceptual --similarity 92

# 5. Comparar ambos reportes y decidir qué borrar
```

## Borrar los Duplicados (DESPUÉS de Revisar)

El reporte incluye al final una sección con todas las rutas:

```
================================================================================
DELETION SCRIPT SECTION
================================================================================
# Copy the paths below to delete duplicates (review carefully first!)

C:\FotosCumple3Antonella\Fotos\IMG_5967.JPG
C:\FotosCumple3Antonella\Fotos\Copy\IMG_5967.JPG
C:\FotosCumple3Antonella\Backup\IMG_1234.JPG
...
```

### Opción 1: Borrar Manualmente
Abre cada ruta y verifica antes de borrar

### Opción 2: Crear Script de Borrado (PowerShell)
```powershell
# Guardar esto como delete_duplicates.ps1
Get-Content "duplicates_report.txt" | Where-Object {
    $_ -match "^[A-Z]:\\"
} | ForEach-Object {
    Write-Host "Deleting: $_"
    # Descomenta la siguiente línea cuando estés SEGURO
    # Remove-Item $_ -Force
}
```

## Métricas Esperadas para 24,782 Imágenes

| Métrica | Valor Estimado |
|---------|----------------|
| Memoria RAM usada | 300-500 MB |
| Tiempo (hash mode) | 15-25 minutos |
| Tiempo (perceptual) | 60-120 minutos |
| Espacio en disco temp | ~10-20 MB (cache) |
| Duplicados esperados | 2-10% típicamente |
| Espacio recuperable | Variable (1-20 GB) |

## Solución de Problemas

### "MemoryError"
- Muy improbable con 24K imágenes
- Si ocurre, reduce las carpetas procesadas por lote

### "Muy lento"
- Usa `--method hash` en lugar de `auto` o `perceptual`
- Aumenta `--min-size` para ignorar archivos pequeños

### "Muchos falsos positivos"
- En modo perceptual, aumenta `--similarity` a 95 o más
- Usa solo `--method hash` para estar 100% seguro

### "Se interrumpió"
```bash
python find_duplicates.py C:\FotosCumple3Antonella --resume
```

## Backup Recomendado

Antes de borrar masivamente:
```bash
# Crear backup de la carpeta completa (o al menos importante)
xcopy C:\FotosCumple3Antonella D:\Backup\FotosCumple3Antonella /E /I /H /Y
```

## Contacto y Soporte

Si encuentras problemas, revisa:
1. El archivo de reporte generado
2. Los mensajes de error en la consola
3. El archivo de cache (`.duplicate_finder_cache.pkl`)
