from django.urls import path
from store.controllers import inventory_controller as inventory

urlpatterns = [
    path('inventory-ui', inventory.inventory_dashboard),
    path('inventory-ui/books', inventory.inventory_books),
    path('inventory-ui/receipts', inventory.inventory_receipts),
    path('inventory-ui/movements', inventory.inventory_movements),
]
