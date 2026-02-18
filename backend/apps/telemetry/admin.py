from django.contrib import admin
from .models import TelemetryData


@admin.register(TelemetryData)
class TelemetryDataAdmin(admin.ModelAdmin):
    list_display = ('device', 'voltage', 'current', 'power_factor', 'timestamp')
    list_filter = ('device',)
