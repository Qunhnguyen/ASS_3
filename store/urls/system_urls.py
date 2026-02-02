from django.urls import path
from store.controllers import system_controller as system

urlpatterns = [
    path('403', system.forbidden),
]
