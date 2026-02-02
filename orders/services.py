import time
from django.db import transaction

from cart.models import CartItem, Cart
from inventory.models import InventoryItem
from orders.models import Order, OrderItem, OrderStatus, OrderHistory, CancellationRequest, ReturnRequest, ReturnItem


class OrderRepository:
    def create_order(self, user, status, subtotal, discount, shipping_fee, total_amount):
        return Order.objects.create(
            user=user,
            order_status=status,
            order_date=int(time.time()),
            subtotal=subtotal,
            discount=discount,
            shipping_fee=shipping_fee,
            total_amount=total_amount,
        )

    def add_item(self, order, book, edition, quantity, unit_price, line_total):
        return OrderItem.objects.create(
            order=order,
            book=book,
            book_edition=edition,
            quantity=quantity,
            unit_price=unit_price,
            line_total=line_total,
        )

    def add_history(self, order):
        return OrderHistory.objects.create(order=order, changed_at=int(time.time()))

    def update_status(self, order, status):
        order.order_status = status
        order.save(update_fields=['order_status'])
        return order

    def create_cancellation(self, order, reason):
        return CancellationRequest.objects.create(order=order, reason=reason, status=1, requested_at=int(time.time()))


class InventoryRepository:
    def get_items_for_editions(self, edition_ids):
        return InventoryItem.objects.filter(book_edition_id__in=edition_ids)

    def reserve(self, item, qty):
        item.reserved_qty += qty
        item.save(update_fields=['reserved_qty'])
        return item


class StatusRepository:
    def get_default(self):
        return OrderStatus.objects.first()

    def find_by_name(self, name):
        return OrderStatus.objects.filter(name__icontains=name).first()

    def get_by_id(self, status_id):
        return OrderStatus.objects.filter(id=status_id).first()


class OrderService:
    def __init__(self):
        self.orders = OrderRepository()
        self.inventory = InventoryRepository()
        self.statuses = StatusRepository()

    def createOrder(self, user, address_id=None, coupon_code=None):
        cart = Cart.objects.filter(user=user).first()
        if not cart:
            raise ValueError('Cart not found')
        items = list(CartItem.objects.filter(cart=cart))
        if not items:
            raise ValueError('Cart is empty')
        edition_ids = [item.book_edition_id for item in items]
        inventory_map = {item.book_edition_id: item for item in self.inventory.get_items_for_editions(edition_ids)}
        subtotal = 0
        for item in items:
            inv = inventory_map.get(item.book_edition_id)
            if not inv:
                raise ValueError('Inventory missing for edition')
            available = inv.quantity - inv.reserved_qty
            if available < item.quantity:
                raise ValueError('Insufficient stock')
            subtotal += (item.unit_price or 0) * item.quantity
        discount = 0
        shipping_fee = 0
        total_amount = subtotal - discount + shipping_fee
        status = self.statuses.get_default()
        if not status:
            raise ValueError('Order status not configured')
        with transaction.atomic():
            order = self.orders.create_order(user, status, subtotal, discount, shipping_fee, total_amount)
            for item in items:
                self.orders.add_item(order, item.book, item.book_edition, item.quantity, item.unit_price, (item.unit_price or 0) * item.quantity)
                inv = inventory_map.get(item.book_edition_id)
                self.inventory.reserve(inv, item.quantity)
            CartItem.objects.filter(cart=cart).delete()
            cart.total_price = 0
            cart.updated_at = int(time.time())
            cart.save(update_fields=['total_price', 'updated_at'])
            self.orders.add_history(order)
        return order


class ReturnService:
    def submit_return(self, order, reason, items):
        rr = ReturnRequest.objects.create(order=order, reason=reason, status=1, requested_at=int(time.time()))
        for item in items:
            ReturnItem.objects.create(return_request=rr, quantity=item.get('qty', 1), condition_note=item.get('reason', ''))
        return rr

    def approve_return(self, return_request):
        return_request.status = 2
        return_request.save(update_fields=['status'])
        return return_request

    def updateStatus(self, order, status_id):
        status = self.statuses.get_by_id(status_id)
        if not status:
            raise ValueError('Invalid status')
        self.orders.update_status(order, status)
        self.orders.add_history(order)
        return order

    def cancelOrder(self, order, reason=None):
        cancel_status = self.statuses.find_by_name('cancel') or self.statuses.get_default()
        if not cancel_status:
            raise ValueError('Order status not configured')
        self.orders.update_status(order, cancel_status)
        self.orders.create_cancellation(order, reason or '')
        self.orders.add_history(order)
        return order
