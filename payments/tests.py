import os
from django.test import TestCase
from rest_framework.test import APIClient
from unittest import skipUnless

from accounts.models import Admin, User
from catalog.models import Category, Publisher, Language, BookFormat, Book, BookEdition
from inventory.models import Warehouse, InventoryItem
from orders.models import OrderStatus, Order
from payments.models import PaymentMethod
from notifications.models import NotificationTemplate


@skipUnless(os.getenv('USE_LIVE_TEST_DB') == '1', 'Set USE_LIVE_TEST_DB=1 to run integration tests')
class PaymentConfirmTests(TestCase):
    databases = {'default'}

    def setUp(self):
        self.client = APIClient()
        self.admin = Admin.objects.create(username='admin2', password_hash='', email='a2@a.com', status=1)
        self.user = User.objects.create(admin=self.admin, username='u2', password_hash='x', email='u2@u.com', phone='2', status=1, created_at=0)
        self.client.force_authenticate(self.user)
        self.status = OrderStatus.objects.create(code=1, name='paid')
        self.category = Category.objects.create(name='c2', slug='c2')
        self.publisher = Publisher.objects.create(name='p2', email='p2@p.com', phone='2')
        self.language = Language.objects.create(code='en', name='English')
        self.format = BookFormat.objects.create(name='paper')
        self.book = Book.objects.create(language=self.language, publisher=self.publisher, category=self.category, title='b2', price=100, description='d', status=1, created_at=0)
        self.edition = BookEdition.objects.create(book=self.book, book_format=self.format, isbn='i2', pages=100, publish_date=0)
        self.order = Order.objects.create(order_status=self.status, user=self.user, order_date=0, subtotal=100, discount=0, shipping_fee=0, total_amount=100)
        self.method = PaymentMethod.objects.create(code='CARD', name='Card', enabled=True)
        NotificationTemplate.objects.create(type=1, subject='s', body='b')

    def test_confirm_payment(self):
        resp = self.client.post('/api/payments', {'orderId': self.order.id, 'methodCode': 'CARD'}, format='json')
        self.assertEqual(resp.status_code, 201)
        payment_id = resp.data['id']
        resp2 = self.client.post(f'/api/payments/{payment_id}/confirm', {}, format='json')
        self.assertEqual(resp2.status_code, 200)
        self.order.refresh_from_db()
        self.assertEqual(self.order.order_status_id, self.status.id)
