from django.db import models
from apps.parking.models import Device


class Alert(models.Model):
    ALERT_TYPE_CHOICES = [
        ('DEVICE_OFFLINE', 'Device Offline'),
        ('HIGH_POWER', 'High Power Usage'),
        ('INVALID_DATA', 'Invalid Data'),
    ]

    SEVERITY_CHOICES = [
        ('INFO', 'Info'),
        ('WARNING', 'Warning'),
        ('CRITICAL', 'Critical'),
    ]

    device = models.ForeignKey(
        Device, on_delete=models.CASCADE, related_name='alerts'
    )
    alert_type = models.CharField(max_length=20, choices=ALERT_TYPE_CHOICES)
    severity = models.CharField(max_length=10, choices=SEVERITY_CHOICES)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_acknowledged = models.BooleanField(default=False)
    resolved_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        indexes = [
            models.Index(fields=['device', 'alert_type', 'is_acknowledged']),
            models.Index(fields=['severity']),
            models.Index(fields=['created_at']),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=['device', 'alert_type'],
                condition=models.Q(is_acknowledged=False, resolved_at__isnull=True),
                name='unique_active_alert_per_device_type',
            )
        ]
        ordering = ['-created_at']

    def __str__(self):
        return f"[{self.severity}] {self.alert_type} - {self.device.device_code}"
