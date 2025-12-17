#!/usr/bin/env python3
"""
L.u.M.a App - Instalador Offline Completo
"""

import os
import sys
import shutil
import subprocess
from pathlib import Path

class OfflineInstaller:
    def __init__(self):
        self.app_name = "L.u.M.a App"
        self.package_dir = Path(__file__).parent
        self.install_dir = Path.home() / "LuMaApp"
        self.desktop_dir = Path.home() / "Desktop"
    
    def install(self):
        print("🏗️  L.u.M.a App - Instalador Offline")
        print("=" * 40)
        
        # Crear directorio de instalación
        self.install_dir.mkdir(parents=True, exist_ok=True)
        
        # Copiar aplicación
        print("📦 Instalando aplicación...")
        app_src = self.package_dir / "app"
        app_dst = self.install_dir / "app"
        
        if app_dst.exists():
            shutil.rmtree(app_dst)
        shutil.copytree(app_src, app_dst)
        
        # Crear entorno virtual
        print("🔄 Configurando entorno...")
        venv_dir = app_dst / "venv"
        subprocess.run([sys.executable, "-m", "venv", str(venv_dir)], check=True)
        
        # Instalar dependencias offline
        deps_dir = self.package_dir / "dependencies"
        if deps_dir.exists():
            pip_cmd = venv_dir / "bin" / "pip" if os.name != 'nt' else venv_dir / "Scripts" / "pip.exe"
            subprocess.run([str(pip_cmd), "install", "--find-links", str(deps_dir), "--no-index", "-r", str(deps_dir / "requirements_offline.txt")], check=True)
        
        # Crear script de inicio
        self.create_launcher()
        
        # Crear acceso directo
        self.create_desktop_shortcut()
        
        print("✅ L.u.M.a App instalada exitosamente!")
        print(f"📁 Ubicación: {self.install_dir}")
        print("🖥️  Acceso directo creado en el escritorio")
    
    def create_launcher(self):
        launcher_content = f'''#!/bin/bash
cd "{self.install_dir}/app"
source venv/bin/activate
python manage.py migrate > /dev/null 2>&1
python manage.py shell -c "
from django.contrib.auth import get_user_model
User = get_user_model()
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@luma.com', 'admin123', rol='admin')
" 2>/dev/null
echo "🌐 Iniciando L.u.M.a App en http://localhost:8000"
echo "👤 Usuario: admin | Contraseña: admin123"
python manage.py runserver 0.0.0.0:8000
'''
        
        launcher_path = self.install_dir / "start_luma.sh"
        with open(launcher_path, 'w') as f:
            f.write(launcher_content)
        os.chmod(launcher_path, 0o755)
    
    def create_desktop_shortcut(self):
        logo_path = self.install_dir / "app" / "static" / "images" / "logo.jpeg"
        
        desktop_content = f'''[Desktop Entry]
Version=1.0
Type=Application
Name={self.app_name}
Comment=Sistema de Gestión Empresarial
Exec=gnome-terminal -- bash -c "cd '{self.install_dir}' && ./start_luma.sh; exec bash"
Icon={logo_path}
Terminal=false
Categories=Office;Business;
StartupNotify=true
'''
        
        desktop_file = self.desktop_dir / "LuMa_App.desktop"
        with open(desktop_file, 'w') as f:
            f.write(desktop_content)
        os.chmod(desktop_file, 0o755)

if __name__ == "__main__":
    installer = OfflineInstaller()
    installer.install()
