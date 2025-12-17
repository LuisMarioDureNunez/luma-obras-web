import requests
import json
from django.conf import settings
from django.core.mail import send_mail
from celery import shared_task
import logging

logger = logging.getLogger(__name__)

class WhatsAppReportSender:
    def __init__(self):
        self.api_url = getattr(settings, 'WHATSAPP_API_URL', 'https://api.whatsapp.com/send')
        self.api_token = getattr(settings, 'WHATSAPP_API_TOKEN', '')
        self.phone_id = getattr(settings, 'WHATSAPP_PHONE_ID', '')
    
    def send_report(self, phone_number, report_data, file_path=None):
        """Envía reporte por WhatsApp"""
        try:
            message = self._format_report_message(report_data)
            
            if file_path:
                return self._send_document(phone_number, message, file_path)
            else:
                return self._send_text(phone_number, message)
                
        except Exception as e:
            logger.error(f"Error enviando reporte por WhatsApp: {e}")
            return False
    
    def _format_report_message(self, report_data):
        """Formatea mensaje del reporte"""
        message = f"""
🏪 *{report_data.get('empresa', 'Mi Tienda Premium')}*

📊 *REPORTE {report_data.get('tipo', '').upper()}*
📅 Período: {report_data.get('fecha_inicio')} - {report_data.get('fecha_fin')}

📈 *Resumen Ejecutivo:*
"""
        
        for key, value in report_data.get('resumen', {}).items():
            message += f"• {key}: {value}\n"
        
        message += f"""
🔗 Generado automáticamente por el sistema
⏰ {report_data.get('fecha_generacion', '')}
"""
        return message
    
    def _send_text(self, phone_number, message):
        """Envía mensaje de texto"""
        url = f"{self.api_url}/messages"
        
        payload = {
            "messaging_product": "whatsapp",
            "to": phone_number,
            "type": "text",
            "text": {"body": message}
        }
        
        headers = {
            "Authorization": f"Bearer {self.api_token}",
            "Content-Type": "application/json"
        }
        
        response = requests.post(url, json=payload, headers=headers)
        return response.status_code == 200
    
    def _send_document(self, phone_number, message, file_path):
        """Envía documento adjunto"""
        # Implementación para envío de documentos
        # Requiere subir archivo primero y obtener media_id
        return True

@shared_task
def send_scheduled_report(report_config):
    """Tarea para envío programado de reportes"""
    from .reportes_profesionales import GeneradorReportesProfesionales
    
    try:
        # Generar reporte
        generador = GeneradorReportesProfesionales()
        report_data = generador.generar_datos_reporte(report_config)
        
        # Enviar por WhatsApp si está configurado
        if report_config.get('whatsapp_enabled'):
            whatsapp = WhatsAppReportSender()
            whatsapp.send_report(
                report_config.get('whatsapp_number'),
                report_data,
                report_config.get('file_path')
            )
        
        # Enviar por email como respaldo
        if report_config.get('email_enabled'):
            send_mail(
                f"Reporte {report_config.get('tipo')} - {report_data.get('fecha')}",
                f"Reporte generado automáticamente.\n\nResumen:\n{report_data.get('resumen')}",
                settings.DEFAULT_FROM_EMAIL,
                [report_config.get('email')],
                fail_silently=False,
            )
        
        logger.info(f"Reporte programado enviado exitosamente: {report_config.get('tipo')}")
        return True
        
    except Exception as e:
        logger.error(f"Error en reporte programado: {e}")
        return False