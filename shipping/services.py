import time
from django.db import transaction

from shipping.models import Shipment, ShipmentItem, TrackingEvent
from orders.models import Order, OrderStatus, OrderHistory


class ShipmentRepository:
    def create_shipment(self, order, carrier_id, method_id):
        return Shipment.objects.create(
            order=order,
            carrier_id=carrier_id,
            shipping_method_id=method_id,
            tracking_code=None,
            status=0,
            hipped_at=None,
            delivered_at=None,
        )

    def update_status(self, shipment, status, delivered=False):
        shipment.status = status
        if delivered:
            shipment.delivered_at = int(time.time())
        shipment.save(update_fields=['status', 'delivered_at'])
        return shipment

    def add_tracking(self, shipment, status, location=None, note=None):
        return TrackingEvent.objects.create(
            shipment=shipment,
            status=status,
            location=location,
            occurred_at=int(time.time()),
            note=note,
        )


class OrderRepository:
    def set_status(self, order, status):
        order.order_status = status
        order.save(update_fields=['order_status'])
        return order

    def add_history(self, order):
        return OrderHistory.objects.create(order=order, changed_at=int(time.time()))


class StatusRepository:
    def find_by_name(self, name):
        return OrderStatus.objects.filter(name__icontains=name).first()


class ShipmentService:
    def __init__(self):
        self.shipments = ShipmentRepository()
        self.orders = OrderRepository()
        self.statuses = StatusRepository()

    def createShipment(self, order_id, address_id, method_id, carrier_id):
        order = Order.objects.filter(id=order_id).first()
        if not order:
            raise ValueError('Order not found')
        shipment = self.shipments.create_shipment(order, carrier_id, method_id)
        return shipment

    def updateShipmentStatus(self, shipment_id, status):
        shipment = Shipment.objects.filter(id=shipment_id).first()
        if not shipment:
            raise ValueError('Shipment not found')
        delivered = False
        if status in (3, 4):
            delivered = True
        with transaction.atomic():
            shipment = self.shipments.update_status(shipment, status, delivered=delivered)
            self.shipments.add_tracking(shipment, status)
            if delivered:
                delivered_status = self.statuses.find_by_name('delivered') or self.statuses.find_by_name('completed')
                if delivered_status:
                    self.orders.set_status(shipment.order, delivered_status)
                    self.orders.add_history(shipment.order)
        return shipment
