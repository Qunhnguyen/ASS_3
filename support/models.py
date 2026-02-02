from django.db import models


class SupportTicket(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)
    user = models.ForeignKey('accounts.User', db_column='UserID', on_delete=models.DO_NOTHING, related_name='support_tickets')
    subject = models.CharField(db_column='Subject', max_length=255, null=True, blank=True)
    status = models.IntegerField(db_column='Status', null=True, blank=True)
    created_at = models.IntegerField(db_column='CreatedAt', null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'supportticket'


class TicketMessage(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)
    user = models.ForeignKey('accounts.User', db_column='UserID', on_delete=models.DO_NOTHING, related_name='ticket_messages')
    support_ticket = models.ForeignKey('support.SupportTicket', db_column='SupportTicketID', on_delete=models.DO_NOTHING, related_name='messages')
    content = models.CharField(db_column='Content', max_length=255, null=True, blank=True)
    created_at = models.IntegerField(db_column='CreatedAt', null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'ticketmessage'
