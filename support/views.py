import time
from rest_framework import views, status
from rest_framework.response import Response

from support.models import SupportTicket, TicketMessage
from support.serializers import SupportTicketSerializer, TicketMessageSerializer, CreateTicketSerializer, CreateTicketMessageSerializer, UpdateTicketStatusSerializer


class TicketListCreateView(views.APIView):
    def get(self, request):
        tickets = SupportTicket.objects.filter(user=request.user)
        return Response(SupportTicketSerializer(tickets, many=True).data)

    def post(self, request):
        serializer = CreateTicketSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        ticket = SupportTicket.objects.create(user=request.user, subject=serializer.validated_data['subject'], status=1, created_at=int(time.time()))
        return Response(SupportTicketSerializer(ticket).data, status=status.HTTP_201_CREATED)


class TicketMessageCreateView(views.APIView):
    def post(self, request, ticket_id):
        serializer = CreateTicketMessageSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        ticket = SupportTicket.objects.filter(id=ticket_id).first()
        if not ticket:
            return Response({'detail': 'Ticket not found'}, status=status.HTTP_404_NOT_FOUND)
        msg = TicketMessage.objects.create(user=request.user, support_ticket=ticket, content=serializer.validated_data['content'], created_at=int(time.time()))
        return Response(TicketMessageSerializer(msg).data, status=status.HTTP_201_CREATED)


class TicketStatusUpdateView(views.APIView):
    def patch(self, request, ticket_id):
        serializer = UpdateTicketStatusSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        ticket = SupportTicket.objects.filter(id=ticket_id).first()
        if not ticket:
            return Response({'detail': 'Ticket not found'}, status=status.HTTP_404_NOT_FOUND)
        ticket.status = serializer.validated_data['status']
        ticket.save(update_fields=['status'])
        return Response(SupportTicketSerializer(ticket).data)
