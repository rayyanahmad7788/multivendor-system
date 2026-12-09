from .models import Product, Category, ProductImage
from rest_framework import serializers

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name', 'slug', 'parent', 'is_active']
        read_only_fields = ['id', 'slug']

class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = ['id', 'shop', 'category', 'name', 'slug', 'description', 'price', 'stock', 'is_available', 'sku', 'weight', 'dimensions', 'views_count', 'is_featured', 'is_active', 'created_at']
        read_only_fields = ['id', 'slug', 'views_count', 'is_active', 'created_at']