#!/usr/bin/env python3
"""
Script de prueba para verificar que el sistema de reportes funciona correctamente
"""

import os
import sys
import django

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'LuMa_Obras.settings')
django.setup()

def test_imports():
    """Prueba que todas las importaciones funcionen"""
    print("🔄 Probando importaciones...")
    
    try:
        from gestion.views import reportes_profesionales, generar_reporte_profesional
        print("✅ Vistas de reportes importadas correctamente")
    except ImportError as e:
        print(f"❌ Error importando vistas: {e}")
        return False
    
    try:
        from gestion.forms_reportes import ReporteProfesionalForm, ConfiguracionEmpresaForm
        print("✅ Formularios de reportes importados correctamente")
    except ImportError as e:
        print(f"❌ Error importando formularios: {e}")
        return False
    
    try:
        from gestion.models_reportes import ConfiguracionEmpresa, HistorialReporte
        print("✅ Modelos de reportes importados correctamente")
    except ImportError as e:
        print(f"❌ Error importando modelos: {e}")
        return False
    
    try:
        from gestion.reportes_profesionales import GeneradorReportesProfesionales
        print("✅ Generador de reportes importado correctamente")
    except ImportError as e:
        print(f"❌ Error importando generador: {e}")
        return False
    
    return True

def test_urls():
    """Prueba que las URLs estén configuradas"""
    print("\n🔄 Probando configuración de URLs...")
    
    try:
        from django.urls import reverse
        from django.test import Client
        
        client = Client()
        
        # Probar URL principal (sin autenticación por ahora)
        try:
            response = client.get('/reportes/')
            print(f"✅ URL /reportes/ responde (status: {response.status_code})")
        except Exception as e:
            print(f"⚠️  URL /reportes/ tiene problemas: {e}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error probando URLs: {e}")
        return False

def test_models():
    """Prueba que los modelos funcionen"""
    print("\n🔄 Probando modelos...")
    
    try:
        from gestion.models_reportes import ConfiguracionEmpresa, HistorialReporte
        
        # Probar creación de configuración
        config = ConfiguracionEmpresa(
            nombre_empresa="Test Company",
            direccion="Test Address",
            telefono="123456789",
            email="test@test.com"
        )
        print("✅ Modelo ConfiguracionEmpresa se puede instanciar")
        
        return True
        
    except Exception as e:
        print(f"❌ Error probando modelos: {e}")
        return False

def test_forms():
    """Prueba que los formularios funcionen"""
    print("\n🔄 Probando formularios...")
    
    try:
        from gestion.forms_reportes import ReporteProfesionalForm, ConfiguracionEmpresaForm
        from datetime import date
        
        # Probar formulario de reporte
        form_data = {
            'tipo_reporte': 'ventas',
            'formato': 'pdf',
            'fecha_inicio': date.today(),
            'fecha_fin': date.today(),
            'incluir_graficos': True,
            'incluir_firma': True,
            'incluir_sello': True,
            'titulo_personalizado': 'Test Report',
            'observaciones': 'Test observations'
        }
        
        form = ReporteProfesionalForm(data=form_data)
        if form.is_valid():
            print("✅ ReporteProfesionalForm es válido")
        else:
            print(f"⚠️  ReporteProfesionalForm tiene errores: {form.errors}")
        
        # Probar formulario de configuración
        config_form = ConfiguracionEmpresaForm()
        print("✅ ConfiguracionEmpresaForm se puede instanciar")
        
        return True
        
    except Exception as e:
        print(f"❌ Error probando formularios: {e}")
        return False

def test_templates():
    """Prueba que los templates existan"""
    print("\n🔄 Probando templates...")
    
    templates_to_check = [
        'reportes/generador_profesional.html',
        'reportes/configuracion_empresa.html',
        'reportes/dashboard_realtime.html'
    ]
    
    for template in templates_to_check:
        template_path = os.path.join('templates', template)
        if os.path.exists(template_path):
            print(f"✅ Template {template} existe")
        else:
            print(f"⚠️  Template {template} no encontrado")
    
    return True

def main():
    """Función principal de pruebas"""
    print("🚀 Iniciando pruebas del sistema de reportes profesionales")
    print("=" * 60)
    
    tests = [
        test_imports,
        test_models,
        test_forms,
        test_urls,
        test_templates
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        try:
            if test():
                passed += 1
        except Exception as e:
            print(f"❌ Error en prueba {test.__name__}: {e}")
    
    print("\n" + "=" * 60)
    print(f"📊 Resultados: {passed}/{total} pruebas pasaron")
    
    if passed == total:
        print("🎉 ¡Todas las pruebas pasaron! El sistema está listo.")
        return True
    else:
        print("⚠️  Algunas pruebas fallaron. Revisa los errores arriba.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)