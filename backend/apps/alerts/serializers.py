from rest_framework import serializers
from .models import Alert


class AlertSerializer(serializers.ModelSerializer):
    device_code = serializers.CharField(source='device.device_code', read_only=True)
    zone_name = serializers.CharField(source='device.zone.name', read_only=True)

    class Meta:
        model = Alert
        fields = [
            'id', 'device', 'device_code', 'zone_name',
            'alert_type', 'severity', 'message',
            'created_at', 'is_acknowledged', 'resolved_at',
        ]
        read_only_fields = ['id', 'device', 'device_code', 'zone_name', 'created_at']
