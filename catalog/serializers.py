from rest_framework import serializers
from catalog.models import Book, BookImage, Category, Tag, BookEdition
from catalog.models import Review, Rating


class BookImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = BookImage
        fields = ['id', 'url', 'is_cover', 'sort_order']


class BookEditionSerializer(serializers.ModelSerializer):
    class Meta:
        model = BookEdition
        fields = ['id', 'isbn', 'pages', 'publish_date', 'book_format_id']


class BookSerializer(serializers.ModelSerializer):
    images = BookImageSerializer(many=True, read_only=True)
    editions = BookEditionSerializer(many=True, read_only=True)

    class Meta:
        model = Book
        fields = ['id', 'title', 'price', 'description', 'status', 'created_at', 'language_id', 'publisher_id', 'category_id', 'images', 'editions']


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name', 'slug']


class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = ['id', 'name']


class UpdateStockSerializer(serializers.Serializer):
    bookEditionId = serializers.IntegerField()
    quantity = serializers.IntegerField()
    warehouseId = serializers.IntegerField(required=False)


class ReviewSerializer(serializers.ModelSerializer):
    class Meta:
        model = Review
        fields = ['id', 'user_id', 'book_id', 'content', 'created_at', 'status']


class RatingSerializer(serializers.ModelSerializer):
    class Meta:
        model = Rating
        fields = ['id', 'user_id', 'book_id', 'stars', 'created_at']


class CreateReviewSerializer(serializers.Serializer):
    content = serializers.CharField()
    stars = serializers.IntegerField()
