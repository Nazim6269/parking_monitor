from django.contrib import admin
from .models import ParkingLog


@admin.register(ParkingLog)
class ParkingLogAdmin(admin.ModelAdmin):
    list_display = ('device', 'is_occupied', 'timestamp')
    list_filter = ('is_occupied',)
