from django.urls import path
from store.controllers import admin_controller as admin

urlpatterns = [
    path('admin-ui', admin.admin_dashboard),
    path('admin-ui/books', admin.admin_books),
    path('admin-ui/categories', admin.admin_categories),
    path('admin-ui/tags', admin.admin_tags),
    path('admin-ui/authors', admin.admin_authors),
    path('admin-ui/publishers', admin.admin_publishers),
    path('admin-ui/users', admin.admin_users),
    path('admin-ui/orders', admin.admin_orders),
    path('admin-ui/payments', admin.admin_payments),
    path('admin-ui/payments/<int:payment_id>/confirm', admin.admin_payment_confirm),
    path('admin-ui/payments/<int:payment_id>/fail', admin.admin_payment_fail),
    path('admin-ui/reviews', admin.admin_reviews),
    path('admin-ui/reviews/<int:review_id>/approve', admin.admin_review_approve),
    path('admin-ui/reviews/<int:review_id>/reject', admin.admin_review_reject),
    path('admin-ui/shipping', admin.admin_shipping),
    path('admin-ui/shipping/<int:shipment_id>/status/<int:status>', admin.admin_shipment_status),
    path('admin-ui/support', admin.admin_support_list),
    path('admin-ui/support/<int:ticket_id>', admin.admin_support_detail),
]
