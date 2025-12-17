# reportes_profesionales.py - SISTEMA DE REPORTES SUPER AVANZADO CON FIRMA Y SELLO
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse
from django.template.loader import render_to_string
from django.utils import timezone
from datetime import datetime
import json
from decimal import Decimal

# Imports para reportes
try:
    from reportlab.pdfgen import canvas
    from reportlab.lib.pagesizes import letter, A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
    from reportlab.lib import colors
    from reportlab.lib.units import inch
    from reportlab.graphics.shapes import Drawing
    from reportlab.graphics.charts.piecharts import Pie
    from reportlab.graphics.charts.barcharts import VerticalBarChart
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False

try:
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.utils import get_column_letter
    from openpyxl.drawing import image
    EXCEL_AVAILABLE = True
except ImportError:
    EXCEL_AVAILABLE = False

try:
    from docx import Document
    from docx.shared import Inches, Pt
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.enum.table import WD_TABLE_ALIGNMENT
    WORD_AVAILABLE = True
except ImportError:
    WORD_AVAILABLE = False

from .models import *

@login_required
def generar_reporte_profesional(request):
    """Vista para generar reportes profesionales completos"""
    
    if request.method == 'POST':
        tipo_reporte = request.POST.get('tipo_reporte')
        formato = request.POST.get('formato')
        incluir_firma = request.POST.get('incluir_firma') == 'on'
        incluir_sello = request.POST.get('incluir_sello') == 'on'
        
        # Datos del usuario profesional
        datos_profesional = {
            'nombre_completo': f"{request.user.first_name} {request.user.last_name}",
            'cedula': getattr(request.user, 'cedula', '1.234.567'),
            'ruc': getattr(request.user, 'ruc', '1234567-8'),
            'edad': getattr(request.user, 'edad', 35),
            'profesion': getattr(request.user, 'profesion', 'Ingeniero Civil'),
            'matricula': getattr(request.user, 'matricula_profesional', 'MP-12345'),
            'telefono': getattr(request.user, 'telefono', '+595 21 123-456'),
            'email': request.user.email,
            'direccion': getattr(request.user, 'direccion', 'Asunción, Paraguay'),
        }
        
        # Generar reporte según tipo
        if tipo_reporte == 'presupuesto_completo':
            return generar_reporte_presupuesto_completo(request, formato, datos_profesional, incluir_firma, incluir_sello)
        elif tipo_reporte == 'obra_detallada':
            return generar_reporte_obra_detallada(request, formato, datos_profesional, incluir_firma, incluir_sello)
        elif tipo_reporte == 'inventario_materiales':
            return generar_reporte_inventario_materiales(request, formato, datos_profesional, incluir_firma, incluir_sello)
        elif tipo_reporte == 'estado_financiero':
            return generar_reporte_estado_financiero(request, formato, datos_profesional, incluir_firma, incluir_sello)
    
    context = {
        'pdf_disponible': PDF_AVAILABLE,
        'excel_disponible': EXCEL_AVAILABLE,
        'word_disponible': WORD_AVAILABLE,
        'titulo': 'Generador de Reportes Profesionales'
    }
    
    return render(request, 'gestion/reportes/generador_profesional.html', context)

def generar_reporte_presupuesto_completo(request, formato, datos_profesional, incluir_firma, incluir_sello):
    """Generar reporte completo de presupuestos"""
    
    # Obtener datos
    presupuestos = Presupuesto.objects.all().order_by('-fecha_creacion')[:20]
    total_presupuestado = sum([p.total for p in presupuestos])
    
    if formato == 'pdf':
        return generar_pdf_presupuesto(presupuestos, datos_profesional, incluir_firma, incluir_sello)
    elif formato == 'excel':
        return generar_excel_presupuesto(presupuestos, datos_profesional, incluir_firma, incluir_sello)
    elif formato == 'word':
        return generar_word_presupuesto(presupuestos, datos_profesional, incluir_firma, incluir_sello)

