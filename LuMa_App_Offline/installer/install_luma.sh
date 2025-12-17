#!/bin/bash
# L.u.M.a App - Instalador Rápido para Linux

clear
echo "🏗️  L.u.M.a App - Instalador Completo"
echo "====================================="
echo "📦  Sistema de Gestión Empresarial"
echo "🚀  Funciona 100% sin internet"
echo "====================================="

# Verificar Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 no está instalado"
    echo "Instalando Python 3..."
    sudo apt update && sudo apt install -y python3 python3-pip python3-venv
fi

# Ejecutar instalador Python
echo "🔄 Iniciando instalación..."
python3 setup.py

echo "✅ Instalación completada"
echo "🖥️  Busca 'L.u.M.a App' en tu escritorio"