from django.urls import path
from .views import account_page, login_view, register_view, logout_view

urlpatterns = [
    path('', account_page, name='account'),
    path('login/', login_view, name='login'),
    path('register/', register_view, name='register'),
    path('logout/', logout_view, name='logout'),
]