import time
from rest_framework.authentication import BaseAuthentication
from rest_framework import exceptions

from accounts.models import AuthSession, User


class AuthSessionAuthentication(BaseAuthentication):
    keyword = 'Bearer'

    def authenticate(self, request):
        header = request.headers.get('Authorization') or ''
        if not header.startswith(self.keyword + ' '):
            return None
        token = header[len(self.keyword) + 1:].strip()
        if not token:
            return None
        session = AuthSession.objects.filter(refresh_token=token, revoked_at__isnull=True).first()
        if not session:
            raise exceptions.AuthenticationFailed('Invalid or expired token')
        if session.expires_at is not None and session.expires_at < int(time.time()):
            raise exceptions.AuthenticationFailed('Token expired')
        user = User.objects.filter(id=session.user_id).first()
        if not user:
            raise exceptions.AuthenticationFailed('User not found')
        return (user, None)
