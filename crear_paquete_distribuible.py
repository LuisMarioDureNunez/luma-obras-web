#!/usr/bin/env python3
"""
Crear Paquete Distribuible de L.u.M.a App
Empaqueta todo para distribución offline
"""

import os
import shutil
import zipfile
from pathlib import Path
import subprocess

def crear_paquete_completo():
    print("🏗️  Creando Paquete Distribuible de L.u.M.a App")
    print("=" * 50)
    
    base_dir = Path(__file__).parent
    package_name = "LuMa_App_Distribuible"
    package_dir = base_dir / package_name
    
    # Limpiar directorio anterior
    if package_dir.exists():
        shutil.rmtree(package_dir)
    
    # Crear estructura
    print("📁 Creando estructura...")
    package_dir.mkdir()
    (package_dir / "LuMaApp").mkdir()
    
    # Copiar aplicación completa
    print("📦 Copiando aplicación...")
    
    # Archivos principales
    files_to_copy = [
        "manage.py",
        "requirements.txt", 
        "requirements_reportes_simple.txt",
        "db.sqlite3",
        "README.md"
    ]
    
    for file in files_to_copy:
        src = base_dir / file
        if src.exists():
            shutil.copy2(src, package_dir / "LuMaApp")
            print(f"✅ {file}")
    
    # Directorios
    dirs_to_copy = [
        "gestion",
        "LuMa_Obras",
        "templates", 
        "static",
        "media",
        "installer"
    ]
    
    for directory in dirs_to_copy:
        src = base_dir / directory
        dst = package_dir / "LuMaApp" / directory
        if src.exists():
            shutil.copytree(src, dst)
            print(f"✅ {directory}/")
    
    # Crear instalador principal
    print("🚀 Creando instalador principal...")
    
    main_installer = f'''#!/usr/bin/env python3
"""
L.u.M.a App - Instalador Principal
"""

import os
import sys
import shutil
import subprocess
from pathlib import Path

def main():
    print("🏗️  L.u.M.a App - Instalador")
    print("=" * 30)
    print("📦  Sistema de Gestión Empresarial")
    print("🚀  Funciona 100% sin internet")
    print("=" * 30)
    
    # Directorio de instalación
    install_dir = Path.home() / "LuMaApp"
    desktop_dir = Path.home() / "Desktop"
    
    print(f"📍 Se instalará en: {{install_dir}}")
    
    confirm = input("\\n¿Continuar? (S/n): ").lower()
    if confirm in ['n', 'no']:
        print("❌ Instalación cancelada")
        return
    
    # Crear directorio
    install_dir.mkdir(parents=True, exist_ok=True)
    
    # Copiar aplicación
    print("📦 Copiando aplicación...")
    app_src = Path(__file__).parent / "LuMaApp"
    
    if install_dir.exists() and any(install_dir.iterdir()):
        shutil.rmtree(install_dir)
        install_dir.mkdir()
    
    for item in app_src.iterdir():
        if item.is_dir():
            shutil.copytree(item, install_dir / item.name)
        else:
            shutil.copy2(item, install_dir)
    
    # Crear script de inicio
    print("🚀 Creando script de inicio...")
    
    launcher_content = f\'''#!/bin/bash
cd "{{install_dir}}"

echo "🏗️  L.u.M.a App - Sistema de Gestión"
echo "=================================="

# Crear entorno virtual
if [ ! -d "venv" ]; then
    echo "🔄 Configurando entorno..."
    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt > /dev/null 2>&1
    pip install -r requirements_reportes_simple.txt > /dev/null 2>&1
else
    source venv/bin/activate
fi

# Configurar base de datos
echo "🔄 Configurando base de datos..."
python manage.py migrate > /dev/null 2>&1

# Crear admin
python manage.py shell -c "
from django.contrib.auth import get_user_model
User = get_user_model()
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@luma.com', 'admin123', rol='admin')
    print('✅ Usuario admin creado')
else:
    print('✅ Usuario admin listo')
" 2>/dev/null

echo "🌐 Iniciando L.u.M.a App..."
echo "📱 URL: http://localhost:8000"
echo "👤 Usuario: admin | Contraseña: admin123"
echo ""
python manage.py runserver 0.0.0.0:8000
\'''
    
    launcher_path = install_dir / "start_luma.sh"
    with open(launcher_path, 'w') as f:
        f.write(launcher_content)
    os.chmod(launcher_path, 0o755)
    
    # Crear acceso directo
    print("🖥️  Creando acceso directo...")
    
    # Asegurar que Desktop existe
    desktop_dir.mkdir(parents=True, exist_ok=True)
    
    logo_path = install_dir / "static" / "images" / "logo.jpeg"
    
    desktop_content = f\'''[Desktop Entry]
Version=1.0
Type=Application
Name=L.u.M.a App
Comment=Sistema de Gestión Empresarial
Exec=gnome-terminal -- bash -c "cd '{{install_dir}}' && ./start_luma.sh; exec bash"
Icon={{logo_path}}
Terminal=false
Categories=Office;Business;
StartupNotify=true
\'''
    
    desktop_file = desktop_dir / "LuMa_App.desktop"
    with open(desktop_file, 'w') as f:
        f.write(desktop_content)
    os.chmod(desktop_file, 0o755)
    
    print("✅ L.u.M.a App instalada exitosamente!")
    print(f"📁 Ubicación: {{install_dir}}")
    print("🖥️  Icono creado en el escritorio")
    print("🚀 Doble clic en 'L.u.M.a App' para iniciar")

if __name__ == "__main__":
    main()
'''
    
    installer_path = package_dir / "INSTALAR_LUMA.py"
    with open(installer_path, 'w') as f:
        f.write(main_installer)
    os.chmod(installer_path, 0o755)
    
    # Crear README
    print("📖 Creando documentación...")
    
    readme_content = f'''# L.u.M.a App - Paquete Distribuible

## 🚀 Instalación Rápida

1. **Ejecutar instalador:**
   ```bash
   python3 INSTALAR_LUMA.py
   ```

2. **Iniciar aplicación:**
   - Doble clic en "L.u.M.a App" del escritorio
   - O ejecutar: `~/LuMaApp/start_luma.sh`

## 🌐 Acceso

- **URL:** http://localhost:8000
- **Usuario:** admin
- **Contraseña:** admin123

## ✅ Características

- 🌐 Funciona sin internet
- 🏗️ Gestión completa de obras
- 📊 Reportes profesionales
- 👥 Sistema multi-usuario
- 📱 Interfaz moderna

---
© 2024 L.u.M.a - Sistema de Gestión Empresarial
'''
    
    readme_path = package_dir / "README.md"
    with open(readme_path, 'w') as f:
        f.write(readme_content)
    
    # Crear ZIP final
    print("📦 Creando archivo ZIP...")
    
    zip_name = f"{package_name}.zip"
    zip_path = base_dir / zip_name
    
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk(package_dir):
            for file in files:
                file_path = Path(root) / file
                arc_path = file_path.relative_to(package_dir)
                zipf.write(file_path, arc_path)
    
    size_mb = zip_path.stat().st_size / 1024 / 1024
    
    print("\n" + "=" * 50)
    print("🎉 ¡Paquete distribuible creado!")
    print("=" * 50)
    print(f"📦 Archivo: {zip_name}")
    print(f"📊 Tamaño: {size_mb:.1f} MB")
    print(f"📁 Ubicación: {zip_path}")
    print("🚀 Listo para distribuir")
    print("=" * 50)
    
    return zip_path

if __name__ == "__main__":
    crear_paquete_completo()