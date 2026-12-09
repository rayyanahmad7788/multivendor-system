from rest_framework.routers import DefaultRouter
from django.urls import path, include
from .views import *

router = DefaultRouter()
router.register('products', ProductViewSet)
router.register('categories', CategoryViewSet, basename='categoryofProduct')
urlpatterns = [
    path('',include(router.urls)),
]