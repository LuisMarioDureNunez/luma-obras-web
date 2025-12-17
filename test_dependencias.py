#!/usr/bin/env python3
"""
Script para probar las dependencias de reportes
"""

import sys
import os

# Agregar el path del entorno virtual
venv_path = '/home/familiataboada/Documentos/MarioLUMAPYTHON/LUMAPROJECTDJANGO/reportes_venv/lib/python3.12/site-packages'
if venv_path not in sys.path:
    sys.path.insert(0, venv_path)

print("🔄 Probando dependencias de reportes...")
print(f"Python path: {sys.path[:3]}...")

# Probar ReportLab
try:
    from reportlab.pdfgen import canvas
    from reportlab.lib.pagesizes import letter
    print("✅ ReportLab disponible")
    
    # Crear PDF de prueba
    import io
    buffer = io.BytesIO()
    p = canvas.Canvas(buffer, pagesize=letter)
    p.drawString(100, 750, "Prueba PDF - LuMa Obras")
    p.showPage()
    p.save()
    print("✅ PDF generado correctamente")
    
except ImportError as e:
    print(f"❌ ReportLab no disponible: {e}")

# Probar OpenPyXL
try:
    from openpyxl import Workbook
    print("✅ OpenPyXL disponible")
    
    # Crear Excel de prueba
    wb = Workbook()
    ws = wb.active
    ws['A1'] = "Prueba Excel - LuMa Obras"
    
    import io
    buffer = io.BytesIO()
    wb.save(buffer)
    print("✅ Excel generado correctamente")
    
except ImportError as e:
    print(f"❌ OpenPyXL no disponible: {e}")

# Probar python-docx
try:
    from docx import Document
    print("✅ python-docx disponible")
    
    # Crear Word de prueba
    doc = Document()
    doc.add_heading('Prueba Word - LuMa Obras', 0)
    
    import io
    buffer = io.BytesIO()
    doc.save(buffer)
    print("✅ Word generado correctamente")
    
except ImportError as e:
    print(f"❌ python-docx no disponible: {e}")

print("\n🎉 Prueba de dependencias completada")