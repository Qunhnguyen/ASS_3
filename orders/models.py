from django.db import models


class OrderStatus(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)
    code = models.IntegerField(db_column='Code', null=True, blank=True)
    name = models.CharField(db_column='Name', max_length=255, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'orderstatus'


class Order(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)
    order_status = models.ForeignKey('orders.OrderStatus', db_column='OrderStatusID', on_delete=models.DO_NOTHING, related_name='orders')
    user = models.ForeignKey('accounts.User', db_column='UserID', on_delete=models.DO_NOTHING, related_name='orders')
    order_date = models.IntegerField(db_column='OrderDate', null=True, blank=True)
    subtotal = models.DecimalField(db_column='Subtotal', max_digits=19, decimal_places=0, null=True, blank=True)
    discount = models.DecimalField(db_column='Discount', max_digits=19, decimal_places=0, null=True, blank=True)
    shipping_fee = models.DecimalField(db_column='ShippingFee', max_digits=19, decimal_places=0, null=True, blank=True)
    total_amount = models.DecimalField(db_column='TotalAmount', max_digits=19, decimal_places=0, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'order'


class OrderItem(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)
    book_edition = models.ForeignKey('catalog.BookEdition', db_column='BookEditionID', on_delete=models.DO_NOTHING, related_name='order_items')
    book = models.ForeignKey('catalog.Book', db_column='BookID', on_delete=models.DO_NOTHING, related_name='order_items')
    order = models.ForeignKey('orders.Order', db_column='OrderID', on_delete=models.DO_NOTHING, related_name='items')
    quantity = models.IntegerField(db_column='Quantity')
    unit_price = models.DecimalField(db_column='UnitPrice', max_digits=19, decimal_places=0, null=True, blank=True)
    line_total = models.DecimalField(db_column='LineTotal', max_digits=19, decimal_places=0, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'orderitem'


class OrderHistory(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)
    order = models.ForeignKey('orders.Order', db_column='OrderID', on_delete=models.DO_NOTHING, related_name='history')
    changed_at = models.IntegerField(db_column='ChangedAt', null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'orderhistory'


class CancellationRequest(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)
    order = models.ForeignKey('orders.Order', db_column='OrderID', on_delete=models.DO_NOTHING, related_name='cancellation_requests')
    reason = models.CharField(db_column='Reason', max_length=255, null=True, blank=True)
    status = models.IntegerField(db_column='Status', null=True, blank=True)
    requested_at = models.IntegerField(db_column='RequestedAt', null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'cancellationrequest'


class Invoice(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)
    order = models.ForeignKey('orders.Order', db_column='OrderID', on_delete=models.DO_NOTHING, related_name='invoices')
    issued_at = models.IntegerField(db_column='IssuedAt', null=True, blank=True)
    tax_amount = models.DecimalField(db_column='TaxAmount', max_digits=19, decimal_places=0, null=True, blank=True)
    total_amount = models.DecimalField(db_column='TotalAmount', max_digits=19, decimal_places=0, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'invoice'


class InvoiceItem(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)
    invoice = models.ForeignKey('orders.Invoice', db_column='InvoiceID', on_delete=models.DO_NOTHING, related_name='items')
    description = models.CharField(db_column='Description', max_length=255, null=True, blank=True)
    amount = models.DecimalField(db_column='Amount', max_digits=19, decimal_places=0, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'invoiceitem'


class ReturnRequest(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)
    order = models.ForeignKey('orders.Order', db_column='OrderID', on_delete=models.DO_NOTHING, related_name='return_requests')
    reason = models.CharField(db_column='Reason', max_length=255, null=True, blank=True)
    status = models.IntegerField(db_column='Status', null=True, blank=True)
    requested_at = models.IntegerField(db_column='RequestedAt', null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'returnrequest'


class ReturnItem(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)
    return_request = models.ForeignKey('orders.ReturnRequest', db_column='ReturnRequestID', on_delete=models.DO_NOTHING, related_name='items')
    quantity = models.IntegerField(db_column='Quantity')
    condition_note = models.CharField(db_column='ConditionNote', max_length=255, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'returnitem'
