from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth import authenticate

from .serializers import SignUpSerializer
from .models import User, OTPVerification
from .services import send_otp_email

from rest_framework_simplejwt.tokens import RefreshToken


class SignUpView(APIView):
    permission_classes = []

    def post(self, request):
        serializer = SignUpSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = serializer.save()
        send_otp_email(user)

        return Response(
            {"detail": "Account created. Check your email for OTP."},
            status=status.HTTP_201_CREATED
        )


class VerifyOTPView(APIView):
    permission_classes = []

    def post(self, request):
        email = request.data.get('email')
        otp_code = request.data.get('otp')

        try:
            user = User.objects.get(email=email)
            otp = user.otps.filter(otp_code=otp_code, used=False).latest('expires_at')
        except:
            return Response({"detail": "Invalid OTP"}, status=400)

        if not otp.is_valid():
            return Response({"detail": "OTP expired"}, status=410)

        otp.used = True
        otp.save()

        user.status = User.Status.ACTIVE
        user.save()

        refresh = RefreshToken.for_user(user)

        return Response({
            "access": str(refresh.access_token),
            "refresh": str(refresh),
        })


class LoginView(APIView):
    permission_classes = []

    def post(self, request):
        email = request.data.get('email')
        password = request.data.get('password')

        user = authenticate(request, username=email, password=password)

        if user is None:
            return Response({"detail": "Invalid credentials"}, status=401)

        if user.status != User.Status.ACTIVE:
            return Response({"detail": "Account not verified"}, status=403)

        refresh = RefreshToken.for_user(user)

        return Response({
            "access": str(refresh.access_token),
            "refresh": str(refresh),
            "user": {
                "id": str(user.id),
                "name": user.name,
                "email": user.email
            }
        })

# Create your views here.
