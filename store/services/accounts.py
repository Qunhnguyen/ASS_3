import time
from django.contrib.auth.hashers import check_password, make_password

from accounts.models import User, Role, UserRole, Admin


ROLE_CUSTOMER = 'CUSTOMER'
ROLE_ADMIN = 'ADMIN'
ROLE_INVENTORY = 'INVENTORY_STAFF'


def get_user_roles(user):
    roles = set()
    for user_role in UserRole.objects.filter(user=user).select_related('role'):
        if not user_role.role:
            continue
        name = (user_role.role.name or '').upper()
        if name in {ROLE_ADMIN, ROLE_INVENTORY, ROLE_CUSTOMER}:
            roles.add(name)
    if not roles:
        roles.add(ROLE_CUSTOMER)
    return roles


def authenticate_user(username, password):
    user = User.objects.filter(username=username).first()
    if not user:
        return None
    if not check_password(password, user.password_hash or ''):
        return None
    return user


def create_user(username, password, email=None, phone=None):
    password_hash = make_password(password)
    admin = Admin.objects.first()
    if not admin:
        admin = Admin.objects.create(username='system', password_hash='', email='system@local', status=1)
    user = User.objects.create(
        admin=admin,
        username=username,
        password_hash=password_hash,
        email=email,
        phone=phone,
        status=1,
        created_at=int(time.time()),
    )
    customer_role = Role.objects.filter(name__iexact=ROLE_CUSTOMER).first()
    if customer_role:
        UserRole.objects.create(user=user, role=customer_role, assigned_at=int(time.time()))
    return user
