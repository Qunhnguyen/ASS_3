import time
from rest_framework import permissions, status, views
from rest_framework.response import Response

from accounts.serializers import RegisterSerializer, LoginSerializer, UserSerializer, UpdateProfileSerializer
from accounts.services import UserService


class RegisterView(views.APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        service = UserService()
        try:
            user = service.register(**serializer.validated_data)
        except ValueError as exc:
            return Response({'detail': str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(UserSerializer(user).data, status=status.HTTP_201_CREATED)


class LoginView(views.APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        service = UserService()
        try:
            session = service.login(**serializer.validated_data)
        except ValueError as exc:
            return Response({'detail': str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        return Response({'token': session.refresh_token, 'expires_at': session.expires_at}, status=status.HTTP_200_OK)


class LogoutView(views.APIView):
    def post(self, request):
        header = request.headers.get('Authorization') or ''
        token = header.replace('Bearer', '').strip()
        if not token:
            return Response({'detail': 'Missing token'}, status=status.HTTP_400_BAD_REQUEST)
        service = UserService()
        service.sessions.revoke_token(token, int(time.time()))
        return Response(status=status.HTTP_204_NO_CONTENT)


class MeView(views.APIView):
    def get(self, request):
        return Response(UserSerializer(request.user).data)

    def patch(self, request):
        serializer = UpdateProfileSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        service = UserService()
        user = service.updateProfile(request.user, **serializer.validated_data)
        return Response(UserSerializer(user).data)
