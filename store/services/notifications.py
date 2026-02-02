from notifications.models import Notification


class NotificationsService:
    def list_notifications(self, user):
        return Notification.objects.filter(user=user).order_by('-created_at')

    def mark_read(self, notification_id, user):
        notif = Notification.objects.filter(id=notification_id, user=user).first()
        if not notif:
            return None
        notif.is_read = True
        notif.save(update_fields=['is_read'])
        return notif
