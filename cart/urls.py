from django.urls import path
from cart import views

urlpatterns = [
    path('cart', views.CartView.as_view()),
    path('cart/items', views.CartItemListView.as_view()),
    path('cart/items/<int:item_id>', views.CartItemDetailView.as_view()),
    path('wishlist', views.WishlistView.as_view()),
    path('wishlist/items', views.WishlistItemView.as_view()),
    path('wishlist/items/<int:item_id>', views.WishlistItemView.as_view()),
]
