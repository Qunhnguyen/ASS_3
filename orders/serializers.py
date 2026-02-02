from rest_framework import serializers
from orders.models import Order, OrderItem


class OrderItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderItem
        fields = ['id', 'book_id', 'book_edition_id', 'quantity', 'unit_price', 'line_total']


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)

    class Meta:
        model = Order
        fields = ['id', 'order_status_id', 'order_date', 'subtotal', 'discount', 'shipping_fee', 'total_amount', 'items']


class CreateOrderSerializer(serializers.Serializer):
    addressId = serializers.IntegerField(required=False)
    couponCode = serializers.CharField(required=False, allow_blank=True)


class UpdateOrderStatusSerializer(serializers.Serializer):
    statusId = serializers.IntegerField()


class CancelOrderSerializer(serializers.Serializer):
    reason = serializers.CharField(required=False, allow_blank=True)


class ReturnRequestSerializer(serializers.Serializer):
    orderId = serializers.IntegerField()
    reason = serializers.CharField(required=False, allow_blank=True)
    items = serializers.ListField(child=serializers.DictField())
