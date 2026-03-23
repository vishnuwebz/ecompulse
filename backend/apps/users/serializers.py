from rest_framework import serializers
from dj_rest_auth.registration.serializers import RegisterSerializer
from django.contrib.auth import get_user_model
from allauth.account.adapter import get_adapter
from allauth.account.utils import setup_user_email
from django.core.exceptions import ValidationError

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    """Basic User Serializer"""

    class Meta:
        model = User
        fields = ['id', 'email', 'username', 'first_name', 'last_name',
                  'phone', 'address', 'city', 'country', 'profile_picture']
        read_only_fields = ['id', 'email']


class CustomRegisterSerializer(RegisterSerializer):
    """Custom Registration Serializer with additional fields and validation"""
    first_name = serializers.CharField(required=False, allow_blank=True, max_length=30)
    last_name = serializers.CharField(required=False, allow_blank=True, max_length=30)
    phone = serializers.CharField(required=False, allow_blank=True, max_length=15)

    # Override to add custom validation
    def validate_email(self, email):
        """Ensure email is not empty and is unique"""
        if not email or email.strip() == '':
            raise serializers.ValidationError("Email is required")

        # Check if email already exists
        if User.objects.filter(email=email).exists():
            raise serializers.ValidationError("A user with that email already exists")

        return email.lower()

    def validate_username(self, username):
        """Ensure username is not empty"""
        if not username or username.strip() == '':
            raise serializers.ValidationError("Username is required")
        return username

    def validate_password1(self, password):
        """Ensure password is valid"""
        if not password or password.strip() == '':
            raise serializers.ValidationError("Password is required")
        if len(password) < 8:
            raise serializers.ValidationError("Password must be at least 8 characters")
        return password

    def get_cleaned_data(self):
        data = super().get_cleaned_data()
        data['first_name'] = self.validated_data.get('first_name', '')
        data['last_name'] = self.validated_data.get('last_name', '')
        data['phone'] = self.validated_data.get('phone', '')

        # Ensure email is set
        email = self.validated_data.get('email', '')
        if email and email.strip() != '':
            data['email'] = email.lower()
        else:
            raise ValidationError("Email is required")

        # Ensure username is set
        username = self.validated_data.get('username', '')
        if not username or username.strip() == '':
            username = email.split('@')[0] if email else 'user'
            data['username'] = username

        return data

    def save(self, request):
        adapter = get_adapter()
        user = adapter.new_user(request)
        self.cleaned_data = self.get_cleaned_data()

        # Set all fields
        user.username = self.cleaned_data.get('username')
        user.email = self.cleaned_data.get('email')
        user.first_name = self.cleaned_data.get('first_name')
        user.last_name = self.cleaned_data.get('last_name')
        user.phone = self.cleaned_data.get('phone')

        # Save user
        user.save()

        # Setup email
        setup_user_email(request, user, [])

        return user


class UserDetailSerializer(serializers.ModelSerializer):
    """Detailed User Serializer for profile view"""
    full_name = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ['id', 'email', 'username', 'first_name', 'last_name', 'full_name',
                  'phone', 'address', 'city', 'country', 'profile_picture',
                  'date_joined', 'last_login']
        read_only_fields = ['id', 'email', 'date_joined', 'last_login']

    def get_full_name(self, obj):
        return f"{obj.first_name} {obj.last_name}".strip() or obj.username