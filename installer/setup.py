#!/usr/bin/env python3
"""
L.u.M.a App - Instalador Completo
Sistema de Gestión Empresarial Offline
"""

import os
import sys
import shutil
import subprocess
import json
from pathlib import Path

class LuMaInstaller:
    def __init__(self):
        self.app_name = "L.u.M.a App"
        self.app_version = "2.0.0"
        self.base_dir = Path(__file__).parent.parent
        self.install_dir = Path.home() / "LuMaApp"
        self.desktop_dir = Path.home() / "Desktop"
        
    def print_header(self):
        print("=" * 60)
        print(f"🏗️  {self.app_name} - Instalador Completo")
        print(f"📦  Versión: {self.app_version}")
        print(f"🚀  Sistema de Gestión Empresarial Offline")
        print("=" * 60)
    
    def create_directories(self):
        print("📁 Creando directorios...")
        directories = [
            self.install_dir,
            self.install_dir / "app",
            self.install_dir / "data",
            self.install_dir / "logs",
            self.install_dir / "backups",
            self.install_dir / "reports",
            self.install_dir / "media",
            self.install_dir / "static"
        ]
        
        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)
            print(f"✅ {directory}")
    
    def copy_application(self):
        print("\n📦 Copiando aplicación...")
        
        # Copiar archivos principales
        files_to_copy = [
            "manage.py",
            "requirements.txt",
            "requirements_reportes_simple.txt",
            "db.sqlite3"
        ]
        
        for file in files_to_copy:
            src = self.base_dir / file
            if src.exists():
                shutil.copy2(src, self.install_dir / "app")
                print(f"✅ {file}")
        
        # Copiar directorios
        dirs_to_copy = [
            "gestion",
            "LuMa_Obras", 
            "templates",
            "static",
            "media"
        ]
        
        for directory in dirs_to_copy:
            src = self.base_dir / directory
            dst = self.install_dir / "app" / directory
            if src.exists():
                if dst.exists():
                    shutil.rmtree(dst)
                shutil.copytree(src, dst)
                print(f"✅ {directory}/")
    
    def create_launcher_script(self):
        print("\n🚀 Creando script de inicio...")
        
        launcher_content = f'''#!/bin/bash
# L.u.M.a App Launcher
cd "{self.install_dir}/app"

echo "🏗️  L.u.M.a App - Sistema de Gestión Empresarial"
echo "================================================"

# Verificar si Python está instalado
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 no está instalado"
    echo "Por favor instala Python 3 desde https://python.org"
    read -p "Presiona Enter para continuar..."
    exit 1
fi

# Crear entorno virtual si no existe
if [ ! -d "venv" ]; then
    echo "🔄 Creando entorno virtual..."
    python3 -m venv venv
fi

# Activar entorno virtual
source venv/bin/activate

# Instalar dependencias
echo "📦 Instalando dependencias..."
pip install -r requirements.txt > /dev/null 2>&1
pip install -r requirements_reportes_simple.txt > /dev/null 2>&1

# Ejecutar migraciones
echo "🔄 Configurando base de datos..."
python manage.py migrate > /dev/null 2>&1

# Crear superusuario si no existe
echo "👤 Configurando usuario administrador..."
python manage.py shell -c "
from django.contrib.auth import get_user_model
User = get_user_model()
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@luma.com', 'admin123', rol='admin')
    print('✅ Usuario admin creado (admin/admin123)')
else:
    print('✅ Usuario admin ya existe')
" 2>/dev/null

# Iniciar servidor
echo "🌐 Iniciando L.u.M.a App..."
echo "📱 Accede desde: http://localhost:8000"
echo "👤 Usuario: admin | Contraseña: admin123"
echo ""
echo "🔄 Presiona Ctrl+C para detener la aplicación"
python manage.py runserver 0.0.0.0:8000
'''
        
        launcher_path = self.install_dir / "start_luma.sh"
        with open(launcher_path, 'w') as f:
            f.write(launcher_content)
        
        os.chmod(launcher_path, 0o755)
        print(f"✅ Script creado: {launcher_path}")
    
    def create_desktop_shortcut(self):
        print("\n🖥️  Creando acceso directo en escritorio...")
        
        # Copiar logo
        logo_src = self.base_dir / "static" / "images" / "logo.jpeg"
        logo_dst = self.install_dir / "logo.jpeg"
        if logo_src.exists():
            shutil.copy2(logo_src, logo_dst)
            print("✅ Logo copiado")
        
        # Crear directorio Desktop si no existe
        self.desktop_dir.mkdir(parents=True, exist_ok=True)
        
        # Crear .desktop file
        desktop_content = f'''[Desktop Entry]
Version=1.0
Type=Application
Name={self.app_name}
Comment=Sistema de Gestión Empresarial
Exec=gnome-terminal -- bash -c "cd '{self.install_dir}' && ./start_luma.sh; exec bash"
Icon={logo_dst}
Terminal=false
Categories=Office;Business;
StartupNotify=true
'''
        
        desktop_file = self.desktop_dir / "LuMa_App.desktop"
        with open(desktop_file, 'w') as f:
            f.write(desktop_content)
        
        os.chmod(desktop_file, 0o755)
        print(f"✅ Acceso directo creado: {desktop_file}")
        
        # También crear en ~/.local/share/applications/
        apps_dir = Path.home() / ".local" / "share" / "applications"
        apps_dir.mkdir(parents=True, exist_ok=True)
        apps_file = apps_dir / "luma-app.desktop"
        with open(apps_file, 'w') as f:
            f.write(desktop_content)
        os.chmod(apps_file, 0o755)
        print(f"✅ Acceso directo en menú: {apps_file}")
    
    def install(self):
        try:
            self.print_header()
            
            print(f"\n📍 Directorio de instalación: {self.install_dir}")
            print(f"🖥️  Acceso directo: {self.desktop_dir}/LuMa_App.desktop")
            
            confirm = input("\n¿Continuar con la instalación? (S/n): ").lower()
            if confirm in ['n', 'no']:
                print("❌ Instalación cancelada")
                return False
            
            self.create_directories()
            self.copy_application()
            self.create_launcher_script()
            self.create_desktop_shortcut()
            
            print("\n" + "=" * 60)
            print("🎉 ¡L.u.M.a App instalada exitosamente!")
            print("=" * 60)
            print(f"📁 Ubicación: {self.install_dir}")
            print(f"🖥️  Acceso directo: Escritorio/LuMa_App")
            print("🚀 Para iniciar: Doble clic en el icono del escritorio")
            print("🌐 URL: http://localhost:8000")
            print("👤 Usuario: admin | Contraseña: admin123")
            print("=" * 60)
            
            return True
            
        except Exception as e:
            print(f"\n❌ Error durante la instalación: {e}")
            return False

def main():
    installer = LuMaInstaller()
    success = installer.install()
    
    if success:
        launch = input("\n🚀 ¿Iniciar L.u.M.a App ahora? (S/n): ").lower()
        if launch not in ['n', 'no']:
            os.system(f"cd '{installer.install_dir}' && ./start_luma.sh")
    
    input("\nPresiona Enter para salir...")

if __name__ == "__main__":
    main()