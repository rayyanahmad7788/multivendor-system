from django.shortcuts import render
from .models import *
from .serializers import *
from rest_framework .response import Response
from rest_framework import status
from rest_framework.decorators import api_view , permission_classes
from django.contrib.auth import authenticate, login
from rest_framework.permissions import  AllowAny , IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken
from .permissions import IsAdmin
# Create your views here.

@api_view(['POST'])
@permission_classes([AllowAny])
def RegisterationView(request):
    if request.method=='POST':
        serializer=RegisterSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data , status=status.HTTP_201_CREATED)
        return Response(serializer.errors , status=status.HTTP_400_BAD_REQUEST)
    
@api_view(['POST'])
@permission_classes([AllowAny])
def LoginView(request):
    if request.method == 'POST':
        ser = loginSerializer(data=request.data)
        if ser.is_valid():
            uemail = ser.validated_data['email']
            upassword = ser.validated_data['password']
            user = authenticate(request, username=uemail, password=upassword)
            if user is not None:
                login(request, user)
                refresh = RefreshToken.for_user(user)
                return Response({
                    'refresh': str(refresh),
                    'access': str(refresh.access_token),

                }, status=200 )
        return Response(ser .errors , status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def LogOutView(request):
    try: 
        refresh_token = request.data.get('refresh')
        token = RefreshToken(refresh_token)
        token.blacklist()
        return Response(
            {"message": "Logout successful."},
            status=status.HTTP_205_RESET_CONTENT
        )
    except:
        return Response(
            {"error": "Invalid refresh token."},
            status=status.HTTP_400_BAD_REQUEST
        )

@api_view(['GET'])
def allUserProfile(Request):
    customeruser = CustomerUserModel.objects.all()
    serializer = RegisterSerializer(customeruser, many=True)
    return Response(serializer.data, status=status.HTTP_200_ok)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def GetProfileView(request, id):
    try:
        userofid = CustomerUserModel.objects.get(id=id)
    except CustomerUserModel.DoesNotExist:
        return Response({
            "message": "object does not access on this uuid"
        }, status=status.HTTP_4OO_BAD_REQUEST)
        if request.user != userofid:
            return Response({"message":"permission denied"}, status=status.HTTP_403_FORBIDDEN)
            serializer = RegisterSerializer(userofid)
            return Response(serializer.data, status=status.HTTP_200_OK)

@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def UpdateProfileView(request, id):
    try:
        userofid = CustomerUserModel.objects.get(id=id)
    except CustomerUserModel.DoesNotExist:
        return Response({
            "message": "object does not access on this uuid"
        }, status=status.HTTP_400_BAD_REQUEST) 
        if request.user != userofid:
            return Response({"message":"permission denied"}, status=403)   
            serializer = UpdateProfileSerializer(userofid, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data, status=status.HTTP_200_OK)
                return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


