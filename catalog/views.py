from rest_framework import views, status, permissions
from rest_framework.response import Response

from catalog.models import Book, Category, Tag
import time
from catalog.serializers import BookSerializer, CategorySerializer, TagSerializer, ReviewSerializer, CreateReviewSerializer, UpdateStockSerializer
from catalog.models import Review, Rating
from orders.models import OrderItem, Order
from catalog.services import BookService


class BookListView(views.APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        qs = Book.objects.all()
        keyword = request.query_params.get('keyword')
        if keyword:
            qs = qs.filter(title__icontains=keyword)
        category_id = request.query_params.get('categoryId')
        if category_id:
            qs = qs.filter(category_id=category_id)
        tag_id = request.query_params.get('tagId')
        if tag_id:
            qs = qs.filter(book_tags__tag_id=tag_id)
        min_price = request.query_params.get('minPrice')
        if min_price:
            qs = qs.filter(price__gte=min_price)
        max_price = request.query_params.get('maxPrice')
        if max_price:
            qs = qs.filter(price__lte=max_price)
        sort = request.query_params.get('sort')
        if sort in {'price', '-price', 'created_at', '-created_at'}:
            qs = qs.order_by(sort)
        return Response(BookSerializer(qs, many=True).data)


class BookDetailView(views.APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request, book_id):
        service = BookService()
        try:
            book = service.getDetail(book_id)
        except ValueError as exc:
            return Response({'detail': str(exc)}, status=status.HTTP_404_NOT_FOUND)
        return Response(BookSerializer(book).data)


class BookStockUpdateView(views.APIView):
    def patch(self, request):
        serializer = UpdateStockSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        service = BookService()
        try:
            item = service.updateStock(
                serializer.validated_data['bookEditionId'],
                serializer.validated_data['quantity'],
                serializer.validated_data.get('warehouseId'),
            )
        except ValueError as exc:
            return Response({'detail': str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        return Response({'inventoryItemId': item.id, 'quantity': item.quantity})


class CategoryListView(views.APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        return Response(CategorySerializer(Category.objects.all(), many=True).data)


class TagListView(views.APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        return Response(TagSerializer(Tag.objects.all(), many=True).data)


class BookReviewListCreateView(views.APIView):
    def get(self, request, book_id):
        reviews = Review.objects.filter(book_id=book_id, status=1)
        return Response(ReviewSerializer(reviews, many=True).data)

    def post(self, request, book_id):
        serializer = CreateReviewSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        purchased = OrderItem.objects.filter(order__user=request.user, book_id=book_id).exists()
        if not purchased:
            return Response({'detail': 'Must purchase before review'}, status=status.HTTP_400_BAD_REQUEST)
        review = Review.objects.create(
            user=request.user,
            book_id=book_id,
            content=serializer.validated_data['content'],
            created_at=int(time.time()),
            status=0,
        )
        Rating.objects.create(
            user=request.user,
            book_id=book_id,
            stars=serializer.validated_data['stars'],
            created_at=int(time.time()),
        )
        return Response(ReviewSerializer(review).data, status=status.HTTP_201_CREATED)


class ReviewApproveView(views.APIView):
    def patch(self, request, review_id):
        review = Review.objects.filter(id=review_id).first()
        if not review:
            return Response({'detail': 'Review not found'}, status=status.HTTP_404_NOT_FOUND)
        review.status = 1
        review.save(update_fields=['status'])
        return Response(ReviewSerializer(review).data)
