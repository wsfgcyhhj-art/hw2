from rest_framework import status
from rest_framework.authtoken.views import ObtainAuthToken
from rest_framework.decorators import api_view, authentication_classes, throttle_classes
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.throttling import AnonRateThrottle

from .models import Confirmation
from .serializers import ConfirmationSerializer, RegistrationSerializer


@api_view(["POST"])
@authentication_classes([])
@throttle_classes([AnonRateThrottle])
def register(request):
    serializer = RegistrationSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    serializer.save()
    return Response(serializer.data, status=status.HTTP_201_CREATED)


class LoginView(ObtainAuthToken):
    authentication_classes = []
    throttle_classes = [AnonRateThrottle]


@api_view(["POST"])
@authentication_classes([])
@throttle_classes([AnonRateThrottle])
def confirm(request):
    serializer = ConfirmationSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    if not Confirmation.activate(**serializer.validated_data):
        raise ValidationError({"code": "Код недействителен."})
    return Response({"is_active": True})