def generar_pdf_presupuesto(presupuestos, datos_profesional, incluir_firma, incluir_sello):
    """Generar PDF profesional con firma y sello"""
    
    if not PDF_AVAILABLE:
        return HttpResponse("ReportLab no está instalado. Instale con: pip install reportlab", status=500)
    
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="Reporte_Presupuestos_{datetime.now().strftime("%Y%m%d_%H%M%S")}.pdf"'
    
    # Crear documento
    doc = SimpleDocTemplate(response, pagesize=A4, topMargin=0.5*inch)
    story = []
    styles = getSampleStyleSheet()
    
    # Estilo personalizado
    titulo_style = ParagraphStyle(
        'TituloPersonalizado',
        parent=styles['Heading1'],
        fontSize=18,
        spaceAfter=30,
        alignment=1,  # Centrado
        textColor=colors.HexColor('#002395')
    )
    
    # Encabezado con logo
    story.append(Paragraph("🏗️ LUMA OBRAS - SISTEMA DE GESTIÓN", titulo_style))
    story.append(Paragraph("REPORTE PROFESIONAL DE PRESUPUESTOS", styles['Heading2']))
    story.append(Spacer(1, 20))
    
    # Información del profesional
    info_profesional = f"""
    <b>DATOS DEL PROFESIONAL RESPONSABLE:</b><br/>
    <b>Nombre Completo:</b> {datos_profesional['nombre_completo']}<br/>
    <b>Cédula de Identidad:</b> {datos_profesional['cedula']}<br/>
    <b>RUC:</b> {datos_profesional['ruc']}<br/>
    <b>Edad:</b> {datos_profesional['edad']} años<br/>
    <b>Profesión:</b> {datos_profesional['profesion']}<br/>
    <b>Matrícula Profesional:</b> {datos_profesional['matricula']}<br/>
    <b>Teléfono:</b> {datos_profesional['telefono']}<br/>
    <b>Email:</b> {datos_profesional['email']}<br/>
    <b>Dirección:</b> {datos_profesional['direccion']}<br/>
    """
    story.append(Paragraph(info_profesional, styles['Normal']))
    story.append(Spacer(1, 20))
    
    # Fecha del reporte
    fecha_reporte = f"<b>Fecha del Reporte:</b> {datetime.now().strftime('%d de %B de %Y - %H:%M hrs')}"
    story.append(Paragraph(fecha_reporte, styles['Normal']))
    story.append(Spacer(1, 30))
    
    # Tabla de presupuestos
    data = [['Código', 'Obra', 'Cliente', 'Estado', 'Total (Gs.)', 'Fecha']]
    
    for presupuesto in presupuestos:
        data.append([
            presupuesto.codigo_presupuesto,
            presupuesto.obra.nombre[:20] + '...' if len(presupuesto.obra.nombre) > 20 else presupuesto.obra.nombre,
            presupuesto.cliente.get_full_name() or presupuesto.cliente.username,
            presupuesto.get_estado_display(),
            f"{presupuesto.total:,.0f}".replace(',', '.'),
            presupuesto.fecha_creacion.strftime('%d/%m/%Y')
        ])
    
    # Crear tabla
    table = Table(data, colWidths=[1*inch, 2*inch, 1.5*inch, 1*inch, 1.5*inch, 1*inch])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#002395')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('FONTSIZE', (0, 1), (-1, -1), 8),
    ]))
    
    story.append(table)
    story.append(Spacer(1, 30))
    
    # Resumen financiero
    total_presupuestado = sum([p.total for p in presupuestos])
    resumen = f"""
    <b>RESUMEN FINANCIERO:</b><br/>
    <b>Total de Presupuestos:</b> {len(presupuestos)}<br/>
    <b>Monto Total Presupuestado:</b> Gs. {total_presupuestado:,.0f}<br/>
    <b>Promedio por Presupuesto:</b> Gs. {total_presupuestado/len(presupuestos) if presupuestos else 0:,.0f}<br/>
    """
    story.append(Paragraph(resumen, styles['Normal']))
    story.append(Spacer(1, 40))
    
    # Firma y sello
    if incluir_firma or incluir_sello:
        story.append(Spacer(1, 50))
        
        # Crear tabla para firma y sello
        firma_data = []
        if incluir_firma and incluir_sello:
            firma_data = [
                ['FIRMA DEL PROFESIONAL', 'SELLO PROFESIONAL'],
                ['', ''],
                ['', ''],
                [f"_________________________", "🔘 SELLO OFICIAL"],
                [f"{datos_profesional['nombre_completo']}", f"Mat. Prof.: {datos_profesional['matricula']}"],
                [f"C.I.: {datos_profesional['cedula']}", f"RUC: {datos_profesional['ruc']}"]
            ]
        elif incluir_firma:
            firma_data = [
                ['FIRMA DEL PROFESIONAL'],
                [''],
                [''],
                ['_________________________'],
                [f"{datos_profesional['nombre_completo']}"],
                [f"C.I.: {datos_profesional['cedula']}"]
            ]
        elif incluir_sello:
            firma_data = [
                ['SELLO PROFESIONAL'],
                ['🔘 SELLO OFICIAL'],
                [f"Mat. Prof.: {datos_profesional['matricula']}"],
                [f"RUC: {datos_profesional['ruc']}"]
            ]
        
        if firma_data:
            firma_table = Table(firma_data, colWidths=[3*inch, 3*inch] if incluir_firma and incluir_sello else [6*inch])
            firma_table.setStyle(TableStyle([
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ]))
            story.append(firma_table)
    
    # Pie de página
    story.append(Spacer(1, 30))
    pie_pagina = f"""
    <i>Este reporte fue generado automáticamente por el Sistema LuMa Obras<br/>
    Fecha de generación: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}<br/>
    © 2025 LuMa Obras - Todos los derechos reservados</i>
    """
    story.append(Paragraph(pie_pagina, styles['Normal']))
    
    # Construir PDF
    doc.build(story)
    return response

