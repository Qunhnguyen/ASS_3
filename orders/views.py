from rest_framework import views, status
from rest_framework.response import Response

from orders.models import Order
from orders.serializers import OrderSerializer, CreateOrderSerializer, UpdateOrderStatusSerializer, CancelOrderSerializer, ReturnRequestSerializer
from orders.services import OrderService, ReturnService


class OrderListView(views.APIView):
    def get(self, request):
        qs = Order.objects.filter(user=request.user)
        return Response(OrderSerializer(qs, many=True).data)


class OrderDetailView(views.APIView):
    def get(self, request, order_id):
        order = Order.objects.filter(id=order_id, user=request.user).first()
        if not order:
            return Response({'detail': 'Order not found'}, status=status.HTTP_404_NOT_FOUND)
        return Response(OrderSerializer(order).data)


class CreateOrderFromCartView(views.APIView):
    def post(self, request):
        serializer = CreateOrderSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        service = OrderService()
        try:
            order = service.createOrder(request.user, **serializer.validated_data)
        except ValueError as exc:
            return Response({'detail': str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)


class CancelOrderView(views.APIView):
    def post(self, request, order_id):
        serializer = CancelOrderSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        order = Order.objects.filter(id=order_id, user=request.user).first()
        if not order:
            return Response({'detail': 'Order not found'}, status=status.HTTP_404_NOT_FOUND)
        service = OrderService()
        try:
            order = service.cancelOrder(order, serializer.validated_data.get('reason'))
        except ValueError as exc:
            return Response({'detail': str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(OrderSerializer(order).data)


class UpdateOrderStatusView(views.APIView):
    def patch(self, request, order_id):
        serializer = UpdateOrderStatusSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        order = Order.objects.filter(id=order_id).first()
        if not order:
            return Response({'detail': 'Order not found'}, status=status.HTTP_404_NOT_FOUND)
        service = OrderService()
        try:
            order = service.updateStatus(order, serializer.validated_data['statusId'])
        except ValueError as exc:
            return Response({'detail': str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(OrderSerializer(order).data)


class ReturnRequestView(views.APIView):
    def post(self, request):
        serializer = ReturnRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        order = Order.objects.filter(id=serializer.validated_data['orderId'], user=request.user).first()
        if not order:
            return Response({'detail': 'Order not found'}, status=status.HTTP_404_NOT_FOUND)
        service = ReturnService()
        rr = service.submit_return(order, serializer.validated_data.get('reason', ''), serializer.validated_data['items'])
        return Response({'id': rr.id}, status=status.HTTP_201_CREATED)


class ReturnApproveView(views.APIView):
    def patch(self, request, return_id):
        from orders.models import ReturnRequest
        rr = ReturnRequest.objects.filter(id=return_id).first()
        if not rr:
            return Response({'detail': 'Return request not found'}, status=status.HTTP_404_NOT_FOUND)
        service = ReturnService()
        rr = service.approve_return(rr)
        return Response({'id': rr.id, 'status': rr.status})
