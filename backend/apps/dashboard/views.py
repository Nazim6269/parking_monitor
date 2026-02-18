from datetime import datetime, timedelta
from django.db.models import Count
from django.db.models.functions import ExtractHour
from django.utils import timezone
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework import generics
from apps.parking.models import ParkingFacility, ParkingZone, Device
from apps.parking.serializers import ParkingFacilitySerializer, ParkingZoneSerializer
from apps.logs.models import ParkingLog
from apps.alerts.models import Alert


class DashboardSummaryView(APIView):
    def get(self, request):
        date_str = request.query_params.get('date')
        if date_str:
            try:
                target_date = datetime.strptime(date_str, '%Y-%m-%d').date()
            except ValueError:
                target_date = timezone.now().date()
        else:
            target_date = timezone.now().date()

        # Total parking events for the date
        total_parking_events = ParkingLog.objects.filter(
            timestamp__date=target_date,
            is_occupied=True,
        ).count()

        # Current occupancy: latest log per device, count occupied
        devices = Device.objects.filter(is_active=True)
        current_occupancy_count = 0
        for device in devices:
            latest_log = ParkingLog.objects.filter(device=device).order_by('-timestamp').first()
            if latest_log and latest_log.is_occupied:
                current_occupancy_count += 1

        # Active devices (seen within last 5 minutes)
        five_min_ago = timezone.now() - timedelta(minutes=5)
        active_devices = Device.objects.filter(
            is_active=True,
            last_seen__gte=five_min_ago,
        ).count()

        # Alerts triggered today
        alerts_triggered = Alert.objects.filter(
            created_at__date=target_date,
        ).count()

        # Zone-level breakdown
        total_target = 0
        total_actual = 0
        zones_data = []

        for zone in ParkingZone.objects.select_related('facility').all():
            actual = ParkingLog.objects.filter(
                device__zone=zone,
                is_occupied=True,
                timestamp__date=target_date,
            ).count()

            occupied = 0
            for device in zone.devices.filter(is_active=True):
                latest = ParkingLog.objects.filter(device=device).order_by('-timestamp').first()
                if latest and latest.is_occupied:
                    occupied += 1

            occupancy_rate = (occupied / zone.total_slots * 100) if zone.total_slots > 0 else 0
            efficiency_pct = (actual / zone.daily_target * 100) if zone.daily_target > 0 else 0

            total_target += zone.daily_target
            total_actual += actual

            zones_data.append({
                'zone_id': zone.id,
                'zone': zone.name,
                'facility': zone.facility.name,
                'total_slots': zone.total_slots,
                'occupied': occupied,
                'occupancy_rate': round(occupancy_rate, 1),
                'target': zone.daily_target,
                'actual': actual,
                'efficiency_pct': round(efficiency_pct, 1),
            })

        overall_efficiency = (total_actual / total_target * 100) if total_target > 0 else 0

        return Response({
            'date': target_date.isoformat(),
            'total_parking_events': total_parking_events,
            'current_occupancy_count': current_occupancy_count,
            'active_devices': active_devices,
            'alerts_triggered': alerts_triggered,
            'efficiency': {
                'target': total_target,
                'actual': total_actual,
                'percentage': round(overall_efficiency, 1),
            },
            'zones': zones_data,
        })


class HourlyUsageView(APIView):
    def get(self, request):
        date_str = request.query_params.get('date')
        if date_str:
            try:
                target_date = datetime.strptime(date_str, '%Y-%m-%d').date()
            except ValueError:
                target_date = timezone.now().date()
        else:
            target_date = timezone.now().date()

        zone_id = request.query_params.get('zone_id')

        queryset = ParkingLog.objects.filter(
            timestamp__date=target_date,
            is_occupied=True,
        )

        if zone_id:
            queryset = queryset.filter(device__zone_id=zone_id)

        hourly_data = (
            queryset
            .annotate(hour=ExtractHour('timestamp'))
            .values('hour')
            .annotate(count=Count('id'))
            .order_by('hour')
        )

        hour_map = {item['hour']: item['count'] for item in hourly_data}
        result = [{'hour': h, 'count': hour_map.get(h, 0)} for h in range(24)]

        return Response(result)


class ZoneListView(generics.ListAPIView):
    serializer_class = ParkingZoneSerializer
    queryset = ParkingZone.objects.select_related('facility').all()
    pagination_class = None


class FacilityListView(generics.ListAPIView):
    serializer_class = ParkingFacilitySerializer
    queryset = ParkingFacility.objects.all()
    pagination_class = None
