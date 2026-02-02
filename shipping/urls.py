from django.urls import path
from shipping import views

urlpatterns = [
    path('shipments', views.ShipmentCreateView.as_view()),
    path('shipments/<int:shipment_id>/status', views.ShipmentUpdateStatusView.as_view()),
    path('shipments/<int:shipment_id>/tracking', views.ShipmentTrackingView.as_view()),
]
