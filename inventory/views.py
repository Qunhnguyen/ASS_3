from rest_framework import views, status
from rest_framework.response import Response

from inventory.serializers import InventoryItemSerializer, CreateReceiptSerializer, CreateMovementSerializer, InventoryBookSerializer, InventoryBookUpdateSerializer, CheckStockSerializer
from inventory.services import InventoryStaffService
from inventory.models import InventoryItem


class InventoryItemListView(views.APIView):
    def get(self, request):
        book_edition_id = request.query_params.get('bookEditionId')
        warehouse_id = request.query_params.get('warehouseId')
        service = InventoryStaffService()
        items = service.inventory.list_items(book_edition_id=book_edition_id, warehouse_id=warehouse_id)
        return Response(InventoryItemSerializer(items, many=True).data)


class InventoryReceiptCreateView(views.APIView):
    def post(self, request):
        serializer = CreateReceiptSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        service = InventoryStaffService()
        receipt = service.receive_stock(serializer.validated_data['warehouseId'], serializer.validated_data['items'])
        return Response({'id': receipt.id}, status=status.HTTP_201_CREATED)


class InventoryMovementCreateView(views.APIView):
    def post(self, request):
        serializer = CreateMovementSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        service = InventoryStaffService()
        try:
            item = service.movement(
                serializer.validated_data['inventoryItemId'],
                serializer.validated_data['type'],
                serializer.validated_data['qty'],
                serializer.validated_data.get('refType'),
            )
        except ValueError as exc:
            return Response({'detail': str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(InventoryItemSerializer(item).data)


class InventoryBookCreateView(views.APIView):
    def post(self, request):
        serializer = InventoryBookSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        service = InventoryStaffService()
        book, edition = service.addBook(
            serializer.validated_data['title'],
            serializer.validated_data['price'],
            serializer.validated_data['categoryId'],
            serializer.validated_data['publisherId'],
            serializer.validated_data['languageId'],
            serializer.validated_data['bookFormatId'],
            serializer.validated_data['pages'],
            serializer.validated_data.get('isbn'),
        )
        return Response({'bookId': book.id, 'bookEditionId': edition.id}, status=status.HTTP_201_CREATED)


class InventoryBookUpdateView(views.APIView):
    def patch(self, request, book_id):
        serializer = InventoryBookUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        service = InventoryStaffService()
        try:
            book = service.updateBook(book_id, **serializer.validated_data)
        except ValueError as exc:
            return Response({'detail': str(exc)}, status=status.HTTP_404_NOT_FOUND)
        return Response({'id': book.id})


class InventoryBookRemoveView(views.APIView):
    def delete(self, request, book_id):
        service = InventoryStaffService()
        try:
            book = service.removeBook(book_id)
        except ValueError as exc:
            return Response({'detail': str(exc)}, status=status.HTTP_404_NOT_FOUND)
        return Response({'id': book.id})


class InventoryCheckStockView(views.APIView):
    def post(self, request):
        serializer = CheckStockSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        service = InventoryStaffService()
        qty = service.checkStock(serializer.validated_data['bookEditionId'], serializer.validated_data.get('warehouseId'))
        return Response({'available': qty})
