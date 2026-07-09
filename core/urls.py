from django.urls import path

from . import views

urlpatterns = [
    path('', views.shop, name='home'),
    path('shop/', views.shop, name='shop'),
    path('checkout/', views.checkout, name='checkout'),
    path('checkout/payment/<str:order_number>/', views.checkout_payment, name='checkout_payment'),
    path('payment/verify/', views.payment_verify, name='payment_verify'),
    path('order/<str:order_number>/confirmation/', views.order_confirmation, name='order_confirmation'),
    path('landing/', views.home, name='landing'),
    path('admin-login/', views.admin_login, name='admin_login'),
    path('admin-portal/', views.admin_portal, name='admin_portal'),
    path('admin-portal/orders/<int:order_id>/status/', views.admin_update_order_status, name='admin_update_order_status'),
    path('admin-portal/orders/<int:order_id>/history/', views.admin_order_history, name='admin_order_history'),
    path('admin-portal/delivery-locations/create/', views.admin_create_delivery_location, name='admin_create_delivery_location'),
    path('admin-portal/delivery-locations/<int:location_id>/delete/', views.admin_delete_delivery_location, name='admin_delete_delivery_location'),
    path('admin-portal/delivery-locations/<int:location_id>/status/', views.admin_update_delivery_location_status, name='admin_update_delivery_location_status'),
    path('admin-portal/coupons/create/', views.admin_create_coupon, name='admin_create_coupon'),
    path('admin-portal/coupons/<int:coupon_id>/status/', views.admin_update_coupon_status, name='admin_update_coupon_status'),
    path('admin-portal/coupons/<int:coupon_id>/expiry/', views.admin_update_coupon_expiry, name='admin_update_coupon_expiry'),
    path('admin-portal/coupons/<int:coupon_id>/delete/', views.admin_delete_coupon, name='admin_delete_coupon'),
    path('admin-logout/', views.admin_logout, name='admin_logout'),
    path('api/apply-coupon/', views.apply_coupon, name='apply_coupon'),
]
