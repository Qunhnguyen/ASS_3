from catalog.models import Review, Rating
from orders.models import OrderItem


class ReviewsUiService:
    def can_review(self, user, book_id):
        return OrderItem.objects.filter(order__user=user, book_id=book_id).exists()

    def list_reviews(self, book_id):
        reviews = Review.objects.filter(book_id=book_id, status=1).select_related('user')
        ratings = {r.user_id: r.stars for r in Rating.objects.filter(book_id=book_id)}
        return [{'review': r, 'stars': ratings.get(r.user_id, None)} for r in reviews]

    def create_review(self, user, book_id, content, stars):
        review = Review.objects.create(user=user, book_id=book_id, content=content, created_at=0, status=0)
        Rating.objects.create(user=user, book_id=book_id, stars=stars, created_at=0)
        return review

    def approve(self, review_id, approved=True):
        review = Review.objects.filter(id=review_id).first()
        if not review:
            return None
        review.status = 1 if approved else 2
        review.save(update_fields=['status'])
        return review
