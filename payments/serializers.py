from rest_framework import serializers
from payments.models import Payment, Promotion, DiscountRule


class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = ['id', 'order_id', 'payment_method_id', 'amount', 'status', 'paid_at']


class CreatePaymentSerializer(serializers.Serializer):
    orderId = serializers.IntegerField()
    methodCode = serializers.CharField()


class CouponValidateSerializer(serializers.Serializer):
    code = serializers.CharField()
    orderSubtotal = serializers.DecimalField(max_digits=19, decimal_places=0)


class CouponApplySerializer(serializers.Serializer):
    code = serializers.CharField()
    orderId = serializers.IntegerField()


class RefundCreateSerializer(serializers.Serializer):
    paymentId = serializers.IntegerField()
    amount = serializers.DecimalField(max_digits=19, decimal_places=0)


class PromotionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Promotion
        fields = ['id', 'name', 'start_at', 'end_at', 'status']


class DiscountRuleSerializer(serializers.ModelSerializer):
    class Meta:
        model = DiscountRule
        fields = ['id', 'promotion_id', 'condition_json', 'action_json']
