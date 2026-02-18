from django.utils import timezone
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import Alert
from .serializers import AlertSerializer


class AlertListView(generics.ListAPIView):
    serializer_class = AlertSerializer

    def get_queryset(self):
        queryset = Alert.objects.select_related('device', 'device__zone').all()

        severity = self.request.query_params.get('severity')
        if severity:
            queryset = queryset.filter(severity=severity.upper())

        is_acknowledged = self.request.query_params.get('is_acknowledged')
        if is_acknowledged is not None:
            queryset = queryset.filter(
                is_acknowledged=is_acknowledged.lower() == 'true'
            )

        alert_type = self.request.query_params.get('alert_type')
        if alert_type:
            queryset = queryset.filter(alert_type=alert_type.upper())

        return queryset


class AlertAcknowledgeView(APIView):
    def patch(self, request, pk):
        try:
            alert = Alert.objects.get(pk=pk)
        except Alert.DoesNotExist:
            return Response(
                {'error': 'Alert not found'},
                status=status.HTTP_404_NOT_FOUND,
            )

        alert.is_acknowledged = True
        alert.resolved_at = timezone.now()
        alert.save(update_fields=['is_acknowledged', 'resolved_at'])

        return Response(AlertSerializer(alert).data, status=status.HTTP_200_OK)
