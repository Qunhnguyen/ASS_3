import time
import uuid
from django.contrib.auth.hashers import make_password, check_password

from accounts.repositories import UserRepository, AuthSessionRepository


class UserService:
    def __init__(self):
        self.users = UserRepository()
        self.sessions = AuthSessionRepository()

    def register(self, username, password, email=None, phone=None):
        if self.users.get_by_username(username):
            raise ValueError('Username already exists')
        if email and self.users.get_by_email(email):
            raise ValueError('Email already exists')
        password_hash = make_password(password)
        user = self.users.create_user(username=username, password_hash=password_hash, email=email, phone=phone)
        return user

    def login(self, username, password):
        user = self.users.get_by_username(username)
        if not user or not check_password(password, user.password_hash or ''):
            raise ValueError('Invalid credentials')
        token = uuid.uuid4().hex
        expires_at = int(time.time()) + 7 * 24 * 3600
        session = self.sessions.create_session(user=user, refresh_token=token, expires_at=expires_at)
        return session

    def updateProfile(self, user, **kwargs):
        allowed = {k: v for k, v in kwargs.items() if k in {'email', 'phone', 'username'}}
        if not allowed:
            return user
        return self.users.update_user(user, **allowed)
