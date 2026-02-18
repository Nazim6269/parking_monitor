import random
from datetime import timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone
from apps.parking.models import ParkingFacility, ParkingZone, Device
from apps.telemetry.models import TelemetryData
from apps.logs.models import ParkingLog
from apps.alerts.utils import run_alert_checks


class Command(BaseCommand):
    help = 'Seed database with sample parking facility data'

    def handle(self, *args, **options):
        self.stdout.write('Seeding database...')

        # Create facility
        facility, _ = ParkingFacility.objects.get_or_create(
            name='Main Building Parking',
            defaults={'location': 'Downtown', 'address': '123 Main Street'}
        )

        # Create zones
        zones_config = [
            {'name': 'Basement-1', 'total_slots': 20, 'daily_target': 80},
            {'name': 'Basement-2', 'total_slots': 15, 'daily_target': 60},
            {'name': 'Outdoor', 'total_slots': 10, 'daily_target': 40},
            {'name': 'VIP', 'total_slots': 5, 'daily_target': 20},
        ]

        zones = []
        for zc in zones_config:
            zone, _ = ParkingZone.objects.get_or_create(
                facility=facility,
                name=zc['name'],
                defaults={'total_slots': zc['total_slots'], 'daily_target': zc['daily_target']},
            )
            zones.append(zone)

        # Create devices
        devices = []
        zone_prefixes = {'Basement-1': 'B1', 'Basement-2': 'B2', 'Outdoor': 'OD', 'VIP': 'VP'}
        for zone in zones:
            prefix = zone_prefixes[zone.name]
            for slot in range(1, zone.total_slots + 1):
                device_code = f"PARK-{prefix}-S{slot:03d}"
                device, _ = Device.objects.get_or_create(
                    device_code=device_code,
                    defaults={
                        'zone': zone,
                        'slot_number': slot,
                        'is_active': True,
                    },
                )
                devices.append(device)

        self.stdout.write(f'Created {len(devices)} devices across {len(zones)} zones')

        # Generate telemetry and parking log data for today
        now = timezone.now()
        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)

        telemetry_count = 0
        log_count = 0

        for device in devices:
            # Generate data points every 10 minutes from start of day until now
            current_time = today_start
            is_occupied = random.choice([True, False])

            while current_time <= now:
                # Telemetry data with slight variation
                voltage = random.uniform(210, 240)
                current_val = random.uniform(2.0, 8.0)
                power_factor = random.uniform(0.8, 0.99)

                # Occasionally generate high power data
                if random.random() < 0.02:
                    current_val = random.uniform(12.0, 18.0)

                # Occasionally generate invalid data
                if random.random() < 0.01:
                    voltage = -random.uniform(1, 10)

                try:
                    TelemetryData.objects.create(
                        device=device,
                        voltage=round(voltage, 2),
                        current=round(current_val, 2),
                        power_factor=round(power_factor, 2),
                        timestamp=current_time,
                    )
                    telemetry_count += 1
                except Exception:
                    pass  # Skip duplicates

                # Occasionally change occupancy status
                if random.random() < 0.15:
                    is_occupied = not is_occupied

                try:
                    ParkingLog.objects.create(
                        device=device,
                        is_occupied=is_occupied,
                        timestamp=current_time,
                    )
                    log_count += 1
                except Exception:
                    pass

                current_time += timedelta(minutes=10)

            # Update device last_seen
            device.last_seen = now - timedelta(seconds=random.randint(0, 300))
            device.save(update_fields=['last_seen'])

        # Run alert checks on a few devices
        for device in random.sample(devices, min(10, len(devices))):
            latest = device.telemetry.order_by('-timestamp').first()
            if latest:
                run_alert_checks(device, latest.voltage, latest.current, latest.power_factor)

        self.stdout.write(self.style.SUCCESS(
            f'Seeding complete! '
            f'Telemetry records: {telemetry_count}, '
            f'Parking logs: {log_count}'
        ))
