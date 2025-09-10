from rest_framework import generics, permissions
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth import get_user_model
from rest_framework.serializers import ModelSerializer, EmailField, CharField, ValidationError
from django.contrib.auth.tokens import default_token_generator
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes
from django.core.mail import send_mail
from rest_framework import serializers
from tasks.models import UserActivityLog
from tasks.signals import log_user_activity


User = get_user_model()


class RegisterSerializer(ModelSerializer):
    email = EmailField()
    password = CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = ("email", "password", "first_name", "last_name")

    def create(self, validated_data):
        password = validated_data.pop("password")
        if User.objects.filter(email__iexact=validated_data["email"]).exists():
            raise ValidationError({"email": "User with this email already exists."})
        user = User.objects.create_user(password=password, **validated_data)
        return user


class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = (permissions.AllowAny,)

    def create(self, request, *args, **kwargs):
        response = super().create(request, *args, **kwargs)
        
        # Log registration activity
        if response.status_code == 201:
            user = User.objects.get(email=request.data.get('email'))
            log_user_activity(
                user, 
                UserActivityLog.Action.USER_REGISTERED,
                "User registered successfully",
                request
            )
        
        return Response({"detail": "Registered successfully"}, status=status.HTTP_201_CREATED)


class PasswordResetRequestSerializer(serializers.Serializer):
    email = EmailField()


class PasswordResetConfirmSerializer(serializers.Serializer):
    uid = CharField()
    token = CharField()
    new_password = CharField(min_length=8)


class PasswordResetRequestView(generics.GenericAPIView):
    permission_classes = (permissions.AllowAny,)
    serializer_class = PasswordResetRequestSerializer

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data['email']
        try:
            user = User.objects.get(email__iexact=email)
        except User.DoesNotExist:
            return Response({"detail": "If the email exists, reset instructions were sent."})
        uid = urlsafe_base64_encode(force_bytes(user.pk))
        token = default_token_generator.make_token(user)
        reset_link = f"/reset-password?uid={uid}&token={token}"
        send_mail(
            subject="Password reset",
            message=f"Open the link to reset password: {reset_link}",
            from_email=None,
            recipient_list=[email],
        )
        return Response({"detail": "If the email exists, reset instructions were sent."})


class PasswordResetConfirmView(generics.GenericAPIView):
    permission_classes = (permissions.AllowAny,)
    serializer_class = PasswordResetConfirmSerializer

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        uid = serializer.validated_data['uid']
        token = serializer.validated_data['token']
        new_password = serializer.validated_data['new_password']
        try:
            uid_int = int(urlsafe_base64_decode(uid))
            user = User.objects.get(pk=uid_int)
        except Exception:
            return Response({"detail": "Invalid link."}, status=400)
        if not default_token_generator.check_token(user, token):
            return Response({"detail": "Invalid or expired token."}, status=400)
        user.set_password(new_password)
        user.save(update_fields=['password'])
        
        # Log password reset activity
        log_user_activity(
            user, 
            UserActivityLog.Action.PASSWORD_RESET,
            "Password reset successfully",
            request
        )
        
        return Response({"detail": "Password has been reset."})

# Create your views here.
