import time
from decimal import Decimal, InvalidOperation
from django.db import transaction

from catalog.models import Book, BookEdition, BookFormat, BookImage
from inventory.models import InventoryItem, Warehouse, StockReceipt, StockMovement


class InventoryRepository:
    def get_item(self, item_id):
        return InventoryItem.objects.filter(id=item_id).first()

    def get_item_by_edition(self, book_edition_id, warehouse_id=None):
        qs = InventoryItem.objects.filter(book_edition_id=book_edition_id)
        if warehouse_id:
            qs = qs.filter(warehouse_id=warehouse_id)
        return qs.first()

    def list_items(self, book_edition_id=None, warehouse_id=None):
        qs = InventoryItem.objects.all()
        if book_edition_id:
            qs = qs.filter(book_edition_id=book_edition_id)
        if warehouse_id:
            qs = qs.filter(warehouse_id=warehouse_id)
        return qs

    def create_or_update_item(self, book_edition_id, warehouse_id, qty):
        item = self.get_item_by_edition(book_edition_id, warehouse_id)
        if item:
            item.quantity += qty
            item.save(update_fields=['quantity'])
            return item
        return InventoryItem.objects.create(
            book_edition_id=book_edition_id,
            warehouse_id=warehouse_id,
            quantity=qty,
            reserved_qty=0,
            updated_at=int(time.time()),
        )

    def update_item(self, item, qty):
        item.quantity = qty
        item.updated_at = int(time.time())
        item.save(update_fields=['quantity', 'updated_at'])
        return item


class StockRepository:
    def create_receipt(self, warehouse_id, note=None):
        return StockReceipt.objects.create(warehouse_id=warehouse_id, created_at=int(time.time()), note=note)

    def create_movement(self, receipt, item, move_type, qty, ref_type=None):
        return StockMovement.objects.create(
            stock_receipt=receipt,
            inventory_item=item,
            type=move_type,
            qty=qty,
            ref_type=ref_type,
            created_at=int(time.time()),
        )


class InventoryStaffService:
    def __init__(self):
        self.inventory = InventoryRepository()
        self.stock = StockRepository()

    def _parse_price(self, value):
        if value is None:
            return None
        if isinstance(value, (int, float, Decimal)):
            return Decimal(str(value))
        raw = str(value).replace('.', '').replace(',', '')
        try:
            return Decimal(raw)
        except InvalidOperation:
            raise ValueError('Price must be a decimal number')

    def addBook(self, title, price, category_id, publisher_id, language_id, book_format_id, pages, isbn=None, image_url=None):
        price = self._parse_price(price)
        book = Book.objects.create(
            title=title,
            price=price,
            category_id=category_id,
            publisher_id=publisher_id,
            language_id=language_id,
            status=1,
            created_at=int(time.time()),
        )
        edition = BookEdition.objects.create(
            book=book,
            book_format_id=book_format_id,
            isbn=isbn,
            pages=pages,
            publish_date=int(time.time()),
        )
        if image_url:
            BookImage.objects.create(
                book=book,
                url=image_url,
                is_cover=True,
                sort_order=1,
            )
        return book, edition

    def updateBook(self, book_id, **kwargs):
        book = Book.objects.filter(id=book_id).first()
        if not book:
            raise ValueError('Book not found')
        if 'price' in kwargs and kwargs['price'] is not None:
            kwargs['price'] = self._parse_price(kwargs['price'])
        for key, value in kwargs.items():
            setattr(book, key, value)
        book.save()
        return book

    def checkStock(self, book_edition_id, warehouse_id=None):
        item = self.inventory.get_item_by_edition(book_edition_id, warehouse_id)
        if not item:
            return 0
        return item.quantity - item.reserved_qty

    def removeBook(self, book_id):
        book = Book.objects.filter(id=book_id).first()
        if not book:
            raise ValueError('Book not found')
        book.status = 0
        book.save(update_fields=['status'])
        return book

    def receive_stock(self, warehouse_id, items):
        with transaction.atomic():
            receipt = self.stock.create_receipt(warehouse_id, note='API receipt')
            for item in items:
                inv_item = self.inventory.create_or_update_item(item['bookEditionId'], warehouse_id, item['qty'])
                self.stock.create_movement(receipt, inv_item, move_type=1, qty=item['qty'], ref_type='RECEIPT')
        return receipt

    def receive_stock_simple(self, warehouse_id, book_edition_id, qty, note='UI receipt'):
        with transaction.atomic():
            receipt = self.stock.create_receipt(warehouse_id, note=note)
            inv_item = self.inventory.create_or_update_item(book_edition_id, warehouse_id, qty)
            self.stock.create_movement(receipt, inv_item, move_type=1, qty=qty, ref_type='RECEIPT')
        return receipt

    def movement(self, inventory_item_id, move_type, qty, ref_type=None):
        item = self.inventory.get_item(inventory_item_id)
        if not item:
            raise ValueError('Inventory item not found')
        if qty <= 0:
            raise ValueError('Qty must be > 0')
        receipt = self.stock.create_receipt(item.warehouse_id, note='API movement')
        if move_type == 2:
            if item.quantity - item.reserved_qty < qty:
                raise ValueError('Insufficient stock')
            item.quantity -= qty
        else:
            item.quantity += qty
        item.updated_at = int(time.time())
        item.save(update_fields=['quantity', 'updated_at'])
        self.stock.create_movement(receipt, item, move_type=move_type, qty=qty, ref_type=ref_type)
        return item
