from rest_framework import serializers
from support.models import SupportTicket, TicketMessage


class SupportTicketSerializer(serializers.ModelSerializer):
    class Meta:
        model = SupportTicket
        fields = ['id', 'user_id', 'subject', 'status', 'created_at']


class TicketMessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = TicketMessage
        fields = ['id', 'user_id', 'support_ticket_id', 'content', 'created_at']


class CreateTicketSerializer(serializers.Serializer):
    subject = serializers.CharField()


class CreateTicketMessageSerializer(serializers.Serializer):
    content = serializers.CharField()


class UpdateTicketStatusSerializer(serializers.Serializer):
    status = serializers.IntegerField()
