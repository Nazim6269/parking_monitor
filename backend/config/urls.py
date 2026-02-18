from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('apps.parking.urls')),
    path('api/', include('apps.telemetry.urls')),
    path('api/', include('apps.logs.urls')),
    path('api/', include('apps.alerts.urls')),
    path('api/', include('apps.dashboard.urls')),
]
