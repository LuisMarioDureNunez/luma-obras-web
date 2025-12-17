"""
URL configuration for LuMa_Obras project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.urls import path
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    # API (comentado hasta instalar rest_framework)
    # path('api/v1/', include('gestion.api.urls')),
    
    # WebSocket para notificaciones (comentado hasta instalar channels)
    # path('ws/', include('gestion.routing')),
    
    path('admin/', admin.site.urls),
    path('', include('gestion.urls')),  # Incluir URLs de la app gestión
    path('accounts/', include('django.contrib.auth.urls')),  # URLs de autenticación
    
    # Sistema de reportes profesionales
    path('reportes/', include('gestion.urls_reportes')),
]

# Service Worker para PWA
from django.views.generic import TemplateView
from django.http import HttpResponse
import os

def service_worker(request):
    sw_path = os.path.join(settings.BASE_DIR, 'static', 'js', 'sw.js')
    with open(sw_path, 'r') as f:
        content = f.read()
    return HttpResponse(content, content_type='application/javascript')

urlpatterns += [
    path('sw.js', service_worker, name='service_worker'),
]

# Servir archivos multimedia en desarrollo
if settings.DEBUG:
 urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)