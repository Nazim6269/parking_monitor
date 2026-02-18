from django.utils import timezone
from datetime import timedelta

EXPECTED_TELEMETRY_PER_HOUR = 6  # one every 10 minutes


def compute_health_score(device):
    now = timezone.now()
    one_hour_ago = now - timedelta(hours=1)
    twenty_four_hours_ago = now - timedelta(hours=24)

    # Frequency score (40%): telemetry received in last hour vs expected
    received_last_hour = device.telemetry.filter(
        timestamp__gte=one_hour_ago
    ).count()
    frequency_ratio = min(received_last_hour / EXPECTED_TELEMETRY_PER_HOUR, 1.0)
    frequency_score = frequency_ratio * 40

    # Alert penalty (30%): active unresolved alerts, 10 points each, capped at 30
    active_alert_count = device.alerts.filter(
        is_acknowledged=False,
        resolved_at__isnull=True,
    ).count()
    alert_penalty = min(active_alert_count * 10, 30)

    # Offline penalty (30%): based on how long device has been offline in last 24h
    offline_penalty = 0
    if device.last_seen:
        time_since_last_seen = now - device.last_seen
        if time_since_last_seen > timedelta(minutes=2):
            offline_minutes = min(time_since_last_seen.total_seconds() / 60, 1440)
            offline_penalty = min(offline_minutes / 1440, 1.0) * 30
    else:
        offline_penalty = 30  # never seen = max penalty

    health = frequency_score + (40 - alert_penalty) + (30 - offline_penalty)
    return max(0, min(100, round(health)))
