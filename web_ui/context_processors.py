from store.services.accounts import ROLE_ADMIN, ROLE_CUSTOMER, ROLE_INVENTORY


def auth_context(request):
    return {
        'current_user': getattr(request, 'current_user', None),
        'current_roles': getattr(request, 'current_roles', set()),
        'ROLE_ADMIN': ROLE_ADMIN,
        'ROLE_CUSTOMER': ROLE_CUSTOMER,
        'ROLE_INVENTORY': ROLE_INVENTORY,
    }
