from django.template.context_processors import request
from django.utils import timezone

from .serializers import SignUpSerializer, ProfileUpdateSerializer, ChangePasswordSerializer ,ResetPasswordSerializer
from django.contrib.auth.models import User
from rest_framework.views import APIView
from rest_framework import status
from rest_framework.response import Response
from django.contrib.auth import authenticate
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.exceptions import ValidationError
from rest_framework import permissions
from .utility import send_simple_email , check_email
from .models import VerifyCode
import random
from conf.settings import EXPIRATION_TIME_EMAIL
from datetime import timedelta

# Create your views here.

class SignUpView(APIView):
    serializer_class = SignUpSerializer
    queryset = User
    
    def post(self, request):
        serializer = self.serializer_class(data = request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        
        data = {
            'status': status.HTTP_201_CREATED,
            'username': serializer.data['username'],
            'message': 'Akkount yaratildi'
        }
        return Response(data=data)

        
class LoginView(APIView):
    def post(self, request):
        username = self.request.data.get('username')
        password = self.request.data.get('password')
        
        user = User.objects.filter(username=username).first()
        if user is None:
            raise ValidationError({"status": status.HTTP_400_BAD_REQUEST, 'message': 'Bizda bunaqa user mavjud emas'})
        user = user.check_password(password)
        if not user:
            raise ValidationError({"status": status.HTTP_400_BAD_REQUEST, 'message': 'PArolingiz xato'})
        
        user = authenticate(username=username, password=password)
        
        if user is None:
            raise ValidationError({"status": status.HTTP_400_BAD_REQUEST, 'message': 'Bizda bunaqa user mavjud emas'})
        
        refresh = RefreshToken.for_user(user)
        
        data = {
            'status': status.HTTP_200_OK,
            'refresh': str(refresh),
            'access': str(refresh.access_token),
            'message': 'Siz tizimga kirdingiz'
        }
        
        return Response(data=data)
        
        
class LogoutView(APIView):
    permission_classes = [permissions.IsAuthenticated, ]
    def post(self, request):
        refresh = self.request.data.get('refresh_token')
        refresh = RefreshToken(refresh)
        refresh.blacklist()
        data = {
            'success': True,
            'message': 'Siz tizimdan chiqdingiz'
        }
        return Response(data)
        


class ProfileView(APIView):
    permission_classes = [permissions.IsAuthenticated, ]

    def get(self, request):
        user = self.request.user
        
        data = {
            'status': status.HTTP_200_OK,
            'username': user.username,
            'first_name': user.first_name
        }
        return Response(data)
    
    
class ProfileUpdateView(APIView):
    permission_classes = [permissions.IsAuthenticated, ]

    def post(self, request):
        serializer = ProfileUpdateSerializer(instance=request.user, data=request.data, partial=True)
        if serializer.is_valid():
            user = serializer.save()
            
            data = {
                'status': status.HTTP_200_OK,
                'username': user.username,
                'first_name': user.first_name,
                'message': 'Malumotlar yangilandi'
            }
            return Response(data)
        data = {
            'status': status.HTTP_400_BAD_REQUEST,
            'message': 'ERROR'
        }
        return Response(data)


class ChangePasswordView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = ChangePasswordSerializer(
            data=request.data,
            context={"request": request}
        )
        serializer.is_valid(raise_exception=True)

        request.user.set_password(serializer.validated_data["new_pass"])
        request.user.save()

        return Response(
            {"message": "Parol yangilandi"},
            status=status.HTTP_200_OK
        )


class Test(APIView):
    permission_classes = [permissions.AllowAny,]
    def post(self,request):
        email = self.request.data.get('user_email')
        email = check_email(email)
        if email:
            user = User.objects.filter(email=email).first()
            if user is None:
                return Response({'massage':"bu email bizda yoq"})
            code = random.randint(1000,9999)
            send_simple_email(email, code)
            VerifyCode.objects.create(
                user=user,
                code=code
            )
            data = {
                'status':status.HTTP_200_OK,
                'massage':'kodingiz yuborild'
            }
            return Response(data)
        data = {
            'status': status.HTTP_400_BAD_REQUEST,
            'massage': 'Xatolik'
        }
        return Response(data)



class ResetCode(APIView):
    permission_classes = [permissions.AllowAny,]

    def post(self,request):
        serializer  = ResetPasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)


        user_code = serializer.validated_data['code']
        new_password = serializer.validated_data['new_password']
        email = serializer.validated_data['email']
        user = User.objects.filter(email=email).first()
        if user is None:
            return Response({'massage':'bulaqa emila yoq'})

        code = VerifyCode.objects.filter(user=user,is_active=False).order_by('-id').first()

        if code.expiration_time < timezone.now():
            return Response({"massage":"cod muddati tugagn"})

        if int(user_code) != int(code.code):
            return Response({"massage": "cod hato"})

        user.set_password(new_password)
        user.save()

        code.is_active = True
        code.save(update_fields=['is_active'])
        data = {
            "success": True, "message": "Parol yangilandi",
            'status': status.HTTP_200_OK

        }
        return Response(data)