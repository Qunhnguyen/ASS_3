from django.urls import path
from orders import views

urlpatterns = [
    path('orders', views.OrderListView.as_view()),
    path('orders/<int:order_id>', views.OrderDetailView.as_view()),
    path('orders/from-cart', views.CreateOrderFromCartView.as_view()),
    path('orders/<int:order_id>/cancel', views.CancelOrderView.as_view()),
    path('orders/<int:order_id>/status', views.UpdateOrderStatusView.as_view()),
    path('returns', views.ReturnRequestView.as_view()),
    path('returns/<int:return_id>/approve', views.ReturnApproveView.as_view()),
]
