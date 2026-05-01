#!/bin/bash

# Futures Backtesting System - Environment Setup Script
# Autor: Pablo Ez. Moscardo

echo "🚀 Configurando el entorno de desarrollo..."

# Verificar si Python está instalado
if ! command -v python3 &> /dev/null
then
    echo "❌ Error: Python 3 no está instalado."
    exit 1
fi

# Crear entorno virtual si no existe
if [ ! -d ".venv" ]; then
    echo "📦 Creando entorno virtual (.venv)..."
    python3 -m venv .venv
else
    echo "✅ El entorno virtual ya existe."
fi

# Activar entorno virtual e instalar dependencias
echo "📥 Instalando dependencias..."
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

echo "✨ Configuración completada con éxito."
echo "Para activar el entorno, usa: source .venv/bin/activate"
