from rest_framework.authtoken.views import ObtainAuthToken
from rest_framework.exceptions import ValidationError
from rest_framework.generics import CreateAPIView, GenericAPIView
from rest_framework.response import Response
from rest_framework.throttling import AnonRateThrottle

from .models import Confirmation
from .serializers import ConfirmationSerializer, RegistrationSerializer


class RegistrationView(CreateAPIView):
    authentication_classes = []
    throttle_classes = [AnonRateThrottle]
    serializer_class = RegistrationSerializer


class LoginView(ObtainAuthToken):
    authentication_classes = []
    throttle_classes = [AnonRateThrottle]


class ConfirmationView(GenericAPIView):
    authentication_classes = []
    throttle_classes = [AnonRateThrottle]
    serializer_class = ConfirmationSerializer

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        if not Confirmation.activate(**serializer.validated_data):
            raise ValidationError({"code": "Код недействителен."})
        return Response({"is_active": True})
