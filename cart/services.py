import time
from django.db import transaction

from cart.models import Cart, CartItem, Wishlist, WishlistItem
from inventory.models import InventoryItem
from catalog.models import Book, BookEdition


class CartRepository:
    def get_or_create_cart(self, user):
        cart = Cart.objects.filter(user=user).first()
        if cart:
            return cart
        return Cart.objects.create(user=user, total_price=0, updated_at=int(time.time()))

    def get_item(self, cart, book_edition_id):
        return CartItem.objects.filter(cart=cart, book_edition_id=book_edition_id).first()

    def save_item(self, item):
        item.save()
        return item

    def delete_item(self, item):
        item.delete()

    def list_items(self, cart):
        return CartItem.objects.filter(cart=cart)


class InventoryRepository:
    def get_available_qty(self, book_edition_id):
        item = InventoryItem.objects.filter(book_edition_id=book_edition_id).first()
        if not item:
            return 0
        return max(0, item.quantity - item.reserved_qty)


class WishlistRepository:
    def get_or_create_wishlist(self, user):
        wishlist = Wishlist.objects.filter(user=user).first()
        if wishlist:
            return wishlist
        return Wishlist.objects.create(user=user, created_at=int(time.time()))

    def add_item(self, wishlist, book_id):
        return WishlistItem.objects.create(wishlist=wishlist, book_id=book_id, added_at=int(time.time()))

    def remove_item(self, item_id, wishlist):
        return WishlistItem.objects.filter(id=item_id, wishlist=wishlist).delete()

    def list_items(self, wishlist):
        return WishlistItem.objects.filter(wishlist=wishlist)


class CartService:
    def __init__(self):
        self.carts = CartRepository()
        self.inventory = InventoryRepository()

    def addBook(self, user, book_edition_id, quantity):
        if quantity <= 0:
            raise ValueError('Quantity must be > 0')
        available = self.inventory.get_available_qty(book_edition_id)
        if available <= 0:
            raise ValueError('Out of stock')
        cart = self.carts.get_or_create_cart(user)
        item = self.carts.get_item(cart, book_edition_id)
        if item:
            item.quantity += quantity
        else:
            edition = BookEdition.objects.filter(id=book_edition_id).first()
            if not edition:
                raise ValueError('Book edition not found')
            item = CartItem(
                cart=cart,
                book_edition=edition,
                book=edition.book,
                quantity=quantity,
                unit_price=edition.book.price,
            )
        self.carts.save_item(item)
        self.computeTotal(cart)
        return item

    def removeBook(self, user, item_id):
        cart = self.carts.get_or_create_cart(user)
        item = CartItem.objects.filter(id=item_id, cart=cart).first()
        if not item:
            raise ValueError('Cart item not found')
        self.carts.delete_item(item)
        self.computeTotal(cart)

    def computeTotal(self, cart):
        total = 0
        for item in self.carts.list_items(cart):
            total += int(item.quantity) * (item.unit_price or 0)
        cart.total_price = total
        cart.updated_at = int(time.time())
        cart.save(update_fields=['total_price', 'updated_at'])
        return cart


class WishlistService:
    def __init__(self):
        self.wishlists = WishlistRepository()

    def add_item(self, user, book_id):
        wishlist = self.wishlists.get_or_create_wishlist(user)
        return self.wishlists.add_item(wishlist, book_id)

    def remove_item(self, user, item_id):
        wishlist = self.wishlists.get_or_create_wishlist(user)
        self.wishlists.remove_item(item_id, wishlist)

    def list_items(self, user):
        wishlist = self.wishlists.get_or_create_wishlist(user)
        return self.wishlists.list_items(wishlist)
