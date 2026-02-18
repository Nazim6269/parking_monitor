from django.urls import path
from . import views

urlpatterns = [
    path('telemetry/', views.TelemetryIngestView.as_view(), name='telemetry-ingest'),
    path('telemetry/bulk/', views.BulkTelemetryIngestView.as_view(), name='telemetry-bulk'),
]
