from django.urls import path
from adminpanel import views

urlpatterns = [
    path('admin/users/<int:user_id>/status', views.AdminManageUserView.as_view()),
    path('admin/books/<int:book_id>', views.AdminManageBookView.as_view()),
    path('admin/orders/<int:order_id>/status', views.AdminManageOrderView.as_view()),
]
