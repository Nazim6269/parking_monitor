from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import ParkingLog
from .serializers import ParkingLogCreateSerializer, ParkingLogListSerializer


class ParkingLogCreateView(APIView):
    def post(self, request):
        serializer = ParkingLogCreateSerializer(data=request.data)
        if not serializer.is_valid():
            errors = serializer.errors
            if 'device_code' in errors:
                return Response(
                    {'error': errors['device_code'][0]},
                    status=status.HTTP_404_NOT_FOUND,
                )
            return Response(errors, status=status.HTTP_400_BAD_REQUEST)

        log = serializer.save()
        return Response(
            {'message': 'Parking log created successfully', 'id': log.id},
            status=status.HTTP_201_CREATED,
        )


class ParkingLogListView(generics.ListAPIView):
    serializer_class = ParkingLogListSerializer

    def get_queryset(self):
        queryset = ParkingLog.objects.select_related(
            'device', 'device__zone', 'device__zone__facility'
        ).all()

        zone_id = self.request.query_params.get('zone_id')
        if zone_id:
            queryset = queryset.filter(device__zone_id=zone_id)

        facility_id = self.request.query_params.get('facility_id')
        if facility_id:
            queryset = queryset.filter(device__zone__facility_id=facility_id)

        date_from = self.request.query_params.get('date_from')
        if date_from:
            queryset = queryset.filter(timestamp__date__gte=date_from)

        date_to = self.request.query_params.get('date_to')
        if date_to:
            queryset = queryset.filter(timestamp__date__lte=date_to)

        is_occupied = self.request.query_params.get('is_occupied')
        if is_occupied is not None:
            queryset = queryset.filter(is_occupied=is_occupied.lower() == 'true')

        search = self.request.query_params.get('search')
        if search:
            queryset = queryset.filter(device__device_code__icontains=search)

        return queryset
