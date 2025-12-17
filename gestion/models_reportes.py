from django.db import models
from django.contrib.auth import get_user_model
from django.conf import settings
from django.utils import timezone
import uuid

User = get_user_model()

class ConfiguracionEmpresa(models.Model):
    """Configuración de datos de empresa para reportes"""
    
    nombre_empresa = models.CharField(max_length=200, default='Mi Tienda Premium')
    direccion = models.CharField(max_length=300, blank=True)
    telefono = models.CharField(max_length=50, blank=True)
    email = models.EmailField(blank=True)
    ruc = models.CharField(max_length=50, blank=True)
    
    # Archivos
    logo = models.ImageField(upload_to='empresa/logos/', null=True, blank=True)
    firma_digital = models.ImageField(upload_to='empresa/firmas/', null=True, blank=True)
    sello_empresa = models.ImageField(upload_to='empresa/sellos/', null=True, blank=True)
    
    # Configuración
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_modificacion = models.DateTimeField(auto_now=True)
    activo = models.BooleanField(default=True)
    
    class Meta:
        verbose_name = 'Configuración de Empresa'
        verbose_name_plural = 'Configuraciones de Empresa'
    
    def __str__(self):
        return self.nombre_empresa

class HistorialReporte(models.Model):
    """Historial de reportes generados"""
    
    TIPO_CHOICES = [
        ('ventas', 'Ventas'),
        ('productos', 'Productos'),
        ('usuarios', 'Usuarios'),
        ('inventario', 'Inventario'),
        ('financiero', 'Financiero'),
    ]
    
    FORMATO_CHOICES = [
        ('pdf', 'PDF'),
        ('excel', 'Excel'),
        ('word', 'Word'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='reportes_generados')
    tipo_reporte = models.CharField(max_length=20, choices=TIPO_CHOICES)
    formato = models.CharField(max_length=10, choices=FORMATO_CHOICES)
    titulo = models.CharField(max_length=200)
    
    # Configuración utilizada
    configuracion = models.JSONField(default=dict)
    
    # Archivos generados
    archivo = models.FileField(upload_to='reportes_generados/', null=True, blank=True)
    
    # Fechas
    fecha_generacion = models.DateTimeField(auto_now_add=True)
    fecha_inicio_datos = models.DateField()
    fecha_fin_datos = models.DateField()
    
    # Estadísticas
    tiempo_generacion = models.FloatField(null=True, blank=True)  # En segundos
    tamaño_archivo = models.IntegerField(null=True, blank=True)  # En bytes
    
    class Meta:
        ordering = ['-fecha_generacion']
        verbose_name = 'Historial de Reporte'
        verbose_name_plural = 'Historial de Reportes'
    
    def __str__(self):
        return f"{self.get_tipo_reporte_display()} - {self.fecha_generacion.strftime('%d/%m/%Y %H:%M')}"