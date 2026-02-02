from django.db import models


class NotificationTemplate(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)
    type = models.IntegerField(db_column='Type', null=True, blank=True)
    subject = models.CharField(db_column='Subject', max_length=255, null=True, blank=True)
    body = models.CharField(db_column='Body', max_length=255, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'notificationtemplate'


class Notification(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)
    notification_template = models.ForeignKey('notifications.NotificationTemplate', db_column='NotificationTemplateID', on_delete=models.DO_NOTHING, related_name='notifications')
    user = models.ForeignKey('accounts.User', db_column='UserID', on_delete=models.DO_NOTHING, related_name='notifications')
    type = models.IntegerField(db_column='Type', null=True, blank=True)
    title = models.CharField(db_column='Title', max_length=255, null=True, blank=True)
    content = models.CharField(db_column='Content', max_length=255, null=True, blank=True)
    is_read = models.BooleanField(db_column='IsRead', default=False)
    created_at = models.IntegerField(db_column='CreatedAt', null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'notification'
