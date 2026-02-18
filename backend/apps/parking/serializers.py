from rest_framework import serializers
from .models import ParkingFacility, ParkingZone, Device


class ParkingFacilitySerializer(serializers.ModelSerializer):
    class Meta:
        model = ParkingFacility
        fields = ['id', 'name', 'location', 'address', 'created_at']


class ParkingZoneSerializer(serializers.ModelSerializer):
    facility_name = serializers.CharField(source='facility.name', read_only=True)

    class Meta:
        model = ParkingZone
        fields = ['id', 'facility', 'facility_name', 'name', 'total_slots', 'daily_target', 'created_at']


class DeviceSerializer(serializers.ModelSerializer):
    zone_name = serializers.CharField(source='zone.name', read_only=True)
    facility_name = serializers.CharField(source='zone.facility.name', read_only=True)

    class Meta:
        model = Device
        fields = [
            'id', 'device_code', 'zone', 'zone_name', 'facility_name',
            'slot_number', 'is_active', 'last_seen', 'health_score',
        ]
