@echo off
:: Futures Backtesting System - Environment Setup Script
:: Autor: Pablo Ez. Moscardo

echo 🚀 Configurando el entorno de desarrollo...

:: Verificar si Python esta instalado
where python >nul 2>nul
if %errorlevel% neq 0 (
    echo ❌ Error: Python no esta instalado.
    exit /b 1
)

:: Crear entorno virtual si no existe
if not exist ".venv" (
    echo 📦 Creando entorno virtual (.venv)...
    python -m venv .venv
) else (
    echo ✅ El entorno virtual ya existe.
)

:: Activar entorno virtual e instalar dependencias
echo 📥 Instalando dependencias...
call .venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt

echo ✨ Configuracion completada con exito.
echo Para activar el entorno, usa: .venv\Scripts\activate
