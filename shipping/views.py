from rest_framework import views, status
from rest_framework.response import Response

from shipping.models import Shipment, TrackingEvent
from shipping.serializers import ShipmentSerializer, TrackingEventSerializer, CreateShipmentSerializer, UpdateShipmentStatusSerializer
from shipping.services import ShipmentService


class ShipmentCreateView(views.APIView):
    def post(self, request):
        serializer = CreateShipmentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        service = ShipmentService()
        try:
            shipment = service.createShipment(
                serializer.validated_data['orderId'],
                serializer.validated_data['addressId'],
                serializer.validated_data['methodId'],
                serializer.validated_data['carrierId'],
            )
        except ValueError as exc:
            return Response({'detail': str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(ShipmentSerializer(shipment).data, status=status.HTTP_201_CREATED)


class ShipmentUpdateStatusView(views.APIView):
    def patch(self, request, shipment_id):
        serializer = UpdateShipmentStatusSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        service = ShipmentService()
        try:
            shipment = service.updateShipmentStatus(shipment_id, serializer.validated_data['status'])
        except ValueError as exc:
            return Response({'detail': str(exc)}, status=status.HTTP_404_NOT_FOUND)
        return Response(ShipmentSerializer(shipment).data)


class ShipmentTrackingView(views.APIView):
    def get(self, request, shipment_id):
        events = TrackingEvent.objects.filter(shipment_id=shipment_id).order_by('occurred_at')
        return Response(TrackingEventSerializer(events, many=True).data)
