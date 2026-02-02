from django.urls import path
from inventory import views

urlpatterns = [
    path('inventory/items', views.InventoryItemListView.as_view()),
    path('inventory/receipts', views.InventoryReceiptCreateView.as_view()),
    path('inventory/movements', views.InventoryMovementCreateView.as_view()),
    path('inventory/books', views.InventoryBookCreateView.as_view()),
    path('inventory/books/<int:book_id>', views.InventoryBookUpdateView.as_view()),
    path('inventory/books/<int:book_id>/remove', views.InventoryBookRemoveView.as_view()),
    path('inventory/stock/check', views.InventoryCheckStockView.as_view()),
]
