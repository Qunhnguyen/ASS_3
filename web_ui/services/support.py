import time
from support.models import SupportTicket, TicketMessage


class SupportService:
    def list_tickets(self, user):
        return SupportTicket.objects.filter(user=user).order_by('-id')

    def create_ticket(self, user, subject):
        return SupportTicket.objects.create(user=user, subject=subject, status=1, created_at=int(time.time()))

    def get_ticket(self, user, ticket_id):
        return SupportTicket.objects.filter(user=user, id=ticket_id).first()

    def list_messages(self, ticket):
        return TicketMessage.objects.filter(support_ticket=ticket).order_by('created_at')

    def add_message(self, user, ticket, content):
        return TicketMessage.objects.create(user=user, support_ticket=ticket, content=content, created_at=int(time.time()))