def generar_excel_presupuesto(presupuestos, datos_profesional, incluir_firma, incluir_sello):
    """Generar Excel profesional"""
    
    if not EXCEL_AVAILABLE:
        return HttpResponse("openpyxl no está instalado. Instale con: pip install openpyxl", status=500)
    
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = f'attachment; filename="Reporte_Presupuestos_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx"'
    
    wb = Workbook()
    ws = wb.active
    ws.title = "Reporte Presupuestos"
    
    # Estilos
    header_fill = PatternFill(start_color='002395', end_color='002395', fill_type='solid')
    header_font = Font(bold=True, color='FFFFFF', size=12)
    title_font = Font(bold=True, size=16, color='002395')
    
    # Título
    ws['A1'] = '🏗️ LUMA OBRAS - REPORTE PROFESIONAL DE PRESUPUESTOS'
    ws['A1'].font = title_font
    ws.merge_cells('A1:F1')
    
    # Información del profesional
    row = 3
    ws[f'A{row}'] = 'DATOS DEL PROFESIONAL RESPONSABLE:'
    ws[f'A{row}'].font = Font(bold=True, size=12)
    
    info_profesional = [
        ('Nombre Completo:', datos_profesional['nombre_completo']),
        ('Cédula de Identidad:', datos_profesional['cedula']),
        ('RUC:', datos_profesional['ruc']),
        ('Edad:', f"{datos_profesional['edad']} años"),
        ('Profesión:', datos_profesional['profesion']),
        ('Matrícula Profesional:', datos_profesional['matricula']),
        ('Teléfono:', datos_profesional['telefono']),
        ('Email:', datos_profesional['email']),
        ('Dirección:', datos_profesional['direccion']),
    ]
    
    for i, (campo, valor) in enumerate(info_profesional):
        row += 1
        ws[f'A{row}'] = campo
        ws[f'B{row}'] = valor
        ws[f'A{row}'].font = Font(bold=True)
    
    # Fecha del reporte
    row += 2
    ws[f'A{row}'] = 'Fecha del Reporte:'
    ws[f'B{row}'] = datetime.now().strftime('%d de %B de %Y - %H:%M hrs')
    ws[f'A{row}'].font = Font(bold=True)
    
    # Encabezados de tabla
    row += 3
    headers = ['Código', 'Obra', 'Cliente', 'Estado', 'Total (Gs.)', 'Fecha']
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=row, column=col, value=header)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal='center')
    
    # Datos de presupuestos
    for presupuesto in presupuestos:
        row += 1
        ws.cell(row=row, column=1, value=presupuesto.codigo_presupuesto)
        ws.cell(row=row, column=2, value=presupuesto.obra.nombre)
        ws.cell(row=row, column=3, value=presupuesto.cliente.get_full_name() or presupuesto.cliente.username)
        ws.cell(row=row, column=4, value=presupuesto.get_estado_display())
        ws.cell(row=row, column=5, value=float(presupuesto.total))
        ws.cell(row=row, column=6, value=presupuesto.fecha_creacion.strftime('%d/%m/%Y'))
    
    # Resumen
    row += 3
    total_presupuestado = sum([p.total for p in presupuestos])
    ws[f'A{row}'] = 'RESUMEN FINANCIERO:'
    ws[f'A{row}'].font = Font(bold=True, size=12)
    
    resumen_data = [
        ('Total de Presupuestos:', len(presupuestos)),
        ('Monto Total Presupuestado (Gs.):', float(total_presupuestado)),
        ('Promedio por Presupuesto (Gs.):', float(total_presupuestado/len(presupuestos)) if presupuestos else 0),
    ]
    
    for campo, valor in resumen_data:
        row += 1
        ws[f'A{row}'] = campo
        ws[f'B{row}'] = valor
        ws[f'A{row}'].font = Font(bold=True)
    
    # Firma y sello
    if incluir_firma or incluir_sello:
        row += 3
        if incluir_firma:
            ws[f'A{row}'] = 'FIRMA DEL PROFESIONAL:'
            ws[f'A{row}'].font = Font(bold=True)
            row += 2
            ws[f'A{row}'] = '_________________________'
            row += 1
            ws[f'A{row}'] = datos_profesional['nombre_completo']
            row += 1
            ws[f'A{row}'] = f"C.I.: {datos_profesional['cedula']}"
        
        if incluir_sello:
            sello_col = 'D' if incluir_firma else 'A'
            sello_row = row - 4 if incluir_firma else row
            ws[f'{sello_col}{sello_row}'] = 'SELLO PROFESIONAL:'
            ws[f'{sello_col}{sello_row}'].font = Font(bold=True)
            ws[f'{sello_col}{sello_row + 1}'] = '🔘 SELLO OFICIAL'
            ws[f'{sello_col}{sello_row + 2}'] = f"Mat. Prof.: {datos_profesional['matricula']}"
            ws[f'{sello_col}{sello_row + 3}'] = f"RUC: {datos_profesional['ruc']}"
    
    # Ajustar anchos de columna
    for col in range(1, 7):
        ws.column_dimensions[get_column_letter(col)].width = 20
    
    wb.save(response)
    return response

