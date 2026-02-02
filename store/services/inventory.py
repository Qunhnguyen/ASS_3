from inventory.models import InventoryItem, StockMovement, StockReceipt


class InventoryUiService:
    def list_items(self, book_edition_id=None):
        qs = InventoryItem.objects.all()
        if book_edition_id:
            qs = qs.filter(book_edition_id=book_edition_id)
        return qs

    def list_movements(self):
        return StockMovement.objects.all().order_by('-created_at')

    def list_receipts(self):
        return StockReceipt.objects.all().order_by('-created_at')
