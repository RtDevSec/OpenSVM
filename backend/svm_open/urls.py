from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
# ============== API REST USUARIO ===========
from apps.user.views import get_or_create_user, update_user

# ============== API REST HOSTS ============
from apps.hosts.views import HostListAPIView, HostCreateAPIView, HostUpdateAPIView, HostDeleteAPIView, PublicNotificationListAPIView, ToggleNotificationReadAPIView
from apps.hosts.api_software import (
    ReportSoftwareAPIView,
    SoftwareDetailAPIView,
    UpdateSoftwareAPIView,
    CVECountersAPIView
)
# API IA GENERATOR - GOOGLE GEMINI
from apps.ai.views import GenerarMitigacionIAAPIView # Modulo Integral con IA para soluciones
from apps.ai.views import EstadosMitigacionAPIView # Modulo Estado de Generación
# ============== API REST WEATHER ==========
from apps.weather.api_weather import (
    get_weather,
    select_city,
    get_last_city,
    search_city,
)

# ============== API REST EVENTS ==========
from apps.events.views import EventListCreateAPIView, EventRetrieveUpdateDeleteAPIView
# ============== AGENTES GENERADORES =======
from apps.hosts.agent_view import (
    descargar_agente_linux,
    descargar_agente_mac,
    descargar_agente_windows
)

# ============== ENDPOINT LATEX PDF =======
from apps.informes.views import informe_hosts_view

urlpatterns = [
    path('admin/', admin.site.urls),

    # API REST NOTIFICACIONES - LOGS DE SISTEMA 
    path('api/notifications/', PublicNotificationListAPIView.as_view(), name='public-notifications'),
    path('api/notifications/<int:pk>/toggle_read/', ToggleNotificationReadAPIView.as_view(), name='toggle-notification-read'),

    # API REST - Usuario
    path('api/app_user/', get_or_create_user, name='get-or-create-user'),
    path('api/app_user/<int:user_id>/update/', update_user, name='update-user'),

    # API REST - Hosts
    path('api/hosts/', HostListAPIView.as_view(), name='api-hosts-list'),
    path('api/hosts/create/', HostCreateAPIView.as_view(), name='api-hosts-create'),
    path('api/hosts/update/<int:pk>/', HostUpdateAPIView.as_view(), name='hosts-update'),
    path('api/hosts/delete/<int:pk>/', HostDeleteAPIView.as_view(), name='host-delete'),

    # API REST - Report Software
    path('api/reportar_software/<str:ip>/', ReportSoftwareAPIView.as_view(), name='host-software-report-ip'),
    path('api/hosts/software/<int:id>/', SoftwareDetailAPIView.as_view(), name='software-detail'),
    path('api/hosts/software/update/', UpdateSoftwareAPIView.as_view(), name='software-update'),
    path('api/hosts/cve/counters/', CVECountersAPIView.as_view(), name='cve-counters'),
    
    # API IA - MITIGACIONES Y ESTADOS
    path('api/ai/software/<int:software_id>/cve/<str:cve_id>/generar-mitigacion/', GenerarMitigacionIAAPIView.as_view(), name='generar-mitigacion-ia'),
    path('api/ai/estados-mitigacion/', EstadosMitigacionAPIView.as_view(), name='estados-mitigacion'),
    
    # API REST - WEATHER
    path('api/weather/', get_weather, name='weather'),
    path('api/weather/select-city/', select_city, name='city-select'),
    path('api/weather/last-city/', get_last_city, name='last-city'),
    path('api/weather/search-city/', search_city, name='search-city'),

    # API REST - Eventos - Calendario
    path('api/events/', EventListCreateAPIView.as_view(), name='events-list-create'),
    path('api/events/<int:pk>/', EventRetrieveUpdateDeleteAPIView.as_view(), name='event-detail-update-delete'),
    
    # API REST - Download agentes
    path('api/hosts/<int:host_id>/descargar-agente-windows/', descargar_agente_windows, name='descargar-agente-windows'),
    path('api/hosts/<int:host_id>/descargar-agente-linux/', descargar_agente_linux, name='descargar-agente-linux'),
    path('api/hosts/<int:host_id>/descargar-agente-mac/', descargar_agente_mac, name='descargar-agente-mac'),

    # ENDPOINT LATEX - GENERAR INFORMES
    path('api/informes/hosts/', informe_hosts_view, name='informe-hosts'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)