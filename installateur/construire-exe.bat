@echo off
rem Construit PoE2-Craft.exe + OverlayPoE2.exe, puis l'installateur
rem PoE2-Craft-Installation.exe si Inno Setup 7 ou 6 est installe.
rem A lancer UNE fois sur un PC Windows avec Python 3 installe.
rem MK17 : ISCC.exe est cherche (Inno Setup 7 puis 6) dans le PATH,
rem Program Files x86, AppData Local Programs et le registre Windows.
rem Chaque emplacement cherche et trouve est ecrit dans
rem construction.log, a cote de ce fichier, en plus de l'ecran.
setlocal EnableExtensions EnableDelayedExpansion
cd /d "%~dp0"
set "LOG=%~dp0construction.log"
set "PF=%ProgramFiles%"
set "PF86=%ProgramFiles(x86)%"
set "PFW=%ProgramW6432%"
set "LOCALPROG=%LOCALAPPDATA%\Programs"
echo Construction PoE2 Craft MK17 - %DATE% %TIME% > "%LOG%"
echo Journal : construction.log

where python >nul 2>nul
if errorlevel 1 (
  echo Python introuvable dans le PATH. Installe Python 3 depuis python.org
  echo en cochant "Add python.exe to PATH", puis relance ce fichier.
  echo Python introuvable dans le PATH. >> "%LOG%"
  goto :erreur
)
call :etape "Installation de PyInstaller" python -m pip install --upgrade pyinstaller
if errorlevel 1 goto :erreur
call :etape "Construction des executables" python -m PyInstaller --noconfirm --clean PoE2-Craft.spec
if errorlevel 1 goto :erreur
if not exist "dist\PoE2-Craft\PoE2-Craft.exe" (
  echo PoE2-Craft.exe absent apres construction.
  echo PoE2-Craft.exe absent apres construction. >> "%LOG%"
  goto :erreur
)
echo Executables prets dans dist\PoE2-Craft\
echo Executables prets dans dist\PoE2-Craft\ >> "%LOG%"

echo.
echo === Recherche de Inno Setup 7 puis 6 ===
echo. >> "%LOG%"
echo === Recherche de Inno Setup 7 puis 6 === >> "%LOG%"
set "ISCC="

call :dire "[cherche] PATH : where iscc.exe"
set "PATH_TROUVE="
where iscc.exe > "%TEMP%\poe2-iscc-path.txt" 2>nul
if not errorlevel 1 (
  for /f "usebackq delims=" %%P in ("%TEMP%\poe2-iscc-path.txt") do (
    set "PATH_TROUVE=1"
    call :essayer "PATH" "%%P"
  )
)
if not defined PATH_TROUVE call :dire "[absent] PATH : aucun ISCC.exe"

for %%V in (7 6) do call :chercher_version %%V

if not defined ISCC (
  call :dire "[cherche] Registre Uninstall : cles contenant Inno Setup (HKCU et HKLM)"
  reg query "HKCU\Software\Microsoft\Windows\CurrentVersion\Uninstall" /f "Inno Setup" /k >> "%LOG%" 2>&1
  reg query "HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall" /f "Inno Setup" /k >> "%LOG%" 2>&1
  reg query "HKLM\SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall" /f "Inno Setup" /k >> "%LOG%" 2>&1
)
if defined ISCC (
  call :dire "[retenu] ISCC.exe : !ISCC!"
  call :etape "Construction de l'installateur" "!ISCC!" installateur.iss
  if errorlevel 1 goto :erreur
  if not exist "sortie\PoE2-Craft-Installation.exe" (
    echo Installateur absent apres Inno Setup.
    echo Installateur absent apres Inno Setup. >> "%LOG%"
    goto :erreur
  )
  echo SUCCES : installateur pret, sortie\PoE2-Craft-Installation.exe
  echo SUCCES : installateur pret, sortie\PoE2-Craft-Installation.exe >> "%LOG%"
) else (
  call :dire "Inno Setup toujours introuvable apres toutes les recherches ci-dessus."
  call :dire "Les executables sont prets : dist\PoE2-Craft\PoE2-Craft.exe se lance sans Python."
  call :dire "Pour chercher ISCC.exe manuellement : menu Demarrer, cherche Inno Setup,"
  call :dire "clic droit sur Inno Setup, puis Ouvrir l'emplacement du fichier."
  call :dire "ISCC.exe doit etre dans le dossier vise par ce raccourci."
  call :dire "Verifie aussi les dossiers Inno Setup 7 et 6 dans Program Files,"
  call :dire "Program Files x86 et AppData Local Programs."
  call :dire "Si ISCC.exe est ailleurs, note son dossier et envoie construction.log."
  call :dire "Sinon, installe Inno Setup depuis jrsoftware.org, puis relance ce fichier."
)
echo Journal complet : construction.log
pause
exit /b 0

:chercher_version
set "VER=%~1"
call :dire "[cherche] Inno Setup !VER! : dossiers et registre"
call :essayer "Program Files Inno !VER!" "%PF%\Inno Setup !VER!\ISCC.exe"
if defined PF86 call :essayer "Program Files x86 Inno !VER!" "%PF86%\Inno Setup !VER!\ISCC.exe"
if defined PFW call :essayer "Program Files 64 bits Inno !VER!" "%PFW%\Inno Setup !VER!\ISCC.exe"
call :essayer "AppData Local Programs Inno !VER!" "%LOCALPROG%\Inno Setup !VER!\ISCC.exe"
call :essayer "AppData Local Inno !VER!" "%LOCALAPPDATA%\Inno Setup !VER!\ISCC.exe"
call :essayer "AppData Roaming Programs Inno !VER!" "%APPDATA%\Programs\Inno Setup !VER!\ISCC.exe"
call :registre "HKCU\Software\Microsoft\Windows\CurrentVersion\Uninstall\Inno Setup !VER!_is1"
call :registre "HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\Inno Setup !VER!_is1"
call :registre "HKLM\SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall\Inno Setup !VER!_is1"
exit /b 0

:dire
set "MSG=%~1"
echo(!MSG!
echo(!MSG!>> "%LOG%"
exit /b 0

:essayer
set "ETIQUETTE=%~1"
set "CANDIDAT=%~2"
call :dire "[cherche] !ETIQUETTE! : !CANDIDAT!"
if exist "!CANDIDAT!" (
  if not defined ISCC (
    set "ISCC=!CANDIDAT!"
    call :dire "[trouve] !ETIQUETTE! : !CANDIDAT! - retenu"
  ) else (
    call :dire "[trouve] !ETIQUETTE! : !CANDIDAT! - deja un retenu"
  )
) else (
  call :dire "[absent] !ETIQUETTE! : !CANDIDAT!"
)
exit /b 0

:registre
set "CLE=%~1"
call :dire "[cherche] Registre : !CLE!"
reg query "!CLE!" >nul 2>nul
if errorlevel 1 (
  call :dire "[absent] Registre : cle introuvable - !CLE!"
  exit /b 0
)
call :dire "[trouve] Registre : cle presente - !CLE!"
for %%V in (InstallLocation UninstallString DisplayIcon) do call :registre_valeur "!CLE!" "%%V"
exit /b 0

:registre_valeur
set "CLE=%~1"
set "VALEUR=%~2"
set "DONNEE="
for /f "tokens=1,2,*" %%A in ('reg query "%~1" /v %~2 2^>nul') do if /i "%%A"=="%~2" set "DONNEE=%%C"
if not defined DONNEE (
  call :dire "[absent] Registre !VALEUR! : aucune donnee"
  exit /b 0
)
set "DONNEE_PROPRE=!DONNEE:"=!"
call :dire "[trouve] Registre !VALEUR! : !DONNEE_PROPRE!"
if /i "!VALEUR!"=="InstallLocation" call :essayer "Registre InstallLocation" "!DONNEE_PROPRE!\ISCC.exe"
if /i "!VALEUR!"=="UninstallString" call :depuis_fichier "Registre UninstallString" "!DONNEE!"
if /i "!VALEUR!"=="DisplayIcon" call :depuis_fichier "Registre DisplayIcon" "!DONNEE!"
exit /b 0

:depuis_fichier
set "ETIQUETTE=%~1"
set "BRUT=%~2"
set "BRUT=!BRUT:"=!"
set "DOSSIER="
for %%F in ("!BRUT!") do set "DOSSIER=%%~dpF"
if defined DOSSIER call :essayer "!ETIQUETTE!" "!DOSSIER!ISCC.exe"
exit /b 0

:etape
set "TITRE=%~1"
shift
echo.
echo === %TITRE% ===
echo. >> "%LOG%"
echo === %TITRE% === >> "%LOG%"
%1 %2 %3 %4 %5 %6 %7 %8 %9 > "%TEMP%\poe2-etape.log" 2>&1
set "CODE=%errorlevel%"
type "%TEMP%\poe2-etape.log"
type "%TEMP%\poe2-etape.log" >> "%LOG%"
exit /b %CODE%

:erreur
echo.
echo ECHEC de la construction. Le detail est dans construction.log,
echo a cote de ce fichier : envoie-le ou lis les dernieres lignes.
echo ECHEC de la construction. >> "%LOG%"
pause
exit /b 1
