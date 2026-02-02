from rest_framework import views, status
from rest_framework.response import Response

from payments.models import Payment
from payments.serializers import (
    PaymentSerializer,
    CreatePaymentSerializer,
    CouponValidateSerializer,
    CouponApplySerializer,
    RefundCreateSerializer,
    PromotionSerializer,
    DiscountRuleSerializer,
)
from payments.services import PaymentService, CouponService, RefundService
from payments.models import Promotion, DiscountRule


class PaymentListCreateView(views.APIView):
    def get(self, request):
        order_id = request.query_params.get('orderId')
        qs = Payment.objects.all()
        if order_id:
            qs = qs.filter(order_id=order_id)
        return Response(PaymentSerializer(qs, many=True).data)

    def post(self, request):
        serializer = CreatePaymentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        service = PaymentService()
        try:
            payment = service.processPayment(serializer.validated_data['orderId'], serializer.validated_data['methodCode'])
        except ValueError as exc:
            return Response({'detail': str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(PaymentSerializer(payment).data, status=status.HTTP_201_CREATED)


class PaymentConfirmView(views.APIView):
    def post(self, request, payment_id):
        service = PaymentService()
        try:
            payment = service.confirmPayment(payment_id, success=True)
        except ValueError as exc:
            return Response({'detail': str(exc)}, status=status.HTTP_404_NOT_FOUND)
        return Response(PaymentSerializer(payment).data)


class PaymentFailView(views.APIView):
    def post(self, request, payment_id):
        service = PaymentService()
        try:
            payment = service.confirmPayment(payment_id, success=False)
        except ValueError as exc:
            return Response({'detail': str(exc)}, status=status.HTTP_404_NOT_FOUND)
        return Response(PaymentSerializer(payment).data)


class CouponValidateView(views.APIView):
    def post(self, request):
        serializer = CouponValidateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        service = CouponService()
        try:
            result = service.validate_coupon(serializer.validated_data['code'], serializer.validated_data['orderSubtotal'])
        except ValueError as exc:
            return Response({'detail': str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        return Response({'discount': result['discount']})


class CouponApplyView(views.APIView):
    def post(self, request):
        serializer = CouponApplySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        service = CouponService()
        try:
            order = service.apply_coupon(serializer.validated_data['code'], serializer.validated_data['orderId'])
        except ValueError as exc:
            return Response({'detail': str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        return Response({'orderId': order.id, 'discount': order.discount, 'totalAmount': order.total_amount})


class RefundCreateView(views.APIView):
    def post(self, request):
        serializer = RefundCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        service = RefundService()
        try:
            refund = service.create_refund(serializer.validated_data['paymentId'], serializer.validated_data['amount'])
        except ValueError as exc:
            return Response({'detail': str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        return Response({'id': refund.id}, status=status.HTTP_201_CREATED)


class PromotionListCreateView(views.APIView):
    def get(self, request):
        return Response(PromotionSerializer(Promotion.objects.all(), many=True).data)

    def post(self, request):
        serializer = PromotionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        promotion = serializer.save()
        return Response(PromotionSerializer(promotion).data, status=status.HTTP_201_CREATED)


class PromotionDetailView(views.APIView):
    def patch(self, request, promotion_id):
        promotion = Promotion.objects.filter(id=promotion_id).first()
        if not promotion:
            return Response({'detail': 'Promotion not found'}, status=status.HTTP_404_NOT_FOUND)
        serializer = PromotionSerializer(promotion, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        promotion = serializer.save()
        return Response(PromotionSerializer(promotion).data)

    def delete(self, request, promotion_id):
        Promotion.objects.filter(id=promotion_id).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class DiscountRuleListCreateView(views.APIView):
    def get(self, request):
        return Response(DiscountRuleSerializer(DiscountRule.objects.all(), many=True).data)

    def post(self, request):
        serializer = DiscountRuleSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        rule = serializer.save()
        return Response(DiscountRuleSerializer(rule).data, status=status.HTTP_201_CREATED)


class DiscountRuleDetailView(views.APIView):
    def patch(self, request, rule_id):
        rule = DiscountRule.objects.filter(id=rule_id).first()
        if not rule:
            return Response({'detail': 'Discount rule not found'}, status=status.HTTP_404_NOT_FOUND)
        serializer = DiscountRuleSerializer(rule, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        rule = serializer.save()
        return Response(DiscountRuleSerializer(rule).data)

    def delete(self, request, rule_id):
        DiscountRule.objects.filter(id=rule_id).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