def generar_word_presupuesto(presupuestos, datos_profesional, incluir_firma, incluir_sello):
    """Generar documento Word profesional"""
    
    if not WORD_AVAILABLE:
        return HttpResponse("python-docx no está instalado. Instale con: pip install python-docx", status=500)
    
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document')
    response['Content-Disposition'] = f'attachment; filename="Reporte_Presupuestos_{datetime.now().strftime("%Y%m%d_%H%M%S")}.docx"'
    
    doc = Document()
    
    # Título
    titulo = doc.add_heading('🏗️ LUMA OBRAS - REPORTE PROFESIONAL DE PRESUPUESTOS', 0)
    titulo.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    # Información del profesional
    doc.add_heading('DATOS DEL PROFESIONAL RESPONSABLE:', level=2)
    
    info_profesional = [
        f"Nombre Completo: {datos_profesional['nombre_completo']}",
        f"Cédula de Identidad: {datos_profesional['cedula']}",
        f"RUC: {datos_profesional['ruc']}",
        f"Edad: {datos_profesional['edad']} años",
        f"Profesión: {datos_profesional['profesion']}",
        f"Matrícula Profesional: {datos_profesional['matricula']}",
        f"Teléfono: {datos_profesional['telefono']}",
        f"Email: {datos_profesional['email']}",
        f"Dirección: {datos_profesional['direccion']}",
    ]
    
    for info in info_profesional:
        p = doc.add_paragraph(info)
        p.runs[0].bold = True
    
    # Fecha del reporte
    fecha_p = doc.add_paragraph(f"Fecha del Reporte: {datetime.now().strftime('%d de %B de %Y - %H:%M hrs')}")
    fecha_p.runs[0].bold = True
    
    # Tabla de presupuestos
    doc.add_heading('DETALLE DE PRESUPUESTOS:', level=2)
    
    table = doc.add_table(rows=1, cols=6)
    table.style = 'Table Grid'
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    
    # Encabezados
    headers = ['Código', 'Obra', 'Cliente', 'Estado', 'Total (Gs.)', 'Fecha']
    for i, header in enumerate(headers):
        cell = table.cell(0, i)
        cell.text = header
        cell.paragraphs[0].runs[0].bold = True
    
    # Datos
    for presupuesto in presupuestos:
        row = table.add_row().cells
        row[0].text = presupuesto.codigo_presupuesto
        row[1].text = presupuesto.obra.nombre
        row[2].text = presupuesto.cliente.get_full_name() or presupuesto.cliente.username
        row[3].text = presupuesto.get_estado_display()
        row[4].text = f"{presupuesto.total:,.0f}".replace(',', '.')
        row[5].text = presupuesto.fecha_creacion.strftime('%d/%m/%Y')
    
    # Resumen financiero
    doc.add_heading('RESUMEN FINANCIERO:', level=2)
    total_presupuestado = sum([p.total for p in presupuestos])
    
    resumen = [
        f"Total de Presupuestos: {len(presupuestos)}",
        f"Monto Total Presupuestado: Gs. {total_presupuestado:,.0f}".replace(',', '.'),
        f"Promedio por Presupuesto: Gs. {total_presupuestado/len(presupuestos) if presupuestos else 0:,.0f}".replace(',', '.'),
    ]
    
    for item in resumen:
        p = doc.add_paragraph(item)
        p.runs[0].bold = True
    
    # Firma y sello
    if incluir_firma or incluir_sello:
        doc.add_page_break()
        
        if incluir_firma:
            doc.add_heading('FIRMA DEL PROFESIONAL:', level=3)
            doc.add_paragraph('\n\n_________________________')
            doc.add_paragraph(datos_profesional['nombre_completo'])
            doc.add_paragraph(f"C.I.: {datos_profesional['cedula']}")
        
        if incluir_sello:
            doc.add_heading('SELLO PROFESIONAL:', level=3)
            doc.add_paragraph('🔘 SELLO OFICIAL')
            doc.add_paragraph(f"Mat. Prof.: {datos_profesional['matricula']}")
            doc.add_paragraph(f"RUC: {datos_profesional['ruc']}")
    
    # Pie de página
    doc.add_paragraph('\n\n')
    pie = doc.add_paragraph(f'Este reporte fue generado automáticamente por el Sistema LuMa Obras\n')
    pie.add_run(f'Fecha de generación: {datetime.now().strftime("%d/%m/%Y %H:%M:%S")}\n')
    pie.add_run('© 2025 LuMa Obras - Todos los derechos reservados')
    pie.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    doc.save(response)
    return response

