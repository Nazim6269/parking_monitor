from rest_framework import serializers
from apps.parking.models import Device
from .models import ParkingLog


class ParkingLogCreateSerializer(serializers.Serializer):
    device_code = serializers.CharField(max_length=50)
    is_occupied = serializers.BooleanField()
    timestamp = serializers.DateTimeField()

    def validate_device_code(self, value):
        try:
            Device.objects.get(device_code=value)
        except Device.DoesNotExist:
            raise serializers.ValidationError(f"Device '{value}' not found.")
        return value

    def create(self, validated_data):
        device = Device.objects.get(device_code=validated_data['device_code'])
        log = ParkingLog.objects.create(
            device=device,
            is_occupied=validated_data['is_occupied'],
            timestamp=validated_data['timestamp'],
        )
        device.last_seen = validated_data['timestamp']
        device.save(update_fields=['last_seen'])
        return log


class ParkingLogListSerializer(serializers.ModelSerializer):
    device_code = serializers.CharField(source='device.device_code', read_only=True)
    zone_name = serializers.CharField(source='device.zone.name', read_only=True)
    facility_name = serializers.CharField(source='device.zone.facility.name', read_only=True)

    class Meta:
        model = ParkingLog
        fields = ['id', 'device_code', 'zone_name', 'facility_name', 'is_occupied', 'timestamp']
