from django.urls import include, path

urlpatterns = [
    path('', include('store.urls.customer_urls')),
    path('', include('store.urls.staff_urls')),
    path('', include('store.urls.inventory_urls')),
    path('', include('store.urls.system_urls')),
]
