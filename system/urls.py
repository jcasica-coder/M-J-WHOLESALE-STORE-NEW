from django.urls import path
from . import views

urlpatterns = [
    path('api/', views.api_root, name='api_root'),
    path('api/categories/', views.api_category_list, name='api_category_list'),
    path('api/products/', views.api_product_list, name='api_product_list'),
    path('api/products/<int:product_id>/', views.api_product_detail, name='api_product_detail'),
    path('api/orders/', views.api_order_list, name='api_order_list'),
    path('api/orders/<int:order_id>/', views.api_order_detail, name='api_order_detail'),

    path('', views.product_list, name='home'),
    path('product/<int:product_id>/', views.product_detail, name='product_detail'),
    path('add-to-cart/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/', views.cart_detail, name='cart_detail'),
    path('cart/update/', views.update_cart, name='update_cart'),
    path('checkout/', views.checkout, name='checkout'),
    path('payment/<int:order_id>/', views.payment_confirmation, name='payment_confirmation'),
    path('order/<int:order_id>/', views.order_detail, name='order_detail'),
    path('order/<int:order_id>/complete/', views.order_complete, name='order_complete'),
    path('orders/', views.order_history, name='order_history'),
    path('signup/', views.signup_view, name='signup'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    path('owner/login/', views.owner_login, name='owner_login'),
    path('owner/logout/', views.owner_logout, name='owner_logout'),
    path('owner/dashboard/', views.owner_dashboard, name='owner_dashboard'),

    path('admin/login/', views.admin_login, name='admin_login'),
    path('admin/logout/', views.admin_logout, name='admin_logout'),
    path('admin/dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin/accounts/', views.admin_accounts, name='admin_accounts'),
    path('admin/orders/', views.admin_order_list, name='admin_order_list'),
    path('admin/orders/<int:order_id>/', views.admin_order_detail, name='admin_order_detail'),
    path('admin/products/', views.admin_products, name='admin_products'),
    path('admin/messages/', views.admin_conversation_list, name='admin_conversation_list'),
    path('admin/messages/<int:conversation_id>/', views.admin_conversation_detail, name='admin_conversation_detail'),
    path('admin/messages/<int:conversation_id>/close/', views.admin_conversation_close, name='admin_conversation_close'),

    path('messages/', views.conversation_list, name='conversation_list'),
    path('messages/start/', views.conversation_start, name='conversation_start'),
    path('messages/start/<int:order_id>/', views.conversation_start_with_order, name='conversation_start_with_order'),
    path('messages/<int:conversation_id>/', views.conversation_detail, name='conversation_detail'),
]
