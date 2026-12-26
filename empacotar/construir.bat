@echo off
rem Gera dist\VirtualWheel.exe e, se o Inno Setup estiver instalado, o instalador.
setlocal
cd /d "%~dp0.."
if not exist build\venv\Scripts\python.exe py -3 -m venv build\venv || exit /b 1
build\venv\Scripts\python -m pip install --quiet --disable-pip-version-check -r empacotar\requirements.txt || exit /b 1
build\venv\Scripts\python -m PyInstaller --noconfirm --clean --distpath dist --workpath build\pyinstaller empacotar\VirtualWheel.spec || exit /b 1
set "ISCC="
for %%n in (6 7) do for %%d in ("%ProgramFiles(x86)%" "%ProgramFiles%" "%LocalAppData%\Programs") do if exist "%%~d\Inno Setup %%n\ISCC.exe" set "ISCC=%%~d\Inno Setup %%n\ISCC.exe"
if not defined ISCC (
    echo dist\VirtualWheel.exe is ready. Install Inno Setup to build the installer too.
    exit /b 0
)
"%ISCC%" /Qp empacotar\instalador.iss || exit /b 1
echo dist\VirtualWheel.exe and the installer are ready in dist.
