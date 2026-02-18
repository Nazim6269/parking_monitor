from rest_framework import generics
from .models import Device
from .serializers import DeviceSerializer
from .utils import compute_health_score


class DeviceListView(generics.ListAPIView):
    serializer_class = DeviceSerializer

    def get_queryset(self):
        queryset = Device.objects.select_related('zone', 'zone__facility').all()
        # Update health scores on-the-fly
        for device in queryset:
            new_score = compute_health_score(device)
            if device.health_score != new_score:
                device.health_score = new_score
                device.save(update_fields=['health_score'])
        return queryset


class DeviceDetailView(generics.RetrieveAPIView):
    serializer_class = DeviceSerializer
    queryset = Device.objects.select_related('zone', 'zone__facility').all()

    def get_object(self):
        device = super().get_object()
        new_score = compute_health_score(device)
        if device.health_score != new_score:
            device.health_score = new_score
            device.save(update_fields=['health_score'])
        return device
