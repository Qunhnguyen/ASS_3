from rest_framework import views, status
from rest_framework.response import Response

from notifications.models import Notification
from notifications.serializers import NotificationSerializer, NotificationReadSerializer


class NotificationListView(views.APIView):
    def get(self, request):
        items = Notification.objects.filter(user=request.user).order_by('-created_at')
        return Response(NotificationSerializer(items, many=True).data)


class NotificationReadView(views.APIView):
    def patch(self, request, notification_id):
        serializer = NotificationReadSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        notification = Notification.objects.filter(id=notification_id, user=request.user).first()
        if not notification:
            return Response({'detail': 'Notification not found'}, status=status.HTTP_404_NOT_FOUND)
        notification.is_read = serializer.validated_data['isRead']
        notification.save(update_fields=['is_read'])
        return Response(NotificationSerializer(notification).data)
