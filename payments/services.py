import time
from django.db import transaction

from payments.models import Payment, PaymentMethod, PaymentTransaction, Refund
from orders.models import Order, Invoice, InvoiceItem, OrderStatus, OrderHistory
from notifications.models import Notification, NotificationTemplate
from payments.models import Coupon, Promotion


class PaymentRepository:
    def create_payment(self, order, method, amount, status):
        return Payment.objects.create(order=order, payment_method=method, amount=amount, status=status, paid_at=None)

    def update_status(self, payment, status, paid_at=None):
        payment.status = status
        payment.paid_at = paid_at
        payment.save(update_fields=['status', 'paid_at'])
        return payment

    def create_transaction(self, payment, gateway, amount, status):
        return PaymentTransaction.objects.create(payment=payment, payment_gateway=gateway, amount=amount, status=status, created_at=int(time.time()))


class OrderRepository:
    def set_status(self, order, status):
        order.order_status = status
        order.save(update_fields=['order_status'])
        return order

    def add_history(self, order):
        return OrderHistory.objects.create(order=order, changed_at=int(time.time()))

    def create_invoice(self, order, total_amount):
        invoice = Invoice.objects.create(order=order, issued_at=int(time.time()), tax_amount=0, total_amount=total_amount)
        InvoiceItem.objects.create(invoice=invoice, description='Order payment', amount=total_amount)
        return invoice


class NotificationRepository:
    def create_notification(self, user, title, content, type_code=0):
        template = NotificationTemplate.objects.first()
        if not template:
            return None
        return Notification.objects.create(
            notification_template=template,
            user=user,
            type=type_code,
            title=title,
            content=content,
            is_read=False,
            created_at=int(time.time()),
        )


class StatusRepository:
    def find_by_name(self, name):
        return OrderStatus.objects.filter(name__icontains=name).first()

    def get_default(self):
        return OrderStatus.objects.first()


class PaymentService:
    def __init__(self):
        self.payments = PaymentRepository()
        self.orders = OrderRepository()
        self.notifications = NotificationRepository()
        self.statuses = StatusRepository()

    def processPayment(self, order_id, method_code):
        order = Order.objects.filter(id=order_id).first()
        if not order:
            raise ValueError('Order not found')
        method = PaymentMethod.objects.filter(code=method_code).first()
        if not method:
            raise ValueError('Payment method not found')
        payment = self.payments.create_payment(order, method, order.total_amount or 0, status=0)
        return payment

    def confirmPayment(self, payment_id, success=True):
        payment = Payment.objects.filter(id=payment_id).first()
        if not payment:
            raise ValueError('Payment not found')
        with transaction.atomic():
            if success:
                self.payments.update_status(payment, status=1, paid_at=int(time.time()))
                paid_status = self.statuses.find_by_name('paid') or self.statuses.find_by_name('completed') or self.statuses.get_default()
                if paid_status:
                    self.orders.set_status(payment.order, paid_status)
                    self.orders.add_history(payment.order)
                self.orders.create_invoice(payment.order, payment.amount or 0)
                self.notifications.create_notification(payment.order.user, 'Payment successful', f'Payment {payment.id} confirmed')
            else:
                self.payments.update_status(payment, status=2, paid_at=None)
                self.notifications.create_notification(payment.order.user, 'Payment failed', f'Payment {payment.id} failed')
        return payment


class CouponService:
    def validate_coupon(self, code, order_subtotal):
        coupon = Coupon.objects.filter(code=code).first()
        if not coupon:
            raise ValueError('Coupon not found')
        now = int(time.time())
        if coupon.start_at and now < coupon.start_at:
            raise ValueError('Coupon not started')
        if coupon.end_at and now > coupon.end_at:
            raise ValueError('Coupon expired')
        if coupon.min_order and order_subtotal < coupon.min_order:
            raise ValueError('Order subtotal below minimum')
        discount = 0
        if coupon.discount_type == 1:
            discount = (order_subtotal * (coupon.value or 0)) / 100
        else:
            discount = coupon.value or 0
        if coupon.max_discount and discount > coupon.max_discount:
            discount = coupon.max_discount
        return {'coupon': coupon, 'discount': discount}

    def apply_coupon(self, code, order_id):
        order = Order.objects.filter(id=order_id).first()
        if not order:
            raise ValueError('Order not found')
        result = self.validate_coupon(code, order.subtotal or 0)
        discount = result['discount']
        order.discount = discount
        order.total_amount = (order.subtotal or 0) - discount + (order.shipping_fee or 0)
        order.save(update_fields=['discount', 'total_amount'])
        return order


class RefundService:
    def create_refund(self, payment_id, amount):
        payment = Payment.objects.filter(id=payment_id).first()
        if not payment:
            raise ValueError('Payment not found')
        refund = Refund.objects.create(payment=payment, amount=amount, status=1, efunded_at=int(time.time()))
        return refund
