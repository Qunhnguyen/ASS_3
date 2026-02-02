from django.db.models import Sum

from accounts.models import User
from catalog.models import Book, Category, Tag, Author, Publisher
from orders.models import Order
from inventory.models import InventoryItem


class AdminUiService:
    def kpis(self):
        total_orders = Order.objects.count()
        revenue = Order.objects.aggregate(total=Sum('total_amount')).get('total') or 0
        low_stock = InventoryItem.objects.filter(quantity__lte=5).count()
        return {
            'total_orders': total_orders,
            'revenue': revenue,
            'low_stock': low_stock,
        }

    def list_users(self):
        return User.objects.all()

    def list_books(self):
        return Book.objects.all()

    def list_categories(self):
        return Category.objects.all()

    def list_tags(self):
        return Tag.objects.all()

    def list_authors(self):
        return Author.objects.all()

    def list_publishers(self):
        return Publisher.objects.all()
