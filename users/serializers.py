from datetime import timedelta
from secrets import randbelow

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.hashers import make_password
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from django.core.mail import send_mail
from django.db import IntegrityError, transaction
from django.utils import timezone
from rest_framework import serializers
from rest_framework.exceptions import APIException

from .models import Confirmation

User = get_user_model()


class RegistrationSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(max_length=254)
    password = serializers.CharField(
        write_only=True,
        max_length=128,
        trim_whitespace=False,
        style={"input_type": "password"},
    )

    class Meta:
        model = User
        fields = ("id", "username", "email", "password", "is_active")
        read_only_fields = ("is_active",)

    def validate(self, attrs):
        user = User(username=attrs["username"], email=attrs["email"])
        try:
            validate_password(attrs["password"], user=user)
        except DjangoValidationError as error:
            raise serializers.ValidationError({"password": error.messages}) from error
        return attrs

    def create(self, validated_data):
        code = f"{randbelow(1_000_000):06d}"
        try:
            with transaction.atomic():
                user = User.objects.create_user(is_active=False, **validated_data)
                Confirmation.objects.create(
                    user=user,
                    code_hash=make_password(code),
                    expires_at=timezone.now()
                    + timedelta(minutes=settings.CONFIRMATION_TTL_MINUTES),
                    attempts_remaining=settings.CONFIRMATION_MAX_ATTEMPTS,
                )
                send_mail("Код подтверждения", code, None, [user.email])
        except IntegrityError:
            if User.objects.filter(username=validated_data["username"]).exists():
                raise serializers.ValidationError(
                    {"username": "Это имя пользователя уже занято."}
                ) from None
            raise
        except OSError as error:
            raise APIException(
                "Не удалось сохранить письмо с кодом подтверждения."
            ) from error
        return user


class ConfirmationSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=150)
    code = serializers.RegexField(r"\A[0-9]{6}\Z", trim_whitespace=False)
