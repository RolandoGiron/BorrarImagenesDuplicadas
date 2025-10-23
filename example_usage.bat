@echo off
REM Example usage script for Windows

echo ========================================
echo Duplicate Image Finder - Examples
echo ========================================
echo.

echo 1. Basic scan of current directory:
echo    python find_duplicates.py .
echo.

echo 2. Scan with perceptual matching:
echo    python find_duplicates.py . --method perceptual --similarity 92
echo.

echo 3. Scan specific folder:
echo    python find_duplicates.py "C:\FotosCumple3Antonella\Fotos"
echo.

echo 4. Advanced scan (only large images, specific types):
echo    python find_duplicates.py . --min-size 102400 --extensions jpg,png
echo.

echo ========================================
echo Run one of the commands above to start!
echo ========================================
pause
