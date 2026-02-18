from django.db import models


class ParkingFacility(models.Model):
    name = models.CharField(max_length=200)
    location = models.CharField(max_length=300, blank=True, default='')
    address = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = 'Parking Facilities'

    def __str__(self):
        return self.name


class ParkingZone(models.Model):
    facility = models.ForeignKey(
        ParkingFacility, on_delete=models.CASCADE, related_name='zones'
    )
    name = models.CharField(max_length=100)
    total_slots = models.PositiveIntegerField(default=0)
    daily_target = models.PositiveIntegerField(
        default=100, help_text='Expected occupancy count per day'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.facility.name} - {self.name}"


class Device(models.Model):
    device_code = models.CharField(max_length=50, unique=True)
    zone = models.ForeignKey(
        ParkingZone, on_delete=models.CASCADE, related_name='devices'
    )
    slot_number = models.PositiveIntegerField()
    is_active = models.BooleanField(default=True)
    last_seen = models.DateTimeField(null=True, blank=True)
    health_score = models.IntegerField(default=100)

    class Meta:
        indexes = [
            models.Index(fields=['device_code']),
        ]

    def __str__(self):
        return self.device_code
