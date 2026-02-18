from django.contrib import admin
from .models import ParkingFacility, ParkingZone, Device


@admin.register(ParkingFacility)
class ParkingFacilityAdmin(admin.ModelAdmin):
    list_display = ('name', 'location', 'created_at')


@admin.register(ParkingZone)
class ParkingZoneAdmin(admin.ModelAdmin):
    list_display = ('name', 'facility', 'total_slots', 'daily_target')
    list_filter = ('facility',)


@admin.register(Device)
class DeviceAdmin(admin.ModelAdmin):
    list_display = ('device_code', 'zone', 'slot_number', 'is_active', 'last_seen', 'health_score')
    list_filter = ('is_active', 'zone')
    search_fields = ('device_code',)
