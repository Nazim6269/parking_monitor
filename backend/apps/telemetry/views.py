from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from apps.alerts.utils import run_alert_checks
from .serializers import TelemetryIngestSerializer


class TelemetryIngestView(APIView):
    def post(self, request):
        serializer = TelemetryIngestSerializer(data=request.data)
        if not serializer.is_valid():
            errors = serializer.errors
            # Check for duplicate
            non_field = errors.get('non_field_errors', [])
            if non_field and 'duplicate' in str(non_field):
                return Response(
                    {'error': 'Duplicate telemetry data'},
                    status=status.HTTP_409_CONFLICT,
                )
            # Check for device not found
            if 'device_code' in errors:
                return Response(
                    {'error': errors['device_code'][0]},
                    status=status.HTTP_404_NOT_FOUND,
                )
            return Response(errors, status=status.HTTP_400_BAD_REQUEST)

        telemetry = serializer.save()
        device = telemetry.device

        # Run alert checks
        run_alert_checks(
            device,
            telemetry.voltage,
            telemetry.current,
            telemetry.power_factor,
        )

        return Response(
            {'message': 'Telemetry data ingested successfully', 'id': telemetry.id},
            status=status.HTTP_201_CREATED,
        )


class BulkTelemetryIngestView(APIView):
    def post(self, request):
        if not isinstance(request.data, list):
            return Response(
                {'error': 'Expected a list of telemetry records'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        accepted = 0
        rejected = 0
        errors = []

        for idx, record in enumerate(request.data):
            serializer = TelemetryIngestSerializer(data=record)
            if serializer.is_valid():
                try:
                    telemetry = serializer.save()
                    device = telemetry.device
                    run_alert_checks(
                        device,
                        telemetry.voltage,
                        telemetry.current,
                        telemetry.power_factor,
                    )
                    accepted += 1
                except Exception as e:
                    rejected += 1
                    errors.append({'index': idx, 'error': str(e)})
            else:
                rejected += 1
                errors.append({'index': idx, 'errors': serializer.errors})

        return Response(
            {'accepted': accepted, 'rejected': rejected, 'errors': errors},
            status=status.HTTP_200_OK,
        )
