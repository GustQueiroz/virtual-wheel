@echo off
where pyw >nul 2>nul
if errorlevel 1 (
    echo Python was not found. Install it from https://www.python.org/downloads/
    echo Python nao encontrado. Instale em https://www.python.org/downloads/
    pause
    exit /b 1
)
start "" pyw -3 "%~dp0app.py"
