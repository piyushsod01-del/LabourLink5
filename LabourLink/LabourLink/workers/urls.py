from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),

    # 🔐 Authentication Routes
    path('signup/', views.signup, name='signup'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # 👷 Worker System
    path('register/', views.register, name='register'),
    path('verify-otp/', views.verify_otp, name='verify_otp'),
    path('search/', views.search_workers, name='search'),
]