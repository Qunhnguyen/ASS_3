import os
from django.test import TestCase
from rest_framework.test import APIClient
from unittest import skipUnless

from accounts.models import Admin, User
from catalog.models import Category, Publisher, Language, BookFormat, Book, BookEdition
from inventory.models import Warehouse, InventoryItem
from cart.models import Cart, CartItem
from orders.models import OrderStatus, Order, OrderItem


@skipUnless(os.getenv('USE_LIVE_TEST_DB') == '1', 'Set USE_LIVE_TEST_DB=1 to run integration tests')
class OrderFromCartTests(TestCase):
    databases = {'default'}

    def setUp(self):
        self.client = APIClient()
        self.admin = Admin.objects.create(username='admin', password_hash='', email='a@a.com', status=1)
        self.user = User.objects.create(admin=self.admin, username='u1', password_hash='x', email='u@u.com', phone='1', status=1, created_at=0)
        self.client.force_authenticate(self.user)
        self.status = OrderStatus.objects.create(code=1, name='new')

        self.category = Category.objects.create(name='c1', slug='c1')
        self.publisher = Publisher.objects.create(name='p1', email='p@p.com', phone='1')
        self.language = Language.objects.create(code='en', name='English')
        self.format = BookFormat.objects.create(name='paper')
        self.book = Book.objects.create(language=self.language, publisher=self.publisher, category=self.category, title='b1', price=100, description='d', status=1, created_at=0)
        self.edition = BookEdition.objects.create(book=self.book, book_format=self.format, isbn='i', pages=100, publish_date=0)
        self.warehouse = Warehouse.objects.create(name='w1')
        self.inventory = InventoryItem.objects.create(book_edition=self.edition, warehouse=self.warehouse, quantity=10, reserved_qty=0, updated_at=0)

        self.cart = Cart.objects.create(user=self.user, total_price=0, updated_at=0)
        CartItem.objects.create(cart=self.cart, book=self.book, book_edition=self.edition, quantity=2, unit_price=100)

    def test_create_order_from_cart(self):
        resp = self.client.post('/api/orders/from-cart', {}, format='json')
        self.assertEqual(resp.status_code, 201)
        order_id = resp.data['id']
        order = Order.objects.get(id=order_id)
        self.assertEqual(OrderItem.objects.filter(order=order).count(), 1)
        self.assertEqual(CartItem.objects.filter(cart=self.cart).count(), 0)
