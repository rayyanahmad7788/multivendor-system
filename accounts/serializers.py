from rest_framework import serializers
from .models import CustomerUserModel

class RegisterSerializer(serializers.ModelSerializer):
    password2 = serializers.CharField(write_only=True)

    class Meta:
        model = CustomerUserModel
        fields = ['id', 'email',  'password', 'password2', 'phone_number',  'full_name', 'role', 'profile_image', 'address']
        read_only_fields = ['id']
        extra_kwargs = {
            'password': {'write_only': True},
        }

    def validate(self, attrs):
        if attrs[password] != attrs[password2]:
            raise serializers.ValidationError("password do not match")
            return attrs
    
    def create(self, validated_data):
        validated_data.pop('password2')
        password = validated_data.pop('password')
        user = CustomerUserModel.objects.create( **validated_data)
        user.set_password(password)
        user.save
        return user

class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

class UpdateProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomerUserModel
        fields = ['phone_number', 'full_name', 'profile_image', 'address']
