from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.hashers import check_password
from django.db import models, transaction
from django.db.models import F
from django.db.models.functions import Now


class Confirmation(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="confirmation"
    )
    code_hash = models.CharField(max_length=128)
    expires_at = models.DateTimeField()
    attempts_remaining = models.PositiveSmallIntegerField()

    @classmethod
    def activate(cls, username, code):
        available = cls.objects.filter(
            user__username=username,
            user__is_active=False,
            expires_at__gt=Now(),
            attempts_remaining__gt=0,
        )
        confirmation = available.first()
        if confirmation is None:
            return False

        available = available.filter(pk=confirmation.pk)
        if not check_password(code, confirmation.code_hash):
            available.update(attempts_remaining=F("attempts_remaining") - 1)
            return False

        with transaction.atomic():
            if not available.update(attempts_remaining=0):
                return False
            get_user_model().objects.filter(pk=confirmation.user_id).update(
                is_active=True
            )
            confirmation.delete()
        return True
