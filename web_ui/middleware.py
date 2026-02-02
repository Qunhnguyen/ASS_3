from django.utils.deprecation import MiddlewareMixin

from accounts.models import User
from store.services.accounts import get_user_roles


class CurrentUserMiddleware(MiddlewareMixin):
    def process_request(self, request):
        user_id = request.session.get('user_id')
        if not user_id:
            request.current_user = None
            request.current_role = None
            return
        user = User.objects.filter(id=user_id).first()
        request.current_user = user
        request.current_roles = get_user_roles(user) if user else set()
