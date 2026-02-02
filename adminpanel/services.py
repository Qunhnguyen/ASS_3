from accounts.models import User
from catalog.models import Book
from orders.models import Order
from orders.services import OrderService


class AdminService:
    def manageUser(self, user_id, status):
        user = User.objects.filter(id=user_id).first()
        if not user:
            raise ValueError('User not found')
        user.status = status
        user.save(update_fields=['status'])
        return user

    def manageBook(self, book_id, **kwargs):
        book = Book.objects.filter(id=book_id).first()
        if not book:
            raise ValueError('Book not found')
        for key, value in kwargs.items():
            setattr(book, key, value)
        book.save()
        return book

    def manageOrder(self, order_id, status_id):
        order = Order.objects.filter(id=order_id).first()
        if not order:
            raise ValueError('Order not found')
        service = OrderService()
        return service.updateStatus(order, status_id)
