#!/usr/bin/env python3
"""
Script de configuración para el sistema de reportes avanzados
Configura todas las dependencias y servicios necesarios
"""

import os
import sys
import subprocess
import json
from pathlib import Path

def run_command(command, description):
    """Ejecuta comando y maneja errores"""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completado")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error en {description}: {e.stderr}")
        return False

def install_dependencies():
    """Instala dependencias necesarias"""
    print("📦 Instalando dependencias...")
    
    # Dependencias básicas
    basic_deps = [
        "reportlab",
        "xlsxwriter", 
        "python-docx",
        "openpyxl",
        "pillow",
        "qrcode",
        "requests",
        "celery",
        "redis",
        "google-api-python-client",
        "google-auth-httplib2",
        "google-auth-oauthlib",
        "dropbox",
        "channels",
        "channels-redis",
        "django-celery-beat"
    ]
    
    for dep in basic_deps:
        if not run_command(f"pip install {dep}", f"Instalando {dep}"):
            print(f"⚠️  Advertencia: No se pudo instalar {dep}")

def setup_redis():
    """Configura Redis para Celery"""
    print("🔧 Configurando Redis...")
    
    # Verificar si Redis está instalado
    if run_command("redis-server --version", "Verificando Redis"):
        print("✅ Redis ya está instalado")
    else:
        print("📥 Instalando Redis...")
        if sys.platform.startswith('linux'):
            run_command("sudo apt-get update && sudo apt-get install -y redis-server", "Instalando Redis en Linux")
        elif sys.platform == 'darwin':
            run_command("brew install redis", "Instalando Redis en macOS")
        else:
            print("⚠️  Por favor instala Redis manualmente en Windows")
    
    # Iniciar Redis
    run_command("redis-server --daemonize yes", "Iniciando Redis")

def create_directories():
    """Crea directorios necesarios"""
    print("📁 Creando directorios...")
    
    directories = [
        "media/reportes",
        "media/reportes_colaborativos", 
        "media/firmas",
        "media/sellos",
        "media/logos",
        "static/reportes",
        "logs"
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"✅ Directorio creado: {directory}")

def setup_environment():
    """Configura variables de entorno"""
    print("🔧 Configurando variables de entorno...")
    
    env_vars = {
        'CELERY_BROKER_URL': 'redis://localhost:6379/0',
        'CELERY_RESULT_BACKEND': 'redis://localhost:6379/0',
        'WHATSAPP_API_URL': 'https://graph.facebook.com/v18.0',
        'WHATSAPP_API_TOKEN': 'tu_token_aqui',
        'WHATSAPP_PHONE_ID': 'tu_phone_id_aqui',
        'GOOGLE_DRIVE_FOLDER_ID': 'tu_folder_id_aqui',
        'DROPBOX_ACCESS_TOKEN': 'tu_token_aqui',
        'ENABLE_REALTIME_ANALYTICS': 'True',
        'ENABLE_COLLABORATIVE_REPORTS': 'True'
    }
    
    env_file = Path('.env')
    
    if env_file.exists():
        with open(env_file, 'r') as f:
            existing_content = f.read()
    else:
        existing_content = ""
    
    with open(env_file, 'a') as f:
        f.write("\n# Configuración de Reportes Avanzados\n")
        for key, value in env_vars.items():
            if key not in existing_content:
                f.write(f"{key}={value}\n")
    
    print("✅ Variables de entorno configuradas")

def run_migrations():
    """Ejecuta migraciones de Django"""
    print("🔄 Ejecutando migraciones...")
    
    commands = [
        "python manage.py makemigrations gestion",
        "python manage.py migrate",
        "python manage.py collectstatic --noinput"
    ]
    
    for command in commands:
        run_command(command, f"Ejecutando: {command}")

def create_sample_data():
    """Crea datos de ejemplo"""
    print("📊 Creando datos de ejemplo...")
    
    sample_script = """
from django.contrib.auth.models import User
from gestion.models import Producto, Categoria
from gestion.reportes_colaborativos import ReporteColaborativo, GestorReportesColaborativos

# Crear usuario admin si no existe
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@mitienda.com', 'admin123')
    print('Usuario admin creado')

# Crear categorías de ejemplo
categorias = ['Construcción', 'Herramientas', 'Materiales', 'Equipos']
for cat_name in categorias:
    if not Categoria.objects.filter(nombre=cat_name).exists():
        Categoria.objects.create(nombre=cat_name, descripcion=f'Categoría {cat_name}')

print('Datos de ejemplo creados')
"""
    
    with open('create_sample_data.py', 'w') as f:
        f.write(sample_script)
    
    run_command("python manage.py shell < create_sample_data.py", "Creando datos de ejemplo")
    os.remove('create_sample_data.py')

def setup_celery_service():
    """Configura servicio de Celery"""
    print("🔧 Configurando servicios de Celery...")
    
    # Crear scripts de inicio
    celery_worker_script = """#!/bin/bash
cd /home/familiataboada/Documentos/MarioLUMAPYTHON/LUMAPROJECTDJANGO
source lumaproject_venv/bin/activate
celery -A celery_config worker --loglevel=info --concurrency=4
"""
    
    celery_beat_script = """#!/bin/bash
cd /home/familiataboada/Documentos/MarioLUMAPYTHON/LUMAPROJECTDJANGO
source lumaproject_venv/bin/activate
celery -A celery_config beat --loglevel=info --scheduler django_celery_beat.schedulers:DatabaseScheduler
"""
    
    with open('start_celery_worker.sh', 'w') as f:
        f.write(celery_worker_script)
    
    with open('start_celery_beat.sh', 'w') as f:
        f.write(celery_beat_script)
    
    os.chmod('start_celery_worker.sh', 0o755)
    os.chmod('start_celery_beat.sh', 0o755)
    
    print("✅ Scripts de Celery creados")

def create_google_credentials_template():
    """Crea template para credenciales de Google"""
    print("🔑 Creando template de credenciales...")
    
    credentials_template = {
        "type": "service_account",
        "project_id": "tu-proyecto-id",
        "private_key_id": "tu-private-key-id",
        "private_key": "-----BEGIN PRIVATE KEY-----\nTU_PRIVATE_KEY_AQUI\n-----END PRIVATE KEY-----\n",
        "client_email": "tu-service-account@tu-proyecto.iam.gserviceaccount.com",
        "client_id": "tu-client-id",
        "auth_uri": "https://accounts.google.com/o/oauth2/auth",
        "token_uri": "https://oauth2.googleapis.com/token",
        "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
        "client_x509_cert_url": "https://www.googleapis.com/robot/v1/metadata/x509/tu-service-account%40tu-proyecto.iam.gserviceaccount.com"
    }
    
    with open('credentials_template.json', 'w') as f:
        json.dump(credentials_template, f, indent=2)
    
    print("✅ Template de credenciales creado: credentials_template.json")
    print("📝 Edita este archivo con tus credenciales reales y renómbralo a credentials.json")

def main():
    """Función principal de configuración"""
    print("🚀 Configurando Sistema de Reportes Avanzados")
    print("=" * 50)
    
    # Verificar que estamos en el directorio correcto
    if not os.path.exists('manage.py'):
        print("❌ Error: Ejecuta este script desde el directorio raíz del proyecto Django")
        sys.exit(1)
    
    # Ejecutar configuraciones
    steps = [
        (install_dependencies, "Instalando dependencias"),
        (setup_redis, "Configurando Redis"),
        (create_directories, "Creando directorios"),
        (setup_environment, "Configurando entorno"),
        (run_migrations, "Ejecutando migraciones"),
        (create_sample_data, "Creando datos de ejemplo"),
        (setup_celery_service, "Configurando Celery"),
        (create_google_credentials_template, "Creando templates")
    ]
    
    for step_func, description in steps:
        try:
            step_func()
        except Exception as e:
            print(f"❌ Error en {description}: {e}")
            continue
    
    print("\n🎉 Configuración completada!")
    print("\n📋 Próximos pasos:")
    print("1. Edita credentials_template.json con tus credenciales de Google Drive")
    print("2. Configura las variables de WhatsApp en .env")
    print("3. Inicia los servicios:")
    print("   - Redis: redis-server")
    print("   - Celery Worker: ./start_celery_worker.sh")
    print("   - Celery Beat: ./start_celery_beat.sh")
    print("   - Django: python manage.py runserver")
    print("\n🌐 Accede a:")
    print("   - Reportes: http://localhost:8000/reportes/")
    print("   - Dashboard: http://localhost:8000/reportes/dashboard/")
    print("   - Admin: http://localhost:8000/admin/")

if __name__ == "__main__":
    main()