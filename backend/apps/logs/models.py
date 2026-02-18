from django.db import models
from apps.parking.models import Device


class ParkingLog(models.Model):
    device = models.ForeignKey(
        Device, on_delete=models.CASCADE, related_name='parking_logs'
    )
    is_occupied = models.BooleanField()
    timestamp = models.DateTimeField()

    class Meta:
        indexes = [
            models.Index(fields=['device', 'timestamp']),
            models.Index(fields=['timestamp']),
            models.Index(fields=['is_occupied', 'timestamp']),
        ]
        ordering = ['-timestamp']

    def __str__(self):
        status = 'Occupied' if self.is_occupied else 'Vacant'
        return f"{self.device.device_code} - {status} @ {self.timestamp}"
