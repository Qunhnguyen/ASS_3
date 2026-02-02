from catalog.models import Book, BookEdition, Category, Tag
from inventory.models import InventoryItem


class BookRepository:
    def get_detail(self, book_id):
        return Book.objects.filter(id=book_id).first()

    def filter_books(self, **filters):
        return Book.objects.filter(**filters)


class InventoryRepository:
    def get_item(self, book_edition_id, warehouse_id=None):
        qs = InventoryItem.objects.filter(book_edition_id=book_edition_id)
        if warehouse_id:
            qs = qs.filter(warehouse_id=warehouse_id)
        return qs.first()

    def update_quantity(self, item, quantity):
        item.quantity = quantity
        item.save(update_fields=['quantity'])
        return item
