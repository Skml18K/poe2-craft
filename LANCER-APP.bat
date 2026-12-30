@echo off
cd /d "%~dp0"
python app.py
if errorlevel 1 (
  echo.
  echo Python introuvable ou erreur. Installe Python depuis python.org
  echo en cochant "Add python.exe to PATH", puis relance ce fichier.
  pause
)
