@echo off
REM ====== Compilation locale du rapport PFE (MiKTeX) ======
set "BIN=C:\Users\4B\AppData\Local\Programs\MiKTeX\miktex\bin\x64"
cd /d "%~dp0"

echo [1/2] Premiere passe pdflatex...
"%BIN%\pdflatex.exe" -interaction=nonstopmode RAPPORT_PFE.tex >nul

echo [2/2] Deuxieme passe (references / table des matieres)...
"%BIN%\pdflatex.exe" -interaction=nonstopmode RAPPORT_PFE.tex >nul

echo.
echo ============================================
echo  Termine !  -^>  RAPPORT_PFE.pdf
echo ============================================
start "" "RAPPORT_PFE.pdf"
pause
