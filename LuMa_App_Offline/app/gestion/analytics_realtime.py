import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.views import View
from django.db.models import Sum, Count, Avg
from django.utils import timezone
from datetime import datetime, timedelta
from channels.generic.websocket import AsyncWebsocketConsumer
from .models import Producto, Pedido, Usuario
import asyncio

class AnalyticsRealtimeView(View):
    """Vista para datos de analytics en tiempo real"""
    
    def get(self, request):
        """Obtiene datos actualizados del dashboard"""
        try:
            # Datos de hoy
            hoy = timezone.now().date()
            
            # Ventas del día
            ventas_hoy = Pedido.objects.filter(
                fecha_pedido__date=hoy,
                estado='completado'
            ).aggregate(
                total=Sum('total'),
                cantidad=Count('id')
            )
            
            # Productos más vendidos
            productos_top = Pedido.objects.filter(
                fecha_pedido__date=hoy,
                estado='completado'
            ).values(
                'producto__nombre'
            ).annotate(
                cantidad=Sum('cantidad'),
                ingresos=Sum('total')
            ).order_by('-cantidad')[:5]
            
            # Usuarios activos
            usuarios_activos = Usuario.objects.filter(
                last_login__date=hoy
            ).count()
            
            # Stock bajo
            stock_bajo = Producto.objects.filter(
                stock__lt=10,
                activo=True
            ).count()
            
            # Tendencia de ventas (últimos 7 días)
            ventas_semana = []
            for i in range(7):
                fecha = hoy - timedelta(days=i)
                ventas_dia = Pedido.objects.filter(
                    fecha_pedido__date=fecha,
                    estado='completado'
                ).aggregate(total=Sum('total'))['total'] or 0
                
                ventas_semana.append({
                    'fecha': fecha.strftime('%d/%m'),
                    'ventas': float(ventas_dia)
                })
            
            ventas_semana.reverse()
            
            # Datos en tiempo real
            data = {
                'timestamp': timezone.now().isoformat(),
                'ventas_hoy': {
                    'total': float(ventas_hoy['total'] or 0),
                    'cantidad': ventas_hoy['cantidad'] or 0
                },
                'productos_top': list(productos_top),
                'usuarios_activos': usuarios_activos,
                'stock_bajo': stock_bajo,
                'tendencia_ventas': ventas_semana,
                'alertas': self._get_alertas()
            }
            
            return JsonResponse(data)
            
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
    
    def _get_alertas(self):
        """Obtiene alertas del sistema"""
        alertas = []
        
        # Stock bajo
        productos_stock_bajo = Producto.objects.filter(
            stock__lt=5,
            activo=True
        ).count()
        
        if productos_stock_bajo > 0:
            alertas.append({
                'tipo': 'warning',
                'mensaje': f'{productos_stock_bajo} productos con stock crítico',
                'icono': 'fas fa-exclamation-triangle'
            })
        
        # Pedidos pendientes
        pedidos_pendientes = Pedido.objects.filter(
            estado='pendiente'
        ).count()
        
        if pedidos_pendientes > 5:
            alertas.append({
                'tipo': 'info',
                'mensaje': f'{pedidos_pendientes} pedidos pendientes de procesar',
                'icono': 'fas fa-clock'
            })
        
        return alertas

class RealtimeConsumer(AsyncWebsocketConsumer):
    """WebSocket consumer para datos en tiempo real"""
    
    async def connect(self):
        self.room_group_name = 'analytics_realtime'
        
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        
        await self.accept()
        
        # Enviar datos iniciales
        await self.send_analytics_update()
        
        # Programar actualizaciones periódicas
        asyncio.create_task(self.periodic_updates())
    
    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )
    
    async def receive(self, text_data):
        """Maneja mensajes del cliente"""
        try:
            data = json.loads(text_data)
            
            if data.get('action') == 'request_update':
                await self.send_analytics_update()
                
        except json.JSONDecodeError:
            pass
    
    async def send_analytics_update(self):
        """Envía actualización de analytics"""
        try:
            # Obtener datos actualizados
            analytics_view = AnalyticsRealtimeView()
            response = analytics_view.get(None)
            
            if response.status_code == 200:
                data = json.loads(response.content)
                
                await self.send(text_data=json.dumps({
                    'type': 'analytics_update',
                    'data': data
                }))
                
        except Exception as e:
            await self.send(text_data=json.dumps({
                'type': 'error',
                'message': str(e)
            }))
    
    async def periodic_updates(self):
        """Envía actualizaciones periódicas cada 30 segundos"""
        while True:
            await asyncio.sleep(30)
            await self.send_analytics_update()

