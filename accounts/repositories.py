from accounts.models import Admin, User, AuthSession


def get_default_admin():
    admin = Admin.objects.first()
    if admin:
        return admin
    admin = Admin.objects.create(username='system', password_hash='', email='system@local', status=1)
    return admin


class UserRepository:
    def get_by_username(self, username):
        return User.objects.filter(username=username).first()

    def get_by_email(self, email):
        return User.objects.filter(email=email).first()

    def create_user(self, username, password_hash, email=None, phone=None):
        admin = get_default_admin()
        return User.objects.create(
            admin=admin,
            username=username,
            password_hash=password_hash,
            email=email,
            phone=phone,
            status=1,
        )

    def update_user(self, user, **kwargs):
        for key, value in kwargs.items():
            setattr(user, key, value)
        user.save(update_fields=list(kwargs.keys()))
        return user


class AuthSessionRepository:
    def create_session(self, user, refresh_token, expires_at):
        return AuthSession.objects.create(
            user=user,
            refresh_token=refresh_token,
            expires_at=expires_at,
            revoked_at=None,
        )

    def revoke_token(self, token, revoked_at):
        return AuthSession.objects.filter(refresh_token=token, revoked_at__isnull=True).update(revoked_at=revoked_at)
