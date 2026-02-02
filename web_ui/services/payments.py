from payments.models import PaymentMethod, Payment
from orders.models import Order
from payments.services import PaymentService


class PaymentsUiService:
    def __init__(self):
        self.service = PaymentService()

    def list_methods(self):
        return PaymentMethod.objects.filter(enabled=True)

    def list_orders(self, user):
        return Order.objects.filter(user=user).order_by('-id')

    def list_payments(self):
        return Payment.objects.all().order_by('-id')

    def create_payment(self, order_id, method_code):
        return self.service.processPayment(order_id, method_code)

    def confirm(self, payment_id, success=True):
        return self.service.confirmPayment(payment_id, success=success)
