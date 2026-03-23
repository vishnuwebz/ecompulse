from django.contrib.auth.models import AbstractUser
from django.db import models
from django.core.exceptions import ValidationError


class User(AbstractUser):
    """Custom User Model with additional fields"""
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=15, blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    city = models.CharField(max_length=100, blank=True, null=True)
    country = models.CharField(max_length=100, blank=True, null=True)
    profile_picture = models.ImageField(upload_to='profiles/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']

    def clean(self):
        super().clean()
        # Ensure email is not empty
        if not self.email or self.email.strip() == '':
            raise ValidationError({'email': 'Email cannot be empty'})

    def save(self, *args, **kwargs):
        # Ensure email is not empty before saving
        if not self.email or self.email.strip() == '':
            raise ValueError("Email cannot be empty")

        # Ensure username is not empty
        if not self.username or self.username.strip() == '':
            self.username = self.email.split('@')[0]

        # Clean email
        self.email = self.email.lower().strip()

        super().save(*args, **kwargs)

    def __str__(self):
        return self.email