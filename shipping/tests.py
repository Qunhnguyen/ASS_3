import os
from django.test import TestCase
from rest_framework.test import APIClient
from unittest import skipUnless

from accounts.models import Admin, User
from orders.models import OrderStatus, Order
from shipping.models import Carrier, ShippingMethod, TrackingEvent


@skipUnless(os.getenv('USE_LIVE_TEST_DB') == '1', 'Set USE_LIVE_TEST_DB=1 to run integration tests')
class ShipmentUpdateTests(TestCase):
    databases = {'default'}

    def setUp(self):
        self.client = APIClient()
        self.admin = Admin.objects.create(username='admin3', password_hash='', email='a3@a.com', status=1)
        self.user = User.objects.create(admin=self.admin, username='u3', password_hash='x', email='u3@u.com', phone='3', status=1, created_at=0)
        self.client.force_authenticate(self.user)
        self.status = OrderStatus.objects.create(code=2, name='delivered')
        self.order = Order.objects.create(order_status=self.status, user=self.user, order_date=0, subtotal=100, discount=0, shipping_fee=0, total_amount=100)
        self.carrier = Carrier.objects.create(name='c', hotline='h', website='w')
        self.method = ShippingMethod.objects.create(name='m', base_fee=0, eta_days=1)

    def test_update_shipment_status(self):
        resp = self.client.post('/api/shipments', {'orderId': self.order.id, 'addressId': 1, 'methodId': self.method.id, 'carrierId': self.carrier.id}, format='json')
        self.assertEqual(resp.status_code, 201)
        shipment_id = resp.data['id']
        resp2 = self.client.patch(f'/api/shipments/{shipment_id}/status', {'status': 4}, format='json')
        self.assertEqual(resp2.status_code, 200)
        self.assertTrue(TrackingEvent.objects.filter(shipment_id=shipment_id).exists())
