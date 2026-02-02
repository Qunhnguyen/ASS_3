from rest_framework import serializers
from cart.models import Cart, CartItem, Wishlist, WishlistItem


class CartItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = CartItem
        fields = ['id', 'book_id', 'book_edition_id', 'quantity', 'unit_price']


class CartSerializer(serializers.ModelSerializer):
    items = CartItemSerializer(many=True, read_only=True)

    class Meta:
        model = Cart
        fields = ['id', 'total_price', 'updated_at', 'items']


class AddCartItemSerializer(serializers.Serializer):
    bookEditionId = serializers.IntegerField()
    quantity = serializers.IntegerField()


class UpdateCartItemSerializer(serializers.Serializer):
    quantity = serializers.IntegerField()


class WishlistItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = WishlistItem
        fields = ['id', 'wishlist_id', 'book_id', 'added_at']


class AddWishlistItemSerializer(serializers.Serializer):
    bookId = serializers.IntegerField()
