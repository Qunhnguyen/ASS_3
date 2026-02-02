from orders.services import OrderService
from orders.models import Order


class OrdersUiService:
    def __init__(self):
        self.service = OrderService()

    def list_orders(self, user):
        return Order.objects.filter(user=user).order_by('-id')

    def get_order(self, order_id, user):
        return Order.objects.filter(id=order_id, user=user).first()

    def create_from_cart(self, user, address_id=None, coupon_code=None):
        return self.service.createOrder(user, address_id=address_id, coupon_code=coupon_code)

    def cancel(self, order):
        return self.service.cancelOrder(order)
