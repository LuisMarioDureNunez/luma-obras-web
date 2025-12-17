#!/usr/bin/env python3
"""
Instalador de L.u.M.a App para PC
Crea un ejecutable que se puede instalar como aplicación nativa
"""

import os
import sys
import shutil
import subprocess
from pathlib import Path

def crear_instalador_pc():
    print("🏗️ Creando instalador de L.u.M.a App para PC...")
    
    # Directorios
    home = Path.home()
    install_dir = home / "LuMaApp"
    desktop_dir = home / "Desktop"
    
    print(f"📁 Instalando en: {install_dir}")
    
    # Crear directorio de instalación
    install_dir.mkdir(exist_ok=True)
    
    # Copiar proyecto completo
    current_dir = Path(__file__).parent
    for item in current_dir.iterdir():
        if item.name not in ['.git', '__pycache__', '*.pyc', 'instalar_app_pc.py']:
            if item.is_dir():
                shutil.copytree(item, install_dir / item.name, dirs_exist_ok=True)
            else:
                shutil.copy2(item, install_dir)
    
    # Crear script ejecutable
    if os.name == 'nt':  # Windows
        crear_ejecutable_windows(install_dir, desktop_dir)
    else:  # Linux/Mac
        crear_ejecutable_linux(install_dir, desktop_dir)
    
    print("✅ L.u.M.a App instalada correctamente!")
    print("🖥️ Busca el icono en tu escritorio o menú de aplicaciones")

def crear_ejecutable_windows(install_dir, desktop_dir):
    # Crear archivo .bat para Windows
    bat_content = f'''@echo off
cd /d "{install_dir}"
title L.u.M.a App - Sistema de Obras Civiles

echo 🏗️ Iniciando L.u.M.a App...
echo ================================

if not exist "lumaproject_venv" (
    echo 📦 Creando entorno virtual...
    python -m venv lumaproject_venv
)

call lumaproject_venv\\Scripts\\activate.bat

echo 📦 Instalando dependencias...
pip install -q -r requirements.txt

echo 🔄 Configurando base de datos...
python manage.py migrate --noinput

echo 🚀 Iniciando servidor...
echo.
echo 🌐 L.u.M.a App se abrirá en tu navegador
echo 📱 URL: http://localhost:8000
echo 👤 Usuario: admin / Contraseña: admin123
echo.
echo ⚠️ NO CIERRES esta ventana mientras uses la app
echo.

start http://localhost:8000
python manage.py runserver 0.0.0.0:8000

pause
'''
    
    bat_file = install_dir / "LuMa_App.bat"
    with open(bat_file, 'w', encoding='utf-8') as f:
        f.write(bat_content)
    
    # Crear acceso directo en escritorio
    desktop_shortcut = desktop_dir / "L.u.M.a App.bat"
    shutil.copy2(bat_file, desktop_shortcut)
    
    print("✅ Ejecutable Windows creado")

def crear_ejecutable_linux(install_dir, desktop_dir):
    # Crear script shell para Linux
    sh_content = f'''#!/bin/bash
cd "{install_dir}"

echo "🏗️ Iniciando L.u.M.a App..."
echo "================================"

if [ ! -d "lumaproject_venv" ]; then
    echo "📦 Creando entorno virtual..."
    python3 -m venv lumaproject_venv
fi

source lumaproject_venv/bin/activate

echo "📦 Instalando dependencias..."
pip install -q -r requirements.txt

echo "🔄 Configurando base de datos..."
python manage.py migrate --noinput

echo "🚀 Iniciando servidor..."
echo ""
echo "🌐 L.u.M.a App se abrirá en tu navegador"
echo "📱 URL: http://localhost:8000"
echo "👤 Usuario: admin / Contraseña: admin123"
echo ""
echo "⚠️ NO cierres esta terminal mientras uses la app"
echo ""

# Abrir navegador después de 3 segundos
(sleep 3 && xdg-open http://localhost:8000) &

python manage.py runserver 0.0.0.0:8000
'''
    
    sh_file = install_dir / "LuMa_App.sh"
    with open(sh_file, 'w') as f:
        f.write(sh_content)
    
    os.chmod(sh_file, 0o755)
    
    # Crear .desktop file
    desktop_content = f'''[Desktop Entry]
Version=1.0
Type=Application
Name=L.u.M.a App
Comment=Sistema de Gestión de Obras Civiles
Exec=bash "{sh_file}"
Icon={install_dir}/static/images/logo.jpeg
Terminal=true
Categories=Office;Development;
StartupNotify=true
'''
    
    # En escritorio
    desktop_file = desktop_dir / "LuMa_App.desktop"
    with open(desktop_file, 'w') as f:
        f.write(desktop_content)
    os.chmod(desktop_file, 0o755)
    
    # En menú de aplicaciones
    apps_dir = Path.home() / ".local/share/applications"
    apps_dir.mkdir(parents=True, exist_ok=True)
    apps_file = apps_dir / "luma-app.desktop"
    with open(apps_file, 'w') as f:
        f.write(desktop_content)
    os.chmod(apps_file, 0o755)
    
    print("✅ Ejecutable Linux creado")

if __name__ == "__main__":
    crear_instalador_pc()