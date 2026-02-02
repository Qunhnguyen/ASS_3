from django.core.paginator import Paginator

from catalog.models import Book, Category, Tag, Review
from inventory.models import InventoryItem


class CatalogService:
    def get_featured(self, limit=6):
        return Book.objects.all()[:limit]

    def list_books(self, keyword=None, category_id=None, tag_id=None, min_price=None, max_price=None, sort=None, page=1, page_size=12):
        qs = Book.objects.all()
        if keyword:
            qs = qs.filter(title__icontains=keyword)
        if category_id:
            qs = qs.filter(category_id=category_id)
        if tag_id:
            qs = qs.filter(book_tags__tag_id=tag_id)
        if min_price:
            qs = qs.filter(price__gte=min_price)
        if max_price:
            qs = qs.filter(price__lte=max_price)
        if sort in {'price', '-price', 'created_at', '-created_at'}:
            qs = qs.order_by(sort)
        paginator = Paginator(qs, page_size)
        return paginator.get_page(page)

    def get_book(self, book_id):
        return Book.objects.filter(id=book_id).first()

    def get_stock(self, book_edition_id):
        item = InventoryItem.objects.filter(book_edition_id=book_edition_id).first()
        if not item:
            return 0
        return max(0, item.quantity - item.reserved_qty)

    def list_categories(self):
        return Category.objects.all()

    def list_tags(self):
        return Tag.objects.all()

    def list_reviews(self, book_id):
        return Review.objects.filter(book_id=book_id, status=1)
