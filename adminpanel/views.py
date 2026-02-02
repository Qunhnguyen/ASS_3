from rest_framework import views, status
from rest_framework.response import Response

from adminpanel.serializers import ManageUserSerializer, ManageBookSerializer, ManageOrderSerializer
from adminpanel.services import AdminService


class AdminManageUserView(views.APIView):
    def patch(self, request, user_id):
        serializer = ManageUserSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        service = AdminService()
        try:
            user = service.manageUser(user_id, serializer.validated_data['status'])
        except ValueError as exc:
            return Response({'detail': str(exc)}, status=status.HTTP_404_NOT_FOUND)
        return Response({'id': user.id, 'status': user.status})


class AdminManageBookView(views.APIView):
    def patch(self, request, book_id):
        serializer = ManageBookSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        service = AdminService()
        try:
            book = service.manageBook(book_id, **serializer.validated_data)
        except ValueError as exc:
            return Response({'detail': str(exc)}, status=status.HTTP_404_NOT_FOUND)
        return Response({'id': book.id})


class AdminManageOrderView(views.APIView):
    def patch(self, request, order_id):
        serializer = ManageOrderSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        service = AdminService()
        try:
            order = service.manageOrder(order_id, serializer.validated_data['statusId'])
        except ValueError as exc:
            return Response({'detail': str(exc)}, status=status.HTTP_404_NOT_FOUND)
        return Response({'id': order.id, 'order_status_id': order.order_status_id})
