#!/usr/bin/env python3
"""
Creador de Paquete Offline para L.u.M.a App
Empaqueta toda la aplicación para funcionar sin internet
"""

import os
import shutil
import subprocess
import zipfile
from pathlib import Path
import json

class OfflinePackager:
    def __init__(self):
        self.base_dir = Path(__file__).parent
        self.package_dir = self.base_dir / "LuMa_App_Offline"
        self.app_name = "L.u.M.a App"
        self.version = "2.0.0"
    
    def create_package_structure(self):
        print("📁 Creando estructura del paquete...")
        
        # Limpiar directorio anterior
        if self.package_dir.exists():
            shutil.rmtree(self.package_dir)
        
        # Crear estructura
        directories = [
            self.package_dir,
            self.package_dir / "app",
            self.package_dir / "installer",
            self.package_dir / "dependencies",
            self.package_dir / "docs"
        ]
        
        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)
            print(f"✅ {directory.name}/")
    
    def copy_application_files(self):
        print("\n📦 Copiando archivos de la aplicación...")
        
        # Archivos principales
        files_to_copy = [
            "manage.py",
            "requirements.txt",
            "requirements_reportes_simple.txt",
            "db.sqlite3",
            "README.md"
        ]
        
        for file in files_to_copy:
            src = self.base_dir / file
            if src.exists():
                shutil.copy2(src, self.package_dir / "app")
                print(f"✅ {file}")
        
        # Directorios de la aplicación
        dirs_to_copy = [
            "gestion",
            "LuMa_Obras",
            "templates", 
            "static",
            "media"
        ]
        
        for directory in dirs_to_copy:
            src = self.base_dir / directory
            dst = self.package_dir / "app" / directory
            if src.exists():
                shutil.copytree(src, dst)
                print(f"✅ {directory}/")
    
    def copy_installer_files(self):
        print("\n🔧 Copiando instalador...")
        
        installer_files = [
            "installer/setup.py",
            "installer/install_luma.sh", 
            "installer/install_luma.bat"
        ]
        
        for file in installer_files:
            src = self.base_dir / file
            if src.exists():
                shutil.copy2(src, self.package_dir / "installer")
                print(f"✅ {Path(file).name}")
    
    def download_dependencies(self):
        print("\n📥 Descargando dependencias offline...")
        
        deps_dir = self.package_dir / "dependencies"
        
        # Crear requirements combinado
        requirements = [
            "Django==4.2.7",
            "Pillow==10.0.1", 
            "reportlab==4.0.7",
            "xlsxwriter==3.1.9",
            "python-docx==1.1.0",
            "openpyxl==3.1.2"
        ]
        
        req_file = deps_dir / "requirements_offline.txt"
        with open(req_file, 'w') as f:
            f.write('\n'.join(requirements))
        
        print("✅ requirements_offline.txt creado")
        
        # Descargar paquetes
        try:
            cmd = f"pip download -r {req_file} -d {deps_dir}"
            subprocess.run(cmd, shell=True, check=True, capture_output=True)
            print("✅ Dependencias descargadas")
        except subprocess.CalledProcessError:
            print("⚠️  Error descargando dependencias (continuando...)")
    
    def create_offline_installer(self):
        print("\n🚀 Creando instalador offline...")
        
        offline_installer = f'''#!/usr/bin/env python3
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
        print(f"📁 Ubicación: {{self.install_dir}}")
        print("🖥️  Acceso directo creado en el escritorio")
    
    def create_launcher(self):
        launcher_content = f\'''#!/bin/bash
cd "{{self.install_dir}}/app"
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
\'''
        
        launcher_path = self.install_dir / "start_luma.sh"
        with open(launcher_path, 'w') as f:
            f.write(launcher_content)
        os.chmod(launcher_path, 0o755)
    
    def create_desktop_shortcut(self):
        logo_path = self.install_dir / "app" / "static" / "images" / "logo.jpeg"
        
        desktop_content = f\'''[Desktop Entry]
Version=1.0
Type=Application
Name={{self.app_name}}
Comment=Sistema de Gestión Empresarial
Exec=gnome-terminal -- bash -c "cd '{{self.install_dir}}' && ./start_luma.sh; exec bash"
Icon={{logo_path}}
Terminal=false
Categories=Office;Business;
StartupNotify=true
\'''
        
        desktop_file = self.desktop_dir / "LuMa_App.desktop"
        with open(desktop_file, 'w') as f:
            f.write(desktop_content)
        os.chmod(desktop_file, 0o755)

if __name__ == "__main__":
    installer = OfflineInstaller()
    installer.install()
'''
        
        installer_path = self.package_dir / "install_offline.py"
        with open(installer_path, 'w') as f:
            f.write(offline_installer)
        
        os.chmod(installer_path, 0o755)
        print("✅ Instalador offline creado")
    
    def create_documentation(self):
        print("\n📖 Creando documentación...")
        
        readme_content = f'''# {self.app_name} - Paquete Offline

## 🚀 Instalación Offline

Este paquete contiene todo lo necesario para instalar L.u.M.a App sin conexión a internet.

### Instalación:

1. **Linux/Mac:**
   ```bash
   python3 install_offline.py
   ```

2. **Windows:**
   ```cmd
   python install_offline.py
   ```

### Contenido del Paquete:

- ✅ **Aplicación completa** - Todos los archivos necesarios
- ✅ **Dependencias offline** - Librerías Python incluidas
- ✅ **Instalador automático** - Configuración sin internet
- ✅ **Logo personalizado** - Icono en el escritorio
- ✅ **Base de datos** - SQLite incluida
- ✅ **Documentación** - Guías de uso

### Características:

- 🌐 **Funciona sin internet** - 100% offline
- 🏗️ **Gestión de obras** - Control completo
- 📊 **Reportes profesionales** - PDF, Excel, Word
- 👥 **Multi-usuario** - Roles y permisos
- 📱 **Interfaz moderna** - Responsive design

### Acceso:

- **URL:** http://localhost:8000
- **Usuario:** admin
- **Contraseña:** admin123

### Soporte:

- **Email:** soporte@luma.com
- **Versión:** {self.version}

---
© 2024 L.u.M.a - Sistema de Gestión Empresarial
'''
        
        readme_path = self.package_dir / "README.md"
        with open(readme_path, 'w') as f:
            f.write(readme_content)
        
        print("✅ README.md creado")
    
    def create_zip_package(self):
        print("\n📦 Creando paquete ZIP...")
        
        zip_name = f"LuMa_App_v{self.version}_Offline.zip"
        zip_path = self.base_dir / zip_name
        
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for root, dirs, files in os.walk(self.package_dir):
                for file in files:
                    file_path = Path(root) / file
                    arc_path = file_path.relative_to(self.package_dir)
                    zipf.write(file_path, arc_path)
        
        print(f"✅ Paquete creado: {zip_name}")
        print(f"📦 Tamaño: {zip_path.stat().st_size / 1024 / 1024:.1f} MB")
        
        return zip_path
    
    def create_package(self):
        print(f"🏗️  Creando paquete offline de {self.app_name}")
        print("=" * 50)
        
        self.create_package_structure()
        self.copy_application_files()
        self.copy_installer_files()
        self.download_dependencies()
        self.create_offline_installer()
        self.create_documentation()
        
        zip_path = self.create_zip_package()
        
        print("\n" + "=" * 50)
        print("🎉 ¡Paquete offline creado exitosamente!")
        print("=" * 50)
        print(f"📦 Archivo: {zip_path.name}")
        print(f"📁 Ubicación: {zip_path}")
        print("🚀 Listo para distribuir sin internet")
        print("=" * 50)
        
        return zip_path

def main():
    packager = OfflinePackager()
    packager.create_package()

if __name__ == "__main__":
    main()