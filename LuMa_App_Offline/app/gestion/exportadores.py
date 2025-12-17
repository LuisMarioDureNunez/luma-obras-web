import io
import xlsxwriter
from docx import Document
from docx.shared import Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from django.http import HttpResponse
from django.conf import settings
import os
from datetime import datetime

class ExportadorExcel:
    def __init__(self, datos, configuracion):
        self.datos = datos
        self.configuracion = configuracion
    
    def generar(self):
        output = io.BytesIO()
        workbook = xlsxwriter.Workbook(output)
        worksheet = workbook.add_worksheet('Reporte')
        
        # Formatos
        header_format = workbook.add_format({
            'bold': True,
            'font_size': 14,
            'bg_color': '#4472C4',
            'font_color': 'white',
            'align': 'center'
        })
        
        title_format = workbook.add_format({
            'bold': True,
            'font_size': 16,
            'align': 'center'
        })
        
        # Título
        worksheet.merge_range('A1:F1', self.configuracion.get('titulo', 'Reporte Profesional'), title_format)
        worksheet.write('A2', f"Fecha: {datetime.now().strftime('%d/%m/%Y')}")
        worksheet.write('A3', f"Empresa: {self.configuracion.get('empresa', 'Mi Tienda Premium')}")
        
        # Headers
        row = 5
        if self.datos.get('tipo') == 'ventas':
            headers = ['Fecha', 'Cliente', 'Producto', 'Cantidad', 'Precio Unit.', 'Total']
            for col, header in enumerate(headers):
                worksheet.write(row, col, header, header_format)
            
            row += 1
            for venta in self.datos.get('ventas', []):
                worksheet.write(row, 0, venta.get('fecha', ''))
                worksheet.write(row, 1, venta.get('cliente', ''))
                worksheet.write(row, 2, venta.get('producto', ''))
                worksheet.write(row, 3, venta.get('cantidad', 0))
                worksheet.write(row, 4, f"₲ {venta.get('precio_unitario', 0):,.0f}")
                worksheet.write(row, 5, f"₲ {venta.get('total', 0):,.0f}")
                row += 1
        
        elif self.datos.get('tipo') == 'productos':
            headers = ['Código', 'Nombre', 'Categoría', 'Stock', 'Precio', 'Estado']
            for col, header in enumerate(headers):
                worksheet.write(row, col, header, header_format)
            
            row += 1
            for producto in self.datos.get('productos', []):
                worksheet.write(row, 0, producto.get('codigo', ''))
                worksheet.write(row, 1, producto.get('nombre', ''))
                worksheet.write(row, 2, producto.get('categoria', ''))
                worksheet.write(row, 3, producto.get('stock', 0))
                worksheet.write(row, 4, f"₲ {producto.get('precio', 0):,.0f}")
                worksheet.write(row, 5, producto.get('estado', ''))
                row += 1
        
        # Resumen
        if self.datos.get('resumen'):
            row += 2
            worksheet.write(row, 0, 'RESUMEN:', header_format)
            row += 1
            for key, value in self.datos['resumen'].items():
                worksheet.write(row, 0, key)
                worksheet.write(row, 1, str(value))
                row += 1
        
        workbook.close()
        output.seek(0)
        return output

class ExportadorWord:
    def __init__(self, datos, configuracion):
        self.datos = datos
        self.configuracion = configuracion
    
    def generar(self):
        doc = Document()
        
        # Encabezado
        header = doc.sections[0].header
        header_para = header.paragraphs[0]
        header_para.text = self.configuracion.get('empresa', 'Mi Tienda Premium')
        header_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        # Título
        title = doc.add_heading(self.configuracion.get('titulo', 'Reporte Profesional'), 0)
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        # Información general
        info_para = doc.add_paragraph()
        info_para.add_run(f"Fecha de generación: {datetime.now().strftime('%d/%m/%Y %H:%M')}\n")
        info_para.add_run(f"Generado por: {self.configuracion.get('usuario', 'Sistema')}\n")
        info_para.add_run(f"Período: {self.configuracion.get('fecha_inicio', '')} - {self.configuracion.get('fecha_fin', '')}")
        
        # Contenido según tipo
        if self.datos.get('tipo') == 'ventas':
            doc.add_heading('Detalle de Ventas', level=1)
            
            # Tabla de ventas
            table = doc.add_table(rows=1, cols=6)
            table.style = 'Table Grid'
            hdr_cells = table.rows[0].cells
            hdr_cells[0].text = 'Fecha'
            hdr_cells[1].text = 'Cliente'
            hdr_cells[2].text = 'Producto'
            hdr_cells[3].text = 'Cantidad'
            hdr_cells[4].text = 'Precio Unit.'
            hdr_cells[5].text = 'Total'
            
            for venta in self.datos.get('ventas', []):
                row_cells = table.add_row().cells
                row_cells[0].text = str(venta.get('fecha', ''))
                row_cells[1].text = str(venta.get('cliente', ''))
                row_cells[2].text = str(venta.get('producto', ''))
                row_cells[3].text = str(venta.get('cantidad', 0))
                row_cells[4].text = f"₲ {venta.get('precio_unitario', 0):,.0f}"
                row_cells[5].text = f"₲ {venta.get('total', 0):,.0f}"
        
        elif self.datos.get('tipo') == 'productos':
            doc.add_heading('Inventario de Productos', level=1)
            
            table = doc.add_table(rows=1, cols=6)
            table.style = 'Table Grid'
            hdr_cells = table.rows[0].cells
            hdr_cells[0].text = 'Código'
            hdr_cells[1].text = 'Nombre'
            hdr_cells[2].text = 'Categoría'
            hdr_cells[3].text = 'Stock'
            hdr_cells[4].text = 'Precio'
            hdr_cells[5].text = 'Estado'
            
            for producto in self.datos.get('productos', []):
                row_cells = table.add_row().cells
                row_cells[0].text = str(producto.get('codigo', ''))
                row_cells[1].text = str(producto.get('nombre', ''))
                row_cells[2].text = str(producto.get('categoria', ''))
                row_cells[3].text = str(producto.get('stock', 0))
                row_cells[4].text = f"₲ {producto.get('precio', 0):,.0f}"
                row_cells[5].text = str(producto.get('estado', ''))
        
        # Resumen
        if self.datos.get('resumen'):
            doc.add_heading('Resumen Ejecutivo', level=1)
            for key, value in self.datos['resumen'].items():
                p = doc.add_paragraph()
                p.add_run(f"{key}: ").bold = True
                p.add_run(str(value))
        
        # Observaciones
        if self.configuracion.get('observaciones'):
            doc.add_heading('Observaciones', level=1)
            doc.add_paragraph(self.configuracion['observaciones'])
        
        # Firma y sello
        if self.configuracion.get('incluir_firma') or self.configuracion.get('incluir_sello'):
            doc.add_page_break()
            doc.add_heading('Validación', level=1)
            
            firma_para = doc.add_paragraph()
            firma_para.add_run('\n\n_________________________\n')
            firma_para.add_run('Firma Autorizada\n')
            firma_para.add_run(f"{self.configuracion.get('empresa', 'Mi Tienda Premium')}")
            firma_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        # Guardar en memoria
        output = io.BytesIO()
        doc.save(output)
        output.seek(0)
        return output

def generar_respuesta_http(archivo, formato, nombre_archivo):
    """Genera respuesta HTTP para descarga de archivo"""
    if formato == 'excel':
        content_type = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        extension = '.xlsx'
    elif formato == 'word':
        content_type = 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
        extension = '.docx'
    else:
        content_type = 'application/pdf'
        extension = '.pdf'
    
    response = HttpResponse(
        archivo.getvalue(),
        content_type=content_type
    )
    response['Content-Disposition'] = f'attachment; filename="{nombre_archivo}{extension}"'
    return response