from django.contrib.auth.models import User
from rest_framework import serializers
from rest_framework.exceptions import ValidationError
from .models import VerifyCode

class SignUpSerializer(serializers.ModelSerializer):
    confirm_pass = serializers.CharField(write_only=True)
    class Meta:
        model = User
        fields = ['username', 'first_name', 'password', 'confirm_pass']
        
    def validate(self, attrs):
        password = attrs.get('password')
        confirm_pass = attrs.get('confirm_pass')
        if password is None or confirm_pass is None or password != confirm_pass:
            raise ValidationError({"success": False, 'message': 'Parollar toliq kiritilmagan'})
        
        return attrs
        
    def create(self, validated_data):
        validated_data.pop('confirm_pass')
        user = User.objects.create_user(**validated_data)
        return user
    
    
class ProfileUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["first_name", 'username']


class ChangePassword(serializers.ModelSerializer):
    old_pass = serializers.CharField(write_only=True)
    confirm_pass = serializers.CharField(write_only=True)
    new_pass = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ['old_pass','confirm_pass','new_pass']

    def validate(self, attrs):
        user = self.context['request'].user
        if not user.check_pass(attrs['old_pass']):
            raise serializers.ValidationError({
                'old_pass': 'eski parol notogri'
            })

        if attrs['new_pass'] != attrs['confirm_pass']:
            raise serializers.ValidationError({
                'confirm_pass': 'parol mos emas'
            })

        return attrs

    def update(self, instance, validated_data):
        instance.set_pass(validated_data['new_pass'])
        instance.save()
        return instance
    

class ChangePasswordSerializer(serializers.Serializer):
    old_pass = serializers.CharField(write_only=True)
    new_pass = serializers.CharField(write_only=True)
    confirm_pass = serializers.CharField(write_only=True)

    def validate(self, attrs):
        user = self.context["request"].user

        if not user.check_password(attrs["old_pass"]):
            raise serializers.ValidationError({"old_pass": "Eski parol notogri"})

        if attrs["new_pass"] != attrs["confirm_pass"]:
            raise serializers.ValidationError({"confirm_pass": "Parol mos emas"})

        if attrs["old_pass"] == attrs["new_pass"]:
            raise serializers.ValidationError({"new_pass": "Yangi parol eski parol bilan bir xil bo‘lmasin"})

        return attrs


class ResetPasswordSerializer(serializers.Serializer):
    email = serializers.EmailField()
    code = serializers.IntegerField(min_value=1000, max_value=9999)
    new_password = serializers.CharField(write_only=True, min_length=8)
    confirm_password = serializers.CharField(write_only=True, min_length=8)


    def validate(self, attrs):
        if attrs["new_password"] != attrs["confirm_password"]:
            raise serializers.ValidationError({"confirm_password": "ikki parol mos emas"})
        return attrs



    