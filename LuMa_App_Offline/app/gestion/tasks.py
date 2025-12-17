from celery import shared_task
from celery.schedules import crontab
from django.core.management import call_command
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

@shared_task
def generar_reporte_diario():
    """Genera reporte diario automático"""
    from .reportes_profesionales import GeneradorReportesProfesionales
    from .whatsapp_integration import WhatsAppReportSender
    
    try:
        # Configuración del reporte diario
        config = {
            'tipo_reporte': 'ventas',
            'fecha_inicio': (timezone.now() - timedelta(days=1)).date(),
            'fecha_fin': timezone.now().date(),
            'formato': 'pdf',
            'incluir_graficos': True,
            'incluir_firma': True,
            'titulo_personalizado': 'Reporte Diario de Ventas'
        }
        
        # Generar reporte
        generador = GeneradorReportesProfesionales()
        archivo = generador.generar_reporte_completo(config)
        
        # Enviar a administradores
        admins = User.objects.filter(is_staff=True, is_active=True)
        whatsapp = WhatsAppReportSender()
        
        for admin in admins:
            if hasattr(admin, 'profile') and admin.profile.whatsapp_number:
                whatsapp.send_report(
                    admin.profile.whatsapp_number,
                    config,
                    archivo
                )
        
        logger.info("Reporte diario generado y enviado exitosamente")
        return True
        
    except Exception as e:
        logger.error(f"Error generando reporte diario: {e}")
        return False

@shared_task
def generar_reporte_semanal():
    """Genera reporte semanal automático"""
    try:
        config = {
            'tipo_reporte': 'financiero',
            'fecha_inicio': (timezone.now() - timedelta(days=7)).date(),
            'fecha_fin': timezone.now().date(),
            'formato': 'excel',
            'incluir_graficos': True,
            'titulo_personalizado': 'Reporte Semanal Financiero'
        }
        
        from .reportes_profesionales import GeneradorReportesProfesionales
        generador = GeneradorReportesProfesionales()
        generador.generar_reporte_completo(config)
        
        logger.info("Reporte semanal generado exitosamente")
        return True
        
    except Exception as e:
        logger.error(f"Error generando reporte semanal: {e}")
        return False

@shared_task
def generar_reporte_mensual():
    """Genera reporte mensual automático"""
    try:
        config = {
            'tipo_reporte': 'inventario',
            'fecha_inicio': (timezone.now() - timedelta(days=30)).date(),
            'fecha_fin': timezone.now().date(),
            'formato': 'pdf',
            'incluir_graficos': True,
            'titulo_personalizado': 'Reporte Mensual de Inventario'
        }
        
        from .reportes_profesionales import GeneradorReportesProfesionales
        generador = GeneradorReportesProfesionales()
        generador.generar_reporte_completo(config)
        
        logger.info("Reporte mensual generado exitosamente")
        return True
        
    except Exception as e:
        logger.error(f"Error generando reporte mensual: {e}")
        return False

@shared_task
def limpiar_reportes_antiguos():
    """Limpia reportes antiguos del sistema"""
    try:
        import os
        from django.conf import settings
        
        reportes_dir = os.path.join(settings.MEDIA_ROOT, 'reportes')
        if os.path.exists(reportes_dir):
            # Eliminar archivos más antiguos de 30 días
            cutoff_date = timezone.now() - timedelta(days=30)
            
            for filename in os.listdir(reportes_dir):
                filepath = os.path.join(reportes_dir, filename)
                if os.path.isfile(filepath):
                    file_time = datetime.fromtimestamp(os.path.getctime(filepath))
                    if file_time < cutoff_date.replace(tzinfo=None):
                        os.remove(filepath)
                        logger.info(f"Archivo eliminado: {filename}")
        
        logger.info("Limpieza de reportes antiguos completada")
        return True
        
    except Exception as e:
        logger.error(f"Error limpiando reportes antiguos: {e}")
        return False

@shared_task
def backup_base_datos():
    """Realiza backup de la base de datos"""
    try:
        call_command('dbbackup')
        logger.info("Backup de base de datos completado")
        return True
        
    except Exception as e:
        logger.error(f"Error en backup de base de datos: {e}")
        return False

@shared_task
def sincronizar_con_drive():
    """Sincroniza reportes con Google Drive"""
    try:
        from .drive_integration import DriveSync
        
        drive = DriveSync()
        drive.sync_reports()
        
        logger.info("Sincronización con Google Drive completada")
        return True
        
    except Exception as e:
        logger.error(f"Error sincronizando con Google Drive: {e}")
        return False

# Configuración de tareas programadas
from celery.schedules import crontab

CELERY_BEAT_SCHEDULE = {
    'reporte-diario': {
        'task': 'gestion.tasks.generar_reporte_diario',
        'schedule': crontab(hour=8, minute=0),  # 8:00 AM todos los días
    },
    'reporte-semanal': {
        'task': 'gestion.tasks.generar_reporte_semanal',
        'schedule': crontab(hour=9, minute=0, day_of_week=1),  # Lunes 9:00 AM
    },
    'reporte-mensual': {
        'task': 'gestion.tasks.generar_reporte_mensual',
        'schedule': crontab(hour=10, minute=0, day_of_month=1),  # Primer día del mes 10:00 AM
    },
    'limpiar-reportes': {
        'task': 'gestion.tasks.limpiar_reportes_antiguos',
        'schedule': crontab(hour=2, minute=0),  # 2:00 AM todos los días
    },
    'backup-diario': {
        'task': 'gestion.tasks.backup_base_datos',
        'schedule': crontab(hour=3, minute=0),  # 3:00 AM todos los días
    },
    'sync-drive': {
        'task': 'gestion.tasks.sincronizar_con_drive',
        'schedule': crontab(hour=4, minute=0),  # 4:00 AM todos los días
    },
}