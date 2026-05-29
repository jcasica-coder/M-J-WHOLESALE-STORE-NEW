from django.contrib import admin

from .models import Category, Conversation, Message, Order, OrderItem, Product


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ['name']


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'price', 'package_unit', 'pack_size', 'stock', 'is_active']
    list_filter = ['category', 'is_active']
    search_fields = ['name', 'description', 'flavors']


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['id', 'customer_name', 'pickup_code', 'status', 'payment_status', 'created_at']
    list_filter = ['status', 'payment_status', 'payment_method']
    search_fields = ['customer_name', 'customer_phone', 'pickup_code']
    inlines = [OrderItemInline]


@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = ['subject', 'user', 'order', 'active', 'created_at']
    list_filter = ['active']
    search_fields = ['subject', 'user__username']


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ['conversation', 'sender', 'created_at', 'read']
    list_filter = ['read', 'created_at']
    search_fields = ['content']
