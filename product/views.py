from django.shortcuts import render
from . models import *
from .serializers  import *
from  rest_framework.viewsets import ModelViewSet
from rest_framework.response import Response
from rest_framework import status
from accounts.permissions import IsAdmin
from  rest_framework.permissions import AllowAny
from product.permissions import VendorOwnProduct, AdminandVendorWithProfile
from rest_framework.decorators import action
from rest_framework .exceptions import ValidationError

# Create your views here.
class CategoryViewSet(ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsAdmin]

    def get_permissions(self):
        if self.action == 'list':
            return [AllowAny()]
            return super().get_permissions()

class ProductViewSet(ModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    permission_classes = [VendorOwnProduct]

    def perform_create(self, serializer):
        user = self.request.user
        serializer.save(
            shop=user.vendor_profile.shop
        )
    def get_permissions(self):
        if self.action == "create":
            return [AdminandVendorWithProfile()]
        if self.action in ["retrieve","list"]:
            return [AllowAny()]
        return super().get_permissions()