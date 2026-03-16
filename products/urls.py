from django.urls import path
from .views import (
    home_page, catalog_page, product_page,
    cart_page, add_to_cart, update_cart, remove_from_cart,
    checkout_page, checkout_success_page,
)

urlpatterns = [
    path('', home_page, name='home'),
    path('catalog/', catalog_page, name='catalog'),
    path('product/<str:product_id>/', product_page, name='product'),
    path('cart/', cart_page, name='cart'),
    path('cart/add/<str:product_id>/', add_to_cart, name='add_to_cart'),
    path('cart/update/<str:product_id>/', update_cart, name='update_cart'),
    path('cart/remove/<str:product_id>/', remove_from_cart, name='remove_from_cart'),
    path('checkout/', checkout_page, name='checkout'),
    path('checkout/success/', checkout_success_page, name='checkout_success'),
]
