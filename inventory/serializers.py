from rest_framework import serializers
from inventory.models import InventoryItem, StockReceipt, StockMovement


class InventoryItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = InventoryItem
        fields = ['id', 'book_edition_id', 'warehouse_id', 'quantity', 'reserved_qty', 'updated_at']


class CreateReceiptSerializer(serializers.Serializer):
    warehouseId = serializers.IntegerField()
    items = serializers.ListField(child=serializers.DictField())


class CreateMovementSerializer(serializers.Serializer):
    inventoryItemId = serializers.IntegerField()
    type = serializers.IntegerField()
    qty = serializers.IntegerField()
    refType = serializers.CharField(required=False, allow_blank=True)
    refId = serializers.CharField(required=False, allow_blank=True)


class InventoryBookSerializer(serializers.Serializer):
    title = serializers.CharField()
    price = serializers.DecimalField(max_digits=19, decimal_places=0)
    categoryId = serializers.IntegerField()
    publisherId = serializers.IntegerField()
    languageId = serializers.IntegerField()
    bookFormatId = serializers.IntegerField()
    pages = serializers.IntegerField()
    isbn = serializers.CharField(required=False, allow_blank=True)


class InventoryBookUpdateSerializer(serializers.Serializer):
    title = serializers.CharField(required=False, allow_blank=True)
    price = serializers.DecimalField(max_digits=19, decimal_places=0, required=False)
    status = serializers.IntegerField(required=False)
    description = serializers.CharField(required=False, allow_blank=True)


class CheckStockSerializer(serializers.Serializer):
    bookEditionId = serializers.IntegerField()
    warehouseId = serializers.IntegerField(required=False)
