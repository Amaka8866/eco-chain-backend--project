# import uuid
# import random
# from django.utils import timezone
# from django.db import models
# from datetime import timedelta
# from django.contrib.auth.models import AbstractBaseUser, BaseUserManager


# class UserManager(BaseUserManager):
#     def create_user(self, email, password=None, name=None, **extra_fields):
#         if not email:
#             raise ValueError("Email is required")

#         email = self.normalize_email(email)
#         user = self.model(email=email, name=name, **extra_fields)
#         user.set_password(password)
#         user.save()
#         return user


# class User(AbstractBaseUser):
#     class Status(models.TextChoices):
#         UNVERIFIED = 'UNVERIFIED'
#         ACTIVE = 'ACTIVE'
#         SUSPENDED = 'SUSPENDED'

#     id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
#     name = models.CharField(max_length=100)
#     email = models.EmailField(unique=True)
#     location = models.CharField(max_length=255, blank=True)
#     status = models.CharField(
#         max_length=20,
#         choices=Status.choices,
#         default=Status.UNVERIFIED
#     )
#     created_at = models.DateTimeField(auto_now_add=True)

#     USERNAME_FIELD = 'email'
#     REQUIRED_FIELDS = ['name']

#     objects = UserManager()

# class OTPVerification(models.Model):
#     id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
#     user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='otps')
#     otp_code = models.CharField(max_length=6)
#     expires_at = models.DateTimeField()
#     used = models.BooleanField(default=False)

#     def save(self, *args, **kwargs):
#         if not self.otp_code:
#             self.otp_code = str(random.randint(100000, 999999))
#             self.expires_at = timezone.now() + timedelta(minutes=15)
#         super().save(*args, **kwargs)

#     def is_valid(self):
#         return not self.used and timezone.now() < self.expires_at

import uuid
import random
from django.utils import timezone
from django.db import models
from datetime import timedelta
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager


class UserManager(BaseUserManager):
    def create_user(self, email, password=None, name=None, **extra_fields):
        if not email:
            raise ValueError("Email is required")

        email = self.normalize_email(email)
        user = self.model(email=email, name=name, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, name=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        return self.create_user(email, password, name, **extra_fields)


class User(AbstractBaseUser):
    class Status(models.TextChoices):
        UNVERIFIED = 'UNVERIFIED'
        ACTIVE = 'ACTIVE'
        SUSPENDED = 'SUSPENDED'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    location = models.CharField(max_length=255, blank=True)

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.UNVERIFIED
    )

    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['name']

    objects = UserManager()

    def __str__(self):
        return self.email


class OTPVerification(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='otps')
    otp_code = models.CharField(max_length=6)
    expires_at = models.DateTimeField()
    used = models.BooleanField(default=False)

    def save(self, *args, **kwargs):
        if not self.otp_code:
            self.otp_code = str(random.randint(100000, 999999))
            self.expires_at = timezone.now() + timedelta(minutes=15)
        super().save(*args, **kwargs)

    def is_valid(self):
        return not self.used and timezone.now() < self.expires_at