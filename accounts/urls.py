from django.contrib import admin
from django.urls import path
from .import views
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

urlpatterns = [
    path('auth/register/', views.RegisterationView, name='register'),
    path('auth/login/', views.LoginView, name='login'),
    path('auth/logout/', views.LogOutView, name='logout'),
    path('auth/profile/', views.allUserProfile, name='profile'),
    path('auth/profile/<uuid:id>/',views.UpdateProfileView, name='update_profile'),

    path('login/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
]