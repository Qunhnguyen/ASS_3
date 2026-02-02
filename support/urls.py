from django.urls import path
from support import views

urlpatterns = [
    path('tickets', views.TicketListCreateView.as_view()),
    path('tickets/<int:ticket_id>/messages', views.TicketMessageCreateView.as_view()),
    path('tickets/<int:ticket_id>/status', views.TicketStatusUpdateView.as_view()),
]
