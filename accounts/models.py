from django.db import models


class Admin(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)
    username = models.CharField(db_column='Username', max_length=255, null=True, blank=True)
    password_hash = models.CharField(db_column='PasswordHash', max_length=255, null=True, blank=True)
    email = models.CharField(db_column='Email', max_length=255, null=True, blank=True)
    status = models.IntegerField(db_column='Status', null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'admin'


class User(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)
    admin = models.ForeignKey('accounts.Admin', db_column='AdminID', on_delete=models.DO_NOTHING, related_name='users')
    username = models.CharField(db_column='Username', max_length=255, null=True, blank=True)
    password_hash = models.CharField(db_column='PasswordHash', max_length=255, null=True, blank=True)
    email = models.CharField(db_column='Email', max_length=255, null=True, blank=True)
    phone = models.CharField(db_column='Phone', max_length=255, null=True, blank=True)
    status = models.IntegerField(db_column='Status', null=True, blank=True)
    created_at = models.IntegerField(db_column='CreatedAt', null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'user'


class Address(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)
    user = models.ForeignKey('accounts.User', db_column='UserID', on_delete=models.DO_NOTHING, related_name='addresses')
    full_name = models.CharField(db_column='FullName', max_length=255, null=True, blank=True)
    phone = models.CharField(db_column='Phone', max_length=255, null=True, blank=True)
    line1 = models.CharField(db_column='Line1', max_length=255, null=True, blank=True)
    ward = models.CharField(db_column='Ward', max_length=255, null=True, blank=True)
    city = models.CharField(db_column='City', max_length=255, null=True, blank=True)
    country = models.CharField(db_column='Country', max_length=255, null=True, blank=True)
    zip = models.CharField(db_column='Zip', max_length=255, null=True, blank=True)
    is_default = models.BooleanField(db_column='IsDefault', default=False)

    class Meta:
        managed = False
        db_table = 'address'


class Role(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)
    name = models.CharField(db_column='Name', max_length=255, null=True, blank=True)
    description = models.CharField(db_column='Description', max_length=255, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'role'


class Permission(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)
    code = models.CharField(db_column='Code', max_length=255, null=True, blank=True)
    description = models.CharField(db_column='Description', max_length=255, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'permission'


class UserRole(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)
    user = models.ForeignKey('accounts.User', db_column='UserID', on_delete=models.DO_NOTHING, related_name='user_roles')
    role = models.ForeignKey('accounts.Role', db_column='RoleID', on_delete=models.DO_NOTHING, related_name='user_roles')
    assigned_at = models.IntegerField(db_column='AssignedAt', null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'userrole'


class AuthSession(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)
    user = models.ForeignKey('accounts.User', db_column='UserID', on_delete=models.DO_NOTHING, related_name='auth_sessions')
    refresh_token = models.CharField(db_column='RefreshToken', max_length=255, null=True, blank=True)
    expires_at = models.IntegerField(db_column='ExpiresAt', null=True, blank=True)
    revoked_at = models.IntegerField(db_column='RevokedAt', null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'authsession'


class PasswordResetToken(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)
    user = models.ForeignKey('accounts.User', db_column='UserID', on_delete=models.DO_NOTHING, related_name='password_reset_tokens')
    token = models.CharField(db_column='Token', max_length=255, null=True, blank=True)
    expires_at = models.IntegerField(db_column='ExpiresAt', null=True, blank=True)
    used = models.BooleanField(db_column='Used', default=False)

    class Meta:
        managed = False
        db_table = 'passwordresettoken'


class CustomerProfile(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)
    user = models.ForeignKey('accounts.User', db_column='UserID', on_delete=models.DO_NOTHING, related_name='customer_profiles')
    loyalty_points = models.IntegerField(db_column='LoyaltyPoints')

    class Meta:
        managed = False
        db_table = 'customerprofile'


class InventoryStaff(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)
    name = models.CharField(db_column='Name', max_length=255, null=True, blank=True)
    email = models.CharField(db_column='Email', max_length=255, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'inventorystaff'


class StaffProfile(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)
    inventory_staff = models.ForeignKey('accounts.InventoryStaff', db_column='InventoryStaffID', on_delete=models.DO_NOTHING, related_name='staff_profiles')
    user = models.ForeignKey('accounts.User', db_column='UserID', on_delete=models.DO_NOTHING, related_name='staff_profiles')
    name = models.CharField(db_column='Name', max_length=255, null=True, blank=True)
    email = models.CharField(db_column='Email', max_length=255, null=True, blank=True)
    staff_type = models.IntegerField(db_column='StaffType', null=True, blank=True)
    status = models.IntegerField(db_column='Status', null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'staffprofile'


class AuditLog(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)
    user = models.ForeignKey('accounts.User', db_column='UserID', on_delete=models.DO_NOTHING, related_name='audit_logs')
    action = models.CharField(db_column='Action', max_length=255, null=True, blank=True)
    entity_type = models.CharField(db_column='EntityType', max_length=255, null=True, blank=True)
    data_json = models.IntegerField(db_column='DataJson', null=True, blank=True)
    created_at = models.IntegerField(db_column='CreatedAt', null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'auditlog'


User.add_to_class(
    'roles',
    models.ManyToManyField('accounts.Role', through='accounts.UserRole', related_name='users')
)
