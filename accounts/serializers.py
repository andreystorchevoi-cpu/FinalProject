
from rest_framework import serializers

from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import get_user_model

from .models import Profile

User = get_user_model()

class UserRegistrationSerializer(serializers.ModelSerializer):

    name = serializers.CharField(max_length=150)
    email = serializers.EmailField(required=True)
    password = serializers.CharField(write_only=True)

    role = serializers.ChoiceField(
        choices=Profile.Role.choices,
        default=Profile.Role.TENANT
    )

    class Meta:
        model = User
        fields = ['name', 'email', 'password', 'role']

    def validate_email(self, value):
        value = value.strip().lower()

        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError(
                'This email is already registered.'
            )

        return value

    def create(self, validated_data):
        name = validated_data.pop('name')
        password = validated_data.pop('password')
        role = validated_data.pop('role')

        user = User.objects.create_user(
            username=validated_data['email'],
            email=validated_data['email'],
            first_name=name,
            password=password
        )

        profile = Profile.get_for_user(user)
        profile.role = role
        profile.save()

        return user


class EmailTokenObtainPairSerializer(TokenObtainPairSerializer):

    username_field = 'email'

    def validate(self, attrs):
        from django.contrib.auth import authenticate

        email = attrs['email']
        password = attrs['password']

        user = authenticate(
            username=email,
            password=password
        )

        if user is None:
            raise serializers.ValidationError(
                'Invalid email or password.'
            )

        refresh = RefreshToken.for_user(user)

        return {
            'refresh': str(refresh),
            'access': str(refresh.access_token)
        }

