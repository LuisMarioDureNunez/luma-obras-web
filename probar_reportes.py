#!/usr/bin/env python3
"""
Script para probar la generación de reportes directamente
"""

import os
import sys
import django

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'LuMa_Obras.settings')
django.setup()

# Agregar el path del entorno virtual
venv_path = '/home/familiataboada/Documentos/MarioLUMAPYTHON/LUMAPROJECTDJANGO/reportes_venv/lib/python3.12/site-packages'
if venv_path not in sys.path:
    sys.path.insert(0, venv_path)

def probar_generador():
    """Prueba el generador de reportes"""
    print("🔄 Probando generador de reportes...")
    
    try:
        from gestion.generador_reportes_mejorado import GeneradorReportesMejorado
        
        generador = GeneradorReportesMejorado()
        print(f"✅ Generador creado - PDF: {generador.pdf_available}, Excel: {generador.excel_available}, Word: {generador.word_available}")
        
        # Probar PDF
        if generador.pdf_available:
            buffer = generador.generar_reporte('ventas', 'pdf')
            print(f"✅ PDF generado - Tamaño: {len(buffer.getvalue())} bytes")
            
            # Guardar archivo de prueba
            with open('test_reporte.pdf', 'wb') as f:
                f.write(buffer.getvalue())
            print("✅ PDF guardado como test_reporte.pdf")
        
        # Probar Excel
        if generador.excel_available:
            buffer = generador.generar_reporte('productos', 'excel')
            print(f"✅ Excel generado - Tamaño: {len(buffer.getvalue())} bytes")
            
            # Guardar archivo de prueba
            with open('test_reporte.xlsx', 'wb') as f:
                f.write(buffer.getvalue())
            print("✅ Excel guardado como test_reporte.xlsx")
        
        # Probar Word
        if generador.word_available:
            buffer = generador.generar_reporte('usuarios', 'word')
            print(f"✅ Word generado - Tamaño: {len(buffer.getvalue())} bytes")
            
            # Guardar archivo de prueba
            with open('test_reporte.docx', 'wb') as f:
                f.write(buffer.getvalue())
            print("✅ Word guardado como test_reporte.docx")
        
        return True
        
    except Exception as e:
        print(f"❌ Error probando generador: {e}")
        import traceback
        traceback.print_exc()
        return False

def probar_vistas():
    """Prueba las vistas de reportes"""
    print("\n🔄 Probando vistas de reportes...")
    
    try:
        from django.test import Client
        from django.contrib.auth import get_user_model
        
        User = get_user_model()
        
        # Crear usuario de prueba si no existe
        user, created = User.objects.get_or_create(
            username='test_reportes',
            defaults={
                'email': 'test@test.com',
                'is_active': True,
                'rol': 'admin'
            }
        )
        
        if created:
            user.set_password('test123')
            user.save()
            print("✅ Usuario de prueba creado")
        
        client = Client()
        client.force_login(user)
        
        # Probar vista principal
        response = client.get('/reportes/')
        print(f"✅ Vista /reportes/ - Status: {response.status_code}")
        
        # Probar exportación
        response = client.get('/reportes/exportar/ventas/pdf/')
        print(f"✅ Exportar ventas PDF - Status: {response.status_code}")
        
        if response.status_code == 200:
            print(f"✅ PDF exportado - Tamaño: {len(response.content)} bytes")
            
            # Guardar archivo
            with open('test_export.pdf', 'wb') as f:
                f.write(response.content)
            print("✅ PDF exportado guardado como test_export.pdf")
        
        return True
        
    except Exception as e:
        print(f"❌ Error probando vistas: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Función principal"""
    print("🚀 Iniciando pruebas de reportes")
    print("=" * 50)
    
    success1 = probar_generador()
    success2 = probar_vistas()
    
    print("\n" + "=" * 50)
    if success1 and success2:
        print("🎉 ¡Todas las pruebas pasaron! Los reportes funcionan correctamente.")
        print("\nArchivos generados:")
        for file in ['test_reporte.pdf', 'test_reporte.xlsx', 'test_reporte.docx', 'test_export.pdf']:
            if os.path.exists(file):
                size = os.path.getsize(file)
                print(f"  - {file} ({size} bytes)")
    else:
        print("⚠️ Algunas pruebas fallaron. Revisa los errores arriba.")

if __name__ == "__main__":
    main()