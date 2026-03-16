from django.contrib import admin
from django.urls import path, include
from user_auth.views import profile_view, profile_update_view, change_password_view

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('products.urls')),
    path('account/', include('user_auth.urls')),
    path('profile/', profile_view, name='profile'),
    path('profile/update/', profile_update_view, name='profile_update'),
    path('profile/change-password/', change_password_view, name='change_password'),
]
