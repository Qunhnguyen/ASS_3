from django.db import models


class Cart(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)
    user = models.ForeignKey('accounts.User', db_column='UserID', on_delete=models.DO_NOTHING, related_name='carts')
    total_price = models.DecimalField(db_column='TotalPrice', max_digits=19, decimal_places=0, null=True, blank=True)
    updated_at = models.IntegerField(db_column='UpdatedAt', null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'cart'


class CartItem(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)
    book_edition = models.ForeignKey('catalog.BookEdition', db_column='BookEditionID', on_delete=models.DO_NOTHING, related_name='cart_items')
    book = models.ForeignKey('catalog.Book', db_column='BookID', on_delete=models.DO_NOTHING, related_name='cart_items')
    cart = models.ForeignKey('cart.Cart', db_column='CartID', on_delete=models.DO_NOTHING, related_name='items')
    quantity = models.IntegerField(db_column='Quantity')
    unit_price = models.DecimalField(db_column='UnitPrice', max_digits=19, decimal_places=0, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'cartitem'


class Wishlist(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)
    user = models.ForeignKey('accounts.User', db_column='UserID', on_delete=models.DO_NOTHING, related_name='wishlists')
    created_at = models.IntegerField(db_column='CreatedAt', null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'wishlist'


class WishlistItem(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)
    wishlist = models.ForeignKey('cart.Wishlist', db_column='WishlistID', on_delete=models.DO_NOTHING, related_name='items')
    added_at = models.IntegerField(db_column='AddedAt', null=True, blank=True)
    book = models.ForeignKey('catalog.Book', db_column='BookID', on_delete=models.DO_NOTHING, related_name='wishlist_items')

    class Meta:
        managed = False
        db_table = 'wishlistitem'
