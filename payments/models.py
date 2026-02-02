from django.db import models


class PaymentMethod(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)
    code = models.CharField(db_column='Code', max_length=255, null=True, blank=True)
    name = models.CharField(db_column='Name', max_length=255, null=True, blank=True)
    enabled = models.BooleanField(db_column='Enabled', default=False)

    class Meta:
        managed = False
        db_table = 'paymentmethod'


class PaymentGateway(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)
    name = models.CharField(db_column='Name', max_length=255, null=True, blank=True)
    config_json = models.IntegerField(db_column='ConfigJson', null=True, blank=True)
    status = models.IntegerField(db_column='Status', null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'paymentgateway'


class Payment(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)
    payment_method = models.ForeignKey('payments.PaymentMethod', db_column='PaymentMethodID', on_delete=models.DO_NOTHING, related_name='payments')
    order = models.ForeignKey('orders.Order', db_column='OrderID', on_delete=models.DO_NOTHING, related_name='payments')
    amount = models.DecimalField(db_column='Amount', max_digits=19, decimal_places=0, null=True, blank=True)
    status = models.IntegerField(db_column='Status', null=True, blank=True)
    paid_at = models.IntegerField(db_column='PaidAt', null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'payment'


class PaymentTransaction(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)
    payment_gateway = models.ForeignKey('payments.PaymentGateway', db_column='PaymentGatewayID', on_delete=models.DO_NOTHING, related_name='transactions')
    payment = models.ForeignKey('payments.Payment', db_column='PaymentID', on_delete=models.DO_NOTHING, related_name='transactions')
    amount = models.DecimalField(db_column='Amount', max_digits=19, decimal_places=0, null=True, blank=True)
    status = models.IntegerField(db_column='Status', null=True, blank=True)
    created_at = models.IntegerField(db_column='CreatedAt', null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'paymenttransaction'


class Refund(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)
    payment = models.ForeignKey('payments.Payment', db_column='PaymentID', on_delete=models.DO_NOTHING, related_name='refunds')
    amount = models.DecimalField(db_column='Amount', max_digits=19, decimal_places=0, null=True, blank=True)
    status = models.IntegerField(db_column='Status', null=True, blank=True)
    efunded_at = models.IntegerField(db_column='EfundedAt', null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'refund'


class Promotion(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)
    name = models.CharField(db_column='Name', max_length=255, null=True, blank=True)
    start_at = models.IntegerField(db_column='StartAt', null=True, blank=True)
    end_at = models.IntegerField(db_column='EndAt', null=True, blank=True)
    status = models.IntegerField(db_column='Status', null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'promotion'


class Coupon(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)
    promotion = models.ForeignKey('payments.Promotion', db_column='PromotionID', on_delete=models.DO_NOTHING, related_name='coupons')
    code = models.CharField(db_column='Code', max_length=255, null=True, blank=True)
    discount_type = models.IntegerField(db_column='DiscountType', null=True, blank=True)
    value = models.DecimalField(db_column='Value', max_digits=19, decimal_places=0, null=True, blank=True)
    max_discount = models.DecimalField(db_column='MaxDiscount', max_digits=19, decimal_places=0, null=True, blank=True)
    min_order = models.DecimalField(db_column='MinOrder', max_digits=19, decimal_places=0, null=True, blank=True)
    start_at = models.IntegerField(db_column='StartAt', null=True, blank=True)
    end_at = models.IntegerField(db_column='EndAt', null=True, blank=True)
    usage_limit = models.IntegerField(db_column='UsageLimit')

    class Meta:
        managed = False
        db_table = 'coupon'


class DiscountRule(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)
    promotion = models.ForeignKey('payments.Promotion', db_column='PromotionID', on_delete=models.DO_NOTHING, related_name='discount_rules')
    condition_json = models.IntegerField(db_column='ConditionJson', null=True, blank=True)
    action_json = models.IntegerField(db_column='ActionJson', null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'discountrule'