# Funciones similares para otros tipos de reportes...
def generar_reporte_obra_detallada(request, formato, datos_profesional, incluir_firma, incluir_sello):
    """Generar reporte detallado de obras"""
    obras = Obra.objects.all().order_by('-fecha_creacion')[:15]
    # Implementación similar...
    return HttpResponse("Reporte de obras en desarrollo")

def generar_reporte_inventario_materiales(request, formato, datos_profesional, incluir_firma, incluir_sello):
    """Generar reporte de inventario de materiales"""
    materiales = Material.objects.all().order_by('nombre')
    # Implementación similar...
    return HttpResponse("Reporte de inventario en desarrollo")

def generar_reporte_estado_financiero(request, formato, datos_profesional, incluir_firma, incluir_sello):
    """Generar reporte de estado financiero"""
    # Implementación similar...
    return HttpResponse("Reporte financiero en desarrollo")

class GeneradorReportesProfesionales:
    """Clase principal para generar reportes profesionales"""
    
    def __init__(self):
        self.pdf_available = PDF_AVAILABLE
        self.excel_available = EXCEL_AVAILABLE
        self.word_available = WORD_AVAILABLE
    
    def generar_reporte_completo(self, configuracion):
        """Genera un reporte completo según la configuración"""
        tipo_reporte = configuracion.get('tipo_reporte', 'ventas')
        formato = configuracion.get('formato', 'pdf')
        
        # Datos de ejemplo
        datos = self._obtener_datos_reporte(tipo_reporte, configuracion)
        
        if formato == 'pdf':
            return self._generar_pdf(datos, configuracion)
        elif formato == 'excel':
            return self._generar_excel(datos, configuracion)
        elif formato == 'word':
            return self._generar_word(datos, configuracion)
        else:
            raise ValueError(f"Formato no soportado: {formato}")
    
    def _obtener_datos_reporte(self, tipo_reporte, configuracion):
        """Obtiene los datos según el tipo de reporte"""
        if tipo_reporte == 'ventas':
            return {
                'titulo': 'Reporte de Ventas',
                'datos': [
                    {'fecha': '01/12/2024', 'cliente': 'Cliente A', 'monto': 500000},
                    {'fecha': '02/12/2024', 'cliente': 'Cliente B', 'monto': 750000},
                ],
                'total': 1250000
            }
        elif tipo_reporte == 'productos':
            return {
                'titulo': 'Reporte de Productos',
                'datos': Material.objects.all()[:10],
                'total': Material.objects.count()
            }
        else:
            return {
                'titulo': f'Reporte {tipo_reporte.title()}',
                'datos': [],
                'total': 0
            }
    
    def _generar_pdf(self, datos, configuracion):
        """Genera PDF básico"""
        import io
        from reportlab.pdfgen import canvas
        from reportlab.lib.pagesizes import letter
        
        buffer = io.BytesIO()
        p = canvas.Canvas(buffer, pagesize=letter)
        
        # Título
        p.setFont("Helvetica-Bold", 16)
        p.drawString(100, 750, datos['titulo'])
        
        # Fecha
        p.setFont("Helvetica", 12)
        p.drawString(100, 720, f"Fecha: {timezone.now().strftime('%d/%m/%Y')}")
        
        # Contenido básico
        y = 680
        p.drawString(100, y, f"Total de registros: {datos['total']}")
        
        p.showPage()
        p.save()
        
        buffer.seek(0)
        return buffer
    
    def _generar_excel(self, datos, configuracion):
        """Genera Excel básico"""
        import io
        from openpyxl import Workbook
        
        buffer = io.BytesIO()
        wb = Workbook()
        ws = wb.active
        ws.title = "Reporte"
        
        # Título
        ws['A1'] = datos['titulo']
        ws['A2'] = f"Fecha: {timezone.now().strftime('%d/%m/%Y')}"
        ws['A3'] = f"Total: {datos['total']}"
        
        wb.save(buffer)
        buffer.seek(0)
        return buffer
    
    def _generar_word(self, datos, configuracion):
        """Genera Word básico"""
        import io
        from docx import Document
        
        buffer = io.BytesIO()
        doc = Document()
        
        # Título
        doc.add_heading(datos['titulo'], 0)
        doc.add_paragraph(f"Fecha: {timezone.now().strftime('%d/%m/%Y')}")
        doc.add_paragraph(f"Total: {datos['total']}")
        
        doc.save(buffer)
        buffer.seek(0)
        return buffer
    
    def generar_datos_reporte(self, configuracion):
        """Genera datos para reporte"""
        return {
            'titulo': configuracion.get('titulo_personalizado', 'Reporte Profesional'),
            'fecha': timezone.now().strftime('%d/%m/%Y'),
            'tipo': configuracion.get('tipo_reporte', 'general'),
            'resumen': {
                'Total registros': 100,
                'Monto total': '₲ 5,000,000',
                'Promedio': '₲ 50,000'
            }
        }