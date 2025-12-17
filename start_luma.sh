#!/bin/bash
# L.u.M.a App - Script de Inicio Rápido
# Sistema de Gestión Empresarial

clear
echo "🏗️  L.u.M.a App - Sistema de Gestión Empresarial"
echo "================================================"

# Verificar Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 no está instalado"
    echo "Instalando Python 3..."
    sudo apt update && sudo apt install -y python3 python3-pip python3-venv
fi

# Crear entorno virtual si no existe
if [ ! -d "lumaproject_venv" ]; then
    echo "🔄 Creando entorno virtual..."
    python3 -m venv lumaproject_venv
fi

# Activar entorno virtual
echo "🔄 Activando entorno virtual..."
source lumaproject_venv/bin/activate

# Instalar dependencias
echo "📦 Instalando dependencias..."
if [ -f "requirements.txt" ]; then
    pip install -r requirements.txt > /dev/null 2>&1
fi
if [ -f "requirements_reportes_simple.txt" ]; then
    pip install -r requirements_reportes_simple.txt > /dev/null 2>&1
fi

# Ejecutar migraciones
echo "🔄 Configurando base de datos..."
python manage.py makemigrations > /dev/null 2>&1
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

# Recolectar archivos estáticos
echo "📁 Configurando archivos estáticos..."
python manage.py collectstatic --noinput > /dev/null 2>&1

echo ""
echo "🎉 ¡L.u.M.a App iniciado exitosamente!"
echo "================================================"
echo "🌐 Accede desde: http://localhost:8000"
echo "👤 Usuario: admin | Contraseña: admin123"
echo ""
echo "🔄 Presiona Ctrl+C para detener la aplicación"
echo "================================================"

# Iniciar servidor
python manage.py runserver 0.0.0.0:8000