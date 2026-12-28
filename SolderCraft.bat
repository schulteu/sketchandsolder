@echo off
rem ============================================================================
rem  SolderCraft starten / start SolderCraft (Windows)
rem  1. sucht Python (ab 3.15, 64 Bit); fehlt es, Hinweis und Downloadlink
rem  2. fehlen die Module aus requirements.txt, werden sie nach Hinweis installiert
rem  3. startet SolderCraft.py ohne Konsolenfenster
rem  4. legt beim ersten Start eine Verknuepfung auf den Desktop
rem  Eine .lrp-Datei auf diese Datei ziehen oeffnet das Projekt direkt.
rem  Datei ist in Codepage 850 gespeichert (Umlaute in den Meldungen), Zeilenende CRLF.
rem ============================================================================
setlocal DisableDelayedExpansion
title SolderCraft
set "APP=%~dp0SolderCraft.py"
set "REQ=%~dp0requirements.txt"
set "URL=https://www.python.org/downloads/"
rem Python Install Manager soll nicht ungefragt eine Laufzeit nachladen
set "PYTHON_MANAGER_AUTOMATIC_INSTALL=false"
set "T_VER=import sys; sys.exit(not (sys.version_info >= (3, 15) and sys.maxsize > 2**32))"
set "T_MOD=import sys, PySide6, PySide6.QtWidgets, PySide6.QtNetwork, PySide6.QtPrintSupport, PySide6.QtSvg; sys.exit(PySide6.__version_info__[:2] < (6, 12))"

if not exist "%APP%" goto no_app

rem Zuerst ein Python nehmen, das die Module schon hat, sonst das erste passende.
rem Der Platzhalter "python" des Microsoft Store faellt hier durch, weil er nichts ausfuehrt.
set "PY="
set "PYW="
call :try_full "python" "pythonw" pythonw.exe
if not defined PY call :try_full "py -3" "pyw -3" pyw.exe
if not defined PY call :try_full "py -3.15" "pyw -3.15" pyw.exe
if defined PY goto start
call :try_ver "python" "pythonw" pythonw.exe
if not defined PY call :try_ver "py -3" "pyw -3" pyw.exe
if not defined PY call :try_ver "py -3.15" "pyw -3.15" pyw.exe
if defined PY goto install
goto no_python

:start
rem Gibt es die Variante ohne Konsole nicht, wird die normale genommen
for %%b in (%PYX%) do if "%%~$PATH:b"=="" set "PYW=%PY%"
start "SolderCraft" %PYW% "%APP%" %*
call :shortcut
exit /b 0

:install
chcp 850 >nul
if not exist "%REQ%" goto no_req
echo.
echo  SolderCraft: Python-Module fehlen oder sind zu alt (PySide6, die Programmoberfl„che).
echo  Sie werden jetzt einmalig aus dem Internet geladen und installiert,
echo  etwa 85 MB. Das kann einige Minuten dauern. Danach startet SolderCraft.
echo.
echo  SolderCraft: Python modules are missing or too old (PySide6, the user interface).
echo  They will now be downloaded and installed once, about 85 MB. This can
echo  take a few minutes. SolderCraft starts afterwards.
echo.
echo  Weiter mit einer Taste, Abbrechen durch Schlieáen des Fensters.
echo  Press any key to continue, or close this window to cancel.
pause >nul
echo.
call %PY% -m pip install --no-warn-script-location --disable-pip-version-check -r "%REQ%"
if not "%errorlevel%"=="0" goto pip_failed
call %PY% -c "%T_MOD%"
if not "%errorlevel%"=="0" goto load_failed
echo.
echo  Fertig, SolderCraft startet. / Done, starting SolderCraft.
goto start

:no_python
chcp 850 >nul
for %%b in (pymanager.exe) do if not "%%~$PATH:b"=="" goto manager
echo.
echo  SolderCraft ben”tigt Python 3.15 oder neuer (64 Bit).
echo  Auf diesem Rechner wurde keine passende Version gefunden.
echo.
echo    1. Python hier herunterladen und installieren:
echo       %URL%
echo       Falls der Installer "Add python.exe to PATH" anbietet, dort Haken setzen.
echo    2. Danach SolderCraft.bat erneut starten. Die fehlenden Module
echo       werden dann automatisch installiert.
echo.
echo  SolderCraft needs Python 3.15 or newer (64-bit).
echo  No suitable version was found on this computer.
echo.
echo    1. Download and install Python from the address above.
echo       If the installer offers "Add python.exe to PATH", tick it.
echo    2. Then start SolderCraft.bat again. Missing modules are
echo       installed automatically.
echo.
echo  Eine Taste ”ffnet die Downloadseite im Browser.
echo  Press any key to open the download page in your browser.
pause >nul
start "" "%URL%"
exit /b 1

:manager
rem Nur der Python Install Manager ist da, aber noch keine passende Python-Version
echo.
echo  Der Python Install Manager ist vorhanden, aber noch keine passende
echo  Python-Version (ab 3.15, 64 Bit). Sie wird jetzt installiert.
echo.
echo  The Python install manager is present, but no suitable Python version
echo  yet (3.15 or newer, 64-bit). It will be installed now.
echo.
echo  Weiter mit einer Taste, Abbrechen durch Schlieáen des Fensters.
echo  Press any key to continue, or close this window to cancel.
pause >nul
call pymanager install 3.15
call :try_ver "py -3.15" "pyw -3.15" pyw.exe
if not defined PY call :try_ver "pymanager exec -3.15" "pywmanager exec -3.15" pywmanager.exe
if defined PY goto install
echo.
echo  Python konnte nicht eingerichtet werden. Bitte von Hand installieren:
echo  Python could not be set up. Please install it manually:
echo    %URL%
goto fail

:pip_failed
echo.
echo  Die Module konnten nicht installiert werden (Meldung siehe oben).
echo  M”gliche Ursachen: keine Internetverbindung, oder die Python-Version ist so
echo  neu, dass es PySide6 dafr noch nicht gibt.
echo.
echo  The modules could not be installed (see the message above).
echo  Possible reasons: no internet connection, or this Python version is so
echo  new that PySide6 is not available for it yet.
goto fail

:load_failed
echo.
echo  Die Module sind installiert, lassen sich aber nicht laden (Meldung siehe oben).
echo  Bitte Windows-Updates installieren, den Rechner neu starten und
echo  SolderCraft.bat noch einmal starten.
echo.
echo  The modules are installed but cannot be loaded (see the message above).
echo  Please install Windows updates, restart the computer and start
echo  SolderCraft.bat again.
goto fail

:no_app
chcp 850 >nul
echo.
echo  SolderCraft.py liegt nicht neben SolderCraft.bat.
echo  Bitte das ZIP zuerst vollst„ndig entpacken und dann von dort starten.
echo.
echo  SolderCraft.py was not found next to SolderCraft.bat.
echo  Please extract the whole ZIP first and start it from there.
goto fail

:no_req
echo.
echo  requirements.txt fehlt neben SolderCraft.bat. Bitte das ZIP neu entpacken.
echo  requirements.txt is missing next to SolderCraft.bat. Please extract the ZIP again.
goto fail

:fail
echo.
pause
exit /b 1

rem --- Verknuepfung "SolderCraft" mit Programmsymbol auf den Desktop legen, einmal je Programmordner ---
rem Der leere Merkordner unter %LOCALAPPDATA%\SolderCraft\shortcut verhindert, dass eine geloeschte
rem Verknuepfung wiederkommt. Sein Name ist der Programmordner: nach einem Umzug wird sie neu angelegt.
rem Den Desktop-Pfad nennt Windows selbst, weil er nach OneDrive umgeleitet sein kann.
rem Eine fremde Verknuepfung gleichen Namens (Ziel ist keine SolderCraft.bat) bleibt unveraendert.
rem Fehler sind unkritisch, SolderCraft laeuft dann ohne Verknuepfung.
:shortcut
set "SB_DIR=%~dp0"
if not exist "%SB_DIR%SolderCraft.ico" exit /b 0
if not defined LOCALAPPDATA exit /b 0
set "KEY=%SB_DIR::=%"
set "KEY=%LOCALAPPDATA%\SolderCraft\shortcut\%KEY:\=_%"
if exist "%KEY%" exit /b 0
md "%KEY%" >nul 2>&1
if not exist "%KEY%" exit /b 0
set "PS1=$ErrorActionPreference='Stop'; $d=[Environment]::GetFolderPath('Desktop'); if (-not $d) { exit 1 }"
set "PS1=%PS1%; $f=Join-Path $d 'SolderCraft.lnk'; $s=(New-Object -ComObject WScript.Shell).CreateShortcut($f)"
set "PS1=%PS1%; if ((Test-Path -LiteralPath $f) -and $s.TargetPath -notlike '*\SolderCraft.bat') { exit 0 }"
set "PS1=%PS1%; $s.TargetPath=$env:SB_DIR+'SolderCraft.bat'; $s.WorkingDirectory=$env:SB_DIR"
set "PS1=%PS1%; $s.IconLocation=$env:SB_DIR+'SolderCraft.ico,0'; $s.Description='SolderCraft'; $s.Save()"
rem Bis 27.12.2026 hiess das Programm SolderBench: dessen Verknuepfung auf diesen Ordner wird ersetzt
set "PS1=%PS1%; $o=Join-Path $d 'SolderBench.lnk'; if (Test-Path -LiteralPath $o) {"
set "PS1=%PS1% $t=(New-Object -ComObject WScript.Shell).CreateShortcut($o).TargetPath;"
set "PS1=%PS1% if ($t -eq ($env:SB_DIR+'SolderBench.bat')) { Remove-Item -LiteralPath $o } }"
"%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe" -NoProfile -NonInteractive -Command "%PS1%" <nul >nul 2>&1
exit /b 0

rem --- Unterprogramme: %1 = Befehl mit Konsole, %2 = Befehl ohne Konsole, %3 = dessen Datei ---
:try_full
call %~1 -c "%T_VER%" >nul 2>&1
if not "%errorlevel%"=="0" exit /b 0
call %~1 -c "%T_MOD%" >nul 2>&1
if not "%errorlevel%"=="0" exit /b 0
set "PY=%~1"
set "PYW=%~2"
set "PYX=%~3"
exit /b 0

:try_ver
call %~1 -c "%T_VER%" >nul 2>&1
if not "%errorlevel%"=="0" exit /b 0
set "PY=%~1"
set "PYW=%~2"
set "PYX=%~3"
exit /b 0
