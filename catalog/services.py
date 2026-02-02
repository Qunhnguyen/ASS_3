from catalog.repositories import BookRepository, InventoryRepository


class BookService:
    def __init__(self):
        self.books = BookRepository()
        self.inventory = InventoryRepository()

    def getDetail(self, book_id):
        book = self.books.get_detail(book_id)
        if not book:
            raise ValueError('Book not found')
        return book

    def updateStock(self, book_edition_id, quantity, warehouse_id=None):
        item = self.inventory.get_item(book_edition_id, warehouse_id=warehouse_id)
        if not item:
            raise ValueError('Inventory item not found')
        if quantity < 0:
            raise ValueError('Quantity must be non-negative')
        return self.inventory.update_quantity(item, quantity)
