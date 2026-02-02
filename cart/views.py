from rest_framework import views, status
from rest_framework.response import Response

from cart.models import CartItem
from cart.serializers import CartSerializer, AddCartItemSerializer, UpdateCartItemSerializer, WishlistItemSerializer, AddWishlistItemSerializer
from cart.services import CartService, WishlistService


class CartView(views.APIView):
    def get(self, request):
        service = CartService()
        cart = service.carts.get_or_create_cart(request.user)
        service.computeTotal(cart)
        return Response(CartSerializer(cart).data)


class CartItemListView(views.APIView):
    def post(self, request):
        serializer = AddCartItemSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        service = CartService()
        try:
            item = service.addBook(request.user, serializer.validated_data['bookEditionId'], serializer.validated_data['quantity'])
        except ValueError as exc:
            return Response({'detail': str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        return Response({'id': item.id}, status=status.HTTP_201_CREATED)


class CartItemDetailView(views.APIView):
    def patch(self, request, item_id):
        serializer = UpdateCartItemSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        item = CartItem.objects.filter(id=item_id, cart__user=request.user).first()
        if not item:
            return Response({'detail': 'Cart item not found'}, status=status.HTTP_404_NOT_FOUND)
        qty = serializer.validated_data['quantity']
        if qty <= 0:
            return Response({'detail': 'Quantity must be > 0'}, status=status.HTTP_400_BAD_REQUEST)
        item.quantity = qty
        item.save(update_fields=['quantity'])
        service = CartService()
        service.computeTotal(item.cart)
        return Response({'id': item.id})

    def delete(self, request, item_id):
        service = CartService()
        try:
            service.removeBook(request.user, item_id)
        except ValueError as exc:
            return Response({'detail': str(exc)}, status=status.HTTP_404_NOT_FOUND)
        return Response(status=status.HTTP_204_NO_CONTENT)


class WishlistView(views.APIView):
    def get(self, request):
        service = WishlistService()
        items = service.list_items(request.user)
        return Response(WishlistItemSerializer(items, many=True).data)


class WishlistItemView(views.APIView):
    def post(self, request):
        serializer = AddWishlistItemSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        service = WishlistService()
        item = service.add_item(request.user, serializer.validated_data['bookId'])
        return Response({'id': item.id}, status=status.HTTP_201_CREATED)

    def delete(self, request, item_id):
        service = WishlistService()
        service.remove_item(request.user, item_id)
        return Response(status=status.HTTP_204_NO_CONTENT)
