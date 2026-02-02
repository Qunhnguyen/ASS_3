from rest_framework import serializers
from notifications.models import Notification


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ['id', 'type', 'title', 'content', 'is_read', 'created_at']


class NotificationReadSerializer(serializers.Serializer):
    isRead = serializers.BooleanField()
