import time
from cart.models import Cart, CartItem
from catalog.models import BookEdition
from inventory.models import InventoryItem


class CartService:
    def get_cart(self, user):
        cart = Cart.objects.filter(user=user).first()
        if cart:
            return cart
        return Cart.objects.create(user=user, total_price=0, updated_at=int(time.time()))

    def list_items(self, cart):
        return CartItem.objects.filter(cart=cart)

    def add_item(self, user, book_edition_id, qty):
        cart = self.get_cart(user)
        item = CartItem.objects.filter(cart=cart, book_edition_id=book_edition_id).first()
        if item:
            item.quantity += qty
            item.save(update_fields=['quantity'])
        else:
            edition = BookEdition.objects.filter(id=book_edition_id).select_related('book').first()
            item = CartItem.objects.create(
                cart=cart,
                book_edition=edition,
                book=edition.book,
                quantity=qty,
                unit_price=edition.book.price,
            )
        self.compute_total(cart)
        return item

    def update_qty(self, item_id, qty):
        item = CartItem.objects.filter(id=item_id).first()
        if not item:
            return None
        item.quantity = qty
        item.save(update_fields=['quantity'])
        self.compute_total(item.cart)
        return item

    def remove_item(self, item_id):
        item = CartItem.objects.filter(id=item_id).first()
        if not item:
            return None
        cart = item.cart
        item.delete()
        self.compute_total(cart)
        return cart

    def compute_total(self, cart):
        total = 0
        for item in self.list_items(cart):
            total += (item.unit_price or 0) * item.quantity
        cart.total_price = total
        cart.updated_at = int(time.time())
        cart.save(update_fields=['total_price', 'updated_at'])
        return cart
