from django.contrib.auth.models import User
from rest_framework import serializers
from rest_framework.exceptions import ValidationError


class RegisterValidator(serializers.Serializer):
    username = serializers.CharField(max_length=150)
    password = serializers.CharField(min_length=6)

    def validate_username(self, username):
        if User.objects.filter(username=username).exists():
            raise ValidationError('Пользователь с таким именем уже существует')
        return username


class AuthorizationValidator(serializers.Serializer):
    username = serializers.CharField(max_length=150)
    password = serializers.CharField()
