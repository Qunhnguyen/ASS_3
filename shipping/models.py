from django.db import models


class Carrier(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)
    name = models.CharField(db_column='Name', max_length=255, null=True, blank=True)
    hotline = models.CharField(db_column='Hotline', max_length=255, null=True, blank=True)
    website = models.CharField(db_column='Website', max_length=255, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'carrier'


class ShippingMethod(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)
    name = models.CharField(db_column='Name', max_length=255, null=True, blank=True)
    base_fee = models.DecimalField(db_column='BaseFee', max_digits=19, decimal_places=0, null=True, blank=True)
    eta_days = models.IntegerField(db_column='EtaDays')

    class Meta:
        managed = False
        db_table = 'shippingmethod'


class ShippingFeeRule(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)
    shipping_method = models.ForeignKey('shipping.ShippingMethod', db_column='ShippingMethodID', on_delete=models.DO_NOTHING, related_name='fee_rules')
    min_weight = models.DecimalField(db_column='MinWeight', max_digits=19, decimal_places=0, null=True, blank=True)
    max_weight = models.DecimalField(db_column='MaxWeight', max_digits=19, decimal_places=0, null=True, blank=True)
    fee = models.DecimalField(db_column='Fee', max_digits=19, decimal_places=0, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'shippingfeerule'


class Shipment(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)
    order = models.ForeignKey('orders.Order', db_column='OrderID', on_delete=models.DO_NOTHING, related_name='shipments')
    carrier = models.ForeignKey('shipping.Carrier', db_column='CarrierID', on_delete=models.DO_NOTHING, related_name='shipments')
    shipping_method = models.ForeignKey('shipping.ShippingMethod', db_column='ShippingMethodID', on_delete=models.DO_NOTHING, related_name='shipments')
    tracking_code = models.CharField(db_column='TrackingCode', max_length=255, null=True, blank=True)
    status = models.IntegerField(db_column='Status', null=True, blank=True)
    hipped_at = models.IntegerField(db_column='HippedAt', null=True, blank=True)
    delivered_at = models.IntegerField(db_column='DeliveredAt', null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'shipment'


class ShipmentItem(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)
    order_item = models.ForeignKey('orders.OrderItem', db_column='OrderItemID', on_delete=models.DO_NOTHING, related_name='shipment_items')
    shipment = models.ForeignKey('shipping.Shipment', db_column='ShipmentID', on_delete=models.DO_NOTHING, related_name='items')
    quantity = models.IntegerField(db_column='Quantity')

    class Meta:
        managed = False
        db_table = 'shipmentitem'


class TrackingEvent(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)
    shipment = models.ForeignKey('shipping.Shipment', db_column='ShipmentID', on_delete=models.DO_NOTHING, related_name='tracking_events')
    status = models.IntegerField(db_column='Status', null=True, blank=True)
    location = models.CharField(db_column='Location', max_length=255, null=True, blank=True)
    occurred_at = models.IntegerField(db_column='OccurredAt', null=True, blank=True)
    note = models.CharField(db_column='Note', max_length=255, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'trackingevent'