class MetricasAvanzadas:
    """Clase para métricas avanzadas del negocio"""
    
    @staticmethod
    def calcular_kpis():
        """Calcula KPIs principales del negocio"""
        hoy = timezone.now().date()
        mes_actual = hoy.replace(day=1)
        mes_anterior = (mes_actual - timedelta(days=1)).replace(day=1)
        
        # Ventas del mes actual
        ventas_mes = Pedido.objects.filter(
            fecha_pedido__date__gte=mes_actual,
            estado='completado'
        ).aggregate(
            total=Sum('total'),
            cantidad=Count('id')
        )
        
        # Ventas del mes anterior
        ventas_mes_anterior = Pedido.objects.filter(
            fecha_pedido__date__gte=mes_anterior,
            fecha_pedido__date__lt=mes_actual,
            estado='completado'
        ).aggregate(
            total=Sum('total'),
            cantidad=Count('id')
        )
        
        # Calcular crecimiento
        crecimiento_ventas = 0
        if ventas_mes_anterior['total']:
            crecimiento_ventas = (
                (ventas_mes['total'] - ventas_mes_anterior['total']) / 
                ventas_mes_anterior['total'] * 100
            )
        
        # Ticket promedio
        ticket_promedio = 0
        if ventas_mes['cantidad']:
            ticket_promedio = ventas_mes['total'] / ventas_mes['cantidad']
        
        # Productos más rentables
        productos_rentables = Pedido.objects.filter(
            fecha_pedido__date__gte=mes_actual,
            estado='completado'
        ).values(
            'producto__nombre',
            'producto__precio'
        ).annotate(
            cantidad_vendida=Sum('cantidad'),
            ingresos_totales=Sum('total')
        ).order_by('-ingresos_totales')[:10]
        
        return {
            'ventas_mes': float(ventas_mes['total'] or 0),
            'pedidos_mes': ventas_mes['cantidad'] or 0,
            'crecimiento_ventas': round(crecimiento_ventas, 2),
            'ticket_promedio': round(float(ticket_promedio or 0), 2),
            'productos_rentables': list(productos_rentables)
        }
    
    @staticmethod
    def analisis_clientes():
        """Análisis de comportamiento de clientes"""
        # Clientes más frecuentes
        clientes_frecuentes = Pedido.objects.filter(
            estado='completado'
        ).values(
            'usuario__username',
            'usuario__email'
        ).annotate(
            total_pedidos=Count('id'),
            total_gastado=Sum('total')
        ).order_by('-total_pedidos')[:10]
        
        # Nuevos clientes este mes
        hoy = timezone.now().date()
        mes_actual = hoy.replace(day=1)
        
        nuevos_clientes = Usuario.objects.filter(
            date_joined__date__gte=mes_actual
        ).count()
        
        return {
            'clientes_frecuentes': list(clientes_frecuentes),
            'nuevos_clientes_mes': nuevos_clientes
        }
    
    @staticmethod
    def predicciones_ventas():
        """Predicciones simples basadas en tendencias"""
        # Obtener ventas de los últimos 30 días
        hoy = timezone.now().date()
        hace_30_dias = hoy - timedelta(days=30)
        
        ventas_diarias = []
        for i in range(30):
            fecha = hace_30_dias + timedelta(days=i)
            ventas_dia = Pedido.objects.filter(
                fecha_pedido__date=fecha,
                estado='completado'
            ).aggregate(total=Sum('total'))['total'] or 0
            
            ventas_diarias.append(float(ventas_dia))
        
        # Calcular tendencia simple (promedio móvil)
        if len(ventas_diarias) >= 7:
            promedio_semanal = sum(ventas_diarias[-7:]) / 7
            tendencia = "creciente" if promedio_semanal > sum(ventas_diarias[:7]) / 7 else "decreciente"
        else:
            promedio_semanal = sum(ventas_diarias) / len(ventas_diarias) if ventas_diarias else 0
            tendencia = "estable"
        
        return {
            'promedio_semanal': round(promedio_semanal, 2),
            'tendencia': tendencia,
            'prediccion_proxima_semana': round(promedio_semanal * 7, 2)
        }