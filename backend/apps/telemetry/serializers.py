from django.utils import timezone
from rest_framework import serializers
from apps.parking.models import Device
from .models import TelemetryData


class TelemetryIngestSerializer(serializers.Serializer):
    device_code = serializers.CharField(max_length=50)
    voltage = serializers.FloatField()
    current = serializers.FloatField()
    power_factor = serializers.FloatField()
    timestamp = serializers.DateTimeField()

    def validate_device_code(self, value):
        try:
            device = Device.objects.get(device_code=value)
        except Device.DoesNotExist:
            raise serializers.ValidationError(f"Device '{value}' not found.")
        return value

    def validate_timestamp(self, value):
        if value > timezone.now():
            raise serializers.ValidationError("Future timestamps are not allowed.")
        return value

    def validate(self, data):
        device = Device.objects.get(device_code=data['device_code'])
        if TelemetryData.objects.filter(
            device=device, timestamp=data['timestamp']
        ).exists():
            raise serializers.ValidationError(
                {"duplicate": "Telemetry data for this device and timestamp already exists."}
            )
        return data

    def create(self, validated_data):
        device = Device.objects.get(device_code=validated_data['device_code'])
        telemetry = TelemetryData.objects.create(
            device=device,
            voltage=validated_data['voltage'],
            current=validated_data['current'],
            power_factor=validated_data['power_factor'],
            timestamp=validated_data['timestamp'],
        )
        # Update device last_seen
        device.last_seen = validated_data['timestamp']
        device.save(update_fields=['last_seen'])
        return telemetry
