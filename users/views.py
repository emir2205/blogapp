from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from drf_yasg.utils import swagger_auto_schema
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.response import Response
from rest_framework.views import APIView

from .serializers import AuthorizationValidator, RegisterValidator


class RegistrationAPIView(APIView):
    @swagger_auto_schema(request_body=RegisterValidator)
    def post(self, request):
        serializer = RegisterValidator(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = User.objects.create_user(
            username=serializer.validated_data.get('username'),
            password=serializer.validated_data.get('password'),
        )
        return Response(
            status=status.HTTP_201_CREATED,
            data={'user_id': user.id},
        )


class AuthorizationAPIView(APIView):
    @swagger_auto_schema(request_body=AuthorizationValidator)
    def post(self, request):
        serializer = AuthorizationValidator(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = authenticate(
            username=serializer.validated_data.get('username'),
            password=serializer.validated_data.get('password'),
        )
        if user is None:
            return Response(status=status.HTTP_401_UNAUTHORIZED)

        token, _ = Token.objects.get_or_create(user=user)
        return Response(status=status.HTTP_200_OK, data={'key': token.key})
