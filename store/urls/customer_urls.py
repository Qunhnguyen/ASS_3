from django.urls import path
from store.controllers import customer_controller as customer

urlpatterns = [
    path('', customer.home),
    path('books', customer.books_list),
    path('books/<int:book_id>', customer.book_detail),
    path('books/<int:book_id>/review', customer.submit_review),
    path('cart', customer.cart_view),
    path('cart/items/<int:item_id>/update', customer.cart_update_qty),
    path('cart/items/<int:item_id>/remove', customer.cart_remove),
    path('cart/add/<int:book_edition_id>', customer.add_to_cart),
    path('checkout', customer.checkout),
    path('orders', customer.orders_list),
    path('orders/<int:order_id>', customer.order_detail),
    path('orders/<int:order_id>/cancel', customer.cancel_order),
    path('wishlist', customer.wishlist_view),
    path('wishlist/add/<int:book_id>', customer.wishlist_add),
    path('wishlist/remove/<int:item_id>', customer.wishlist_remove),
    path('notifications', customer.notifications_view),
    path('notifications/<int:notification_id>/read', customer.mark_notification_read),
    path('support', customer.support_list),
    path('support/<int:ticket_id>', customer.support_detail),
    path('auth/login', customer.login_view),
    path('auth/register', customer.register_view),
    path('auth/logout', customer.logout_view),
    path('profile', customer.profile_view),
    path('payments', customer.payments_page),
]
