from django.db import models


class Warehouse(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)
    name = models.CharField(db_column='Name', max_length=255, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'warehouse'


class InventoryItem(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)
    book_edition = models.ForeignKey('catalog.BookEdition', db_column='BookEditionID', on_delete=models.DO_NOTHING, related_name='inventory_items')
    warehouse = models.ForeignKey('inventory.Warehouse', db_column='WarehouseID', on_delete=models.DO_NOTHING, related_name='inventory_items')
    quantity = models.IntegerField(db_column='Quantity')
    reserved_qty = models.IntegerField(db_column='ReservedQty')
    updated_at = models.IntegerField(db_column='UpdatedAt', null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'inventoryitem'


class StockReceipt(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)
    warehouse = models.ForeignKey('inventory.Warehouse', db_column='WarehouseID', on_delete=models.DO_NOTHING, related_name='stock_receipts')
    created_at = models.IntegerField(db_column='CreatedAt', null=True, blank=True)
    note = models.CharField(db_column='Note', max_length=255, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'stockreceipt'


class StockMovement(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)
    stock_receipt = models.ForeignKey('inventory.StockReceipt', db_column='StockReceiptID', on_delete=models.DO_NOTHING, related_name='movements')
    inventory_item = models.ForeignKey('inventory.InventoryItem', db_column='InventoryItemID', on_delete=models.DO_NOTHING, related_name='movements')
    type = models.IntegerField(db_column='Type', null=True, blank=True)
    qty = models.IntegerField(db_column='Qty')
    ref_type = models.CharField(db_column='RefType', max_length=255, null=True, blank=True)
    created_at = models.IntegerField(db_column='CreatedAt', null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'stockmovement'
