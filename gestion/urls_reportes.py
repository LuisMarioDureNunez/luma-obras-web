from django.urls import path
from . import views

urlpatterns = [
    # Dashboard principal
    path('', views.reportes_profesionales, name='reportes_profesionales'),
    
    # Reportes profesionales
    path('generar/', views.generar_reporte_profesional, name='generar_reporte_profesional'),
    path('configuracion/', views.configuracion_empresa, name='configuracion_empresa'),
    path('preview/', views.preview_reporte, name='preview_reporte'),
    
    # Exportaciones específicas
    path('exportar/ventas/<str:formato>/', views.exportar_ventas, name='exportar_ventas'),
    path('exportar/productos/<str:formato>/', views.exportar_productos, name='exportar_productos'),
    path('exportar/usuarios/<str:formato>/', views.exportar_usuarios, name='exportar_usuarios'),
    path('exportar/inventario/<str:formato>/', views.exportar_inventario, name='exportar_inventario'),
    path('exportar/financiero/<str:formato>/', views.exportar_financiero, name='exportar_financiero'),
    
    # API endpoints para datos dinámicos
    path('api/datos-reporte/<str:tipo>/', views.obtener_datos_reporte, name='obtener_datos_reporte'),
    path('api/estadisticas-rapidas/', views.estadisticas_rapidas, name='estadisticas_rapidas'),
]