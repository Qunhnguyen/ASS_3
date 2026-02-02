from rest_framework import serializers
from shipping.models import Shipment, TrackingEvent


class ShipmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Shipment
        fields = ['id', 'order_id', 'carrier_id', 'shipping_method_id', 'tracking_code', 'status', 'hipped_at', 'delivered_at']


class TrackingEventSerializer(serializers.ModelSerializer):
    class Meta:
        model = TrackingEvent
        fields = ['id', 'shipment_id', 'status', 'location', 'occurred_at', 'note']


class CreateShipmentSerializer(serializers.Serializer):
    orderId = serializers.IntegerField()
    addressId = serializers.IntegerField()
    methodId = serializers.IntegerField()
    carrierId = serializers.IntegerField()


class UpdateShipmentStatusSerializer(serializers.Serializer):
    status = serializers.IntegerField()
