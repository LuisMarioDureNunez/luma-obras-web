import os
from celery import Celery
from django.conf import settings

# Configurar Django settings para Celery
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mi_tienda.settings')

app = Celery('mi_tienda')

# Configuración de Celery
app.config_from_object('django.conf:settings', namespace='CELERY')

# Configuración específica
app.conf.update(
    broker_url='redis://localhost:6379/0',
    result_backend='redis://localhost:6379/0',
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='America/Asuncion',
    enable_utc=True,
    
    # Configuración de beat scheduler
    beat_scheduler='django_celery_beat.schedulers:DatabaseScheduler',
    
    # Configuración de tareas
    task_routes={
        'gestion.tasks.generar_reporte_diario': {'queue': 'reportes'},
        'gestion.tasks.generar_reporte_semanal': {'queue': 'reportes'},
        'gestion.tasks.generar_reporte_mensual': {'queue': 'reportes'},
        'gestion.tasks.send_scheduled_report': {'queue': 'notifications'},
    },
    
    # Configuración de workers
    worker_prefetch_multiplier=1,
    task_acks_late=True,
    worker_max_tasks_per_child=1000,
)

# Auto-descubrir tareas
app.autodiscover_tasks()

# Configuración de tareas programadas
from celery.schedules import crontab

app.conf.beat_schedule = {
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

@app.task(bind=True)
def debug_task(self):
    print(f'Request: {self.request!r}')