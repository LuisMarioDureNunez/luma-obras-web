from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from django.core.mail import send_mail
from django.conf import settings
import json
import uuid

class ReporteColaborativo(models.Model):
    """Modelo para reportes colaborativos multi-usuario"""
    
    ESTADO_CHOICES = [
        ('borrador', 'Borrador'),
        ('revision', 'En Revisión'),
        ('aprobado', 'Aprobado'),
        ('publicado', 'Publicado'),
        ('rechazado', 'Rechazado'),
    ]
    
    TIPO_CHOICES = [
        ('ventas', 'Ventas'),
        ('productos', 'Productos'),
        ('financiero', 'Financiero'),
        ('inventario', 'Inventario'),
        ('personalizado', 'Personalizado'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    titulo = models.CharField(max_length=200)
    descripcion = models.TextField(blank=True)
    tipo = models.CharField(max_length=20, choices=TIPO_CHOICES)
    estado = models.CharField(max_length=20, choices=ESTADO_CHOICES, default='borrador')
    
    # Usuarios involucrados
    creador = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reportes_creados')
    colaboradores = models.ManyToManyField(User, through='ColaboradorReporte', related_name='reportes_colaborando')
    
    # Configuración del reporte
    configuracion = models.JSONField(default=dict)
    
    # Fechas
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_modificacion = models.DateTimeField(auto_now=True)
    fecha_publicacion = models.DateTimeField(null=True, blank=True)
    
    # Archivos generados
    archivo_pdf = models.FileField(upload_to='reportes_colaborativos/', null=True, blank=True)
    archivo_excel = models.FileField(upload_to='reportes_colaborativos/', null=True, blank=True)
    archivo_word = models.FileField(upload_to='reportes_colaborativos/', null=True, blank=True)
    
    class Meta:
        ordering = ['-fecha_modificacion']
        verbose_name = 'Reporte Colaborativo'
        verbose_name_plural = 'Reportes Colaborativos'
    
    def __str__(self):
        return f"{self.titulo} - {self.get_estado_display()}"
    
    def puede_editar(self, usuario):
        """Verifica si el usuario puede editar el reporte"""
        if self.creador == usuario:
            return True
        
        colaborador = self.colaboradores_detalle.filter(
            usuario=usuario,
            rol__in=['editor', 'admin']
        ).first()
        
        return colaborador is not None
    
    def puede_aprobar(self, usuario):
        """Verifica si el usuario puede aprobar el reporte"""
        if self.creador == usuario:
            return True
        
        colaborador = self.colaboradores_detalle.filter(
            usuario=usuario,
            rol='admin'
        ).first()
        
        return colaborador is not None

class ColaboradorReporte(models.Model):
    """Modelo intermedio para colaboradores de reportes"""
    
    ROL_CHOICES = [
        ('viewer', 'Solo Lectura'),
        ('editor', 'Editor'),
        ('admin', 'Administrador'),
    ]
    
    reporte = models.ForeignKey(ReporteColaborativo, on_delete=models.CASCADE, related_name='colaboradores_detalle')
    usuario = models.ForeignKey(User, on_delete=models.CASCADE)
    rol = models.CharField(max_length=10, choices=ROL_CHOICES, default='viewer')
    fecha_invitacion = models.DateTimeField(auto_now_add=True)
    fecha_aceptacion = models.DateTimeField(null=True, blank=True)
    activo = models.BooleanField(default=True)
    
    class Meta:
        unique_together = ['reporte', 'usuario']
        verbose_name = 'Colaborador de Reporte'
        verbose_name_plural = 'Colaboradores de Reportes'

class ComentarioReporte(models.Model):
    """Comentarios en reportes colaborativos"""
    
    reporte = models.ForeignKey(ReporteColaborativo, on_delete=models.CASCADE, related_name='comentarios')
    usuario = models.ForeignKey(User, on_delete=models.CASCADE)
    comentario = models.TextField()
    fecha_comentario = models.DateTimeField(auto_now_add=True)
    resuelto = models.BooleanField(default=False)
    
    # Para respuestas a comentarios
    comentario_padre = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='respuestas')
    
    class Meta:
        ordering = ['-fecha_comentario']
        verbose_name = 'Comentario de Reporte'
        verbose_name_plural = 'Comentarios de Reportes'

class VersionReporte(models.Model):
    """Historial de versiones de reportes"""
    
    reporte = models.ForeignKey(ReporteColaborativo, on_delete=models.CASCADE, related_name='versiones')
    numero_version = models.PositiveIntegerField()
    usuario_modificacion = models.ForeignKey(User, on_delete=models.CASCADE)
    fecha_version = models.DateTimeField(auto_now_add=True)
    cambios_realizados = models.TextField()
    configuracion_version = models.JSONField()
    
    class Meta:
        unique_together = ['reporte', 'numero_version']
        ordering = ['-numero_version']
        verbose_name = 'Versión de Reporte'
        verbose_name_plural = 'Versiones de Reportes'

class GestorReportesColaborativos:
    """Gestor para operaciones de reportes colaborativos"""
    
    @staticmethod
    def crear_reporte(usuario, titulo, tipo, configuracion, descripcion=""):
        """Crea un nuevo reporte colaborativo"""
        reporte = ReporteColaborativo.objects.create(
            titulo=titulo,
            descripcion=descripcion,
            tipo=tipo,
            creador=usuario,
            configuracion=configuracion
        )
        
        # Crear primera versión
        VersionReporte.objects.create(
            reporte=reporte,
            numero_version=1,
            usuario_modificacion=usuario,
            cambios_realizados="Versión inicial",
            configuracion_version=configuracion
        )
        
        return reporte
    
    @staticmethod
    def invitar_colaborador(reporte, usuario_invitado, rol, usuario_invitador):
        """Invita un colaborador al reporte"""
        if not reporte.puede_editar(usuario_invitador):
            raise PermissionError("No tienes permisos para invitar colaboradores")
        
        colaborador, created = ColaboradorReporte.objects.get_or_create(
            reporte=reporte,
            usuario=usuario_invitado,
            defaults={'rol': rol}
        )
        
        if created:
            # Enviar notificación por email
            send_mail(
                f'Invitación a colaborar en reporte: {reporte.titulo}',
                f'Has sido invitado a colaborar en el reporte "{reporte.titulo}" con rol de {colaborador.get_rol_display()}.',
                settings.DEFAULT_FROM_EMAIL,
                [usuario_invitado.email],
                fail_silently=False,
            )
        
        return colaborador
    
    @staticmethod
    def actualizar_reporte(reporte, usuario, nueva_configuracion, cambios=""):
        """Actualiza configuración del reporte y crea nueva versión"""
        if not reporte.puede_editar(usuario):
            raise PermissionError("No tienes permisos para editar este reporte")
        
        # Obtener número de versión siguiente
        ultima_version = reporte.versiones.first()
        numero_version = (ultima_version.numero_version + 1) if ultima_version else 1
        
        # Crear nueva versión
        VersionReporte.objects.create(
            reporte=reporte,
            numero_version=numero_version,
            usuario_modificacion=usuario,
            cambios_realizados=cambios or "Actualización de configuración",
            configuracion_version=nueva_configuracion
        )
        
        # Actualizar reporte
        reporte.configuracion = nueva_configuracion
        reporte.save()
        
        # Notificar a colaboradores
        GestorReportesColaborativos._notificar_cambios(reporte, usuario, cambios)
        
        return reporte
    
    @staticmethod
    def cambiar_estado(reporte, nuevo_estado, usuario, comentario=""):
        """Cambia el estado del reporte"""
        if nuevo_estado == 'aprobado' and not reporte.puede_aprobar(usuario):
            raise PermissionError("No tienes permisos para aprobar este reporte")
        
        estado_anterior = reporte.estado
        reporte.estado = nuevo_estado
        
        if nuevo_estado == 'publicado':
            reporte.fecha_publicacion = timezone.now()
        
        reporte.save()
        
        # Agregar comentario del cambio de estado
        if comentario:
            ComentarioReporte.objects.create(
                reporte=reporte,
                usuario=usuario,
                comentario=f"Estado cambiado de {estado_anterior} a {nuevo_estado}: {comentario}"
            )
        
        # Notificar cambio de estado
        GestorReportesColaborativos._notificar_cambio_estado(reporte, estado_anterior, nuevo_estado, usuario)
        
        return reporte
    
    @staticmethod
    def agregar_comentario(reporte, usuario, comentario, comentario_padre=None):
        """Agrega comentario al reporte"""
        return ComentarioReporte.objects.create(
            reporte=reporte,
            usuario=usuario,
            comentario=comentario,
            comentario_padre=comentario_padre
        )
    
    @staticmethod
    def _notificar_cambios(reporte, usuario_modificador, cambios):
        """Notifica cambios a colaboradores"""
        colaboradores = reporte.colaboradores.exclude(id=usuario_modificador.id)
        
        for colaborador in colaboradores:
            send_mail(
                f'Reporte actualizado: {reporte.titulo}',
                f'El reporte "{reporte.titulo}" ha sido actualizado por {usuario_modificador.get_full_name() or usuario_modificador.username}.\n\nCambios: {cambios}',
                settings.DEFAULT_FROM_EMAIL,
                [colaborador.email],
                fail_silently=True,
            )
    
    @staticmethod
    def _notificar_cambio_estado(reporte, estado_anterior, nuevo_estado, usuario):
        """Notifica cambio de estado a colaboradores"""
        colaboradores = reporte.colaboradores.exclude(id=usuario.id)
        
        for colaborador in colaboradores:
            send_mail(
                f'Cambio de estado en reporte: {reporte.titulo}',
                f'El reporte "{reporte.titulo}" ha cambiado de estado de {estado_anterior} a {nuevo_estado}.',
                settings.DEFAULT_FROM_EMAIL,
                [colaborador.email],
                fail_silently=True,
            )
    
    @staticmethod
    def obtener_reportes_usuario(usuario):
        """Obtiene todos los reportes donde el usuario participa"""
        reportes_creados = ReporteColaborativo.objects.filter(creador=usuario)
        reportes_colaborando = ReporteColaborativo.objects.filter(colaboradores=usuario)
        
        return (reportes_creados | reportes_colaborando).distinct()
    
    @staticmethod
    def generar_reporte_final(reporte, formato='pdf'):
        """Genera archivo final del reporte colaborativo"""
        from .reportes_profesionales import GeneradorReportesProfesionales
        
        if reporte.estado != 'aprobado':
            raise ValueError("Solo se pueden generar reportes aprobados")
        
        generador = GeneradorReportesProfesionales()
        archivo = generador.generar_reporte_completo(reporte.configuracion)
        
        # Guardar archivo según formato
        if formato == 'pdf':
            reporte.archivo_pdf.save(f'{reporte.titulo}.pdf', archivo)
        elif formato == 'excel':
            reporte.archivo_excel.save(f'{reporte.titulo}.xlsx', archivo)
        elif formato == 'word':
            reporte.archivo_word.save(f'{reporte.titulo}.docx', archivo)
        
        reporte.save()
        return archivo