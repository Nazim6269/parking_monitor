from django.utils import timezone
from datetime import timedelta
from .models import Alert

HIGH_POWER_THRESHOLD = 2500  # Watts
DEVICE_OFFLINE_THRESHOLD = timedelta(minutes=2)


def check_invalid_data(device, voltage, current, power_factor):
    if voltage < 0 or current < 0 or power_factor < 0 or power_factor > 1.0:
        existing = Alert.objects.filter(
            device=device,
            alert_type='INVALID_DATA',
            is_acknowledged=False,
            resolved_at__isnull=True,
        ).exists()
        if not existing:
            Alert.objects.create(
                device=device,
                alert_type='INVALID_DATA',
                severity='INFO',
                message=(
                    f"Invalid telemetry data from {device.device_code}: "
                    f"voltage={voltage}, current={current}, power_factor={power_factor}"
                ),
            )


def check_high_power(device, voltage, current, power_factor):
    power = abs(voltage * current * power_factor)
    if power > HIGH_POWER_THRESHOLD:
        existing = Alert.objects.filter(
            device=device,
            alert_type='HIGH_POWER',
            is_acknowledged=False,
            resolved_at__isnull=True,
        ).exists()
        if not existing:
            Alert.objects.create(
                device=device,
                alert_type='HIGH_POWER',
                severity='WARNING',
                message=(
                    f"High power usage detected on {device.device_code}: "
                    f"{power:.1f}W (threshold: {HIGH_POWER_THRESHOLD}W)"
                ),
            )


def check_device_offline(device):
    if device.last_seen is None:
        return
    now = timezone.now()
    if now - device.last_seen > DEVICE_OFFLINE_THRESHOLD:
        existing = Alert.objects.filter(
            device=device,
            alert_type='DEVICE_OFFLINE',
            is_acknowledged=False,
            resolved_at__isnull=True,
        ).exists()
        if not existing:
            Alert.objects.create(
                device=device,
                alert_type='DEVICE_OFFLINE',
                severity='CRITICAL',
                message=(
                    f"Device {device.device_code} is offline. "
                    f"Last seen: {device.last_seen.isoformat()}"
                ),
            )


def run_alert_checks(device, voltage, current, power_factor):
    check_invalid_data(device, voltage, current, power_factor)
    check_high_power(device, voltage, current, power_factor)
    check_device_offline(device)
