from django.contrib import admin
from .models import Order, OrderItem

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ['product_name', 'product_price', 'quantity', 'subtotal']

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['order_number', 'email', 'total', 'order_status', 'payment_status', 'created_at']
    list_filter = ['order_status', 'payment_status', 'payment_method']
    search_fields = ['order_number', 'email', 'first_name', 'last_name']
    readonly_fields = ['order_number', 'subtotal', 'discount_total', 'total', 'created_at']
    inlines = [OrderItemInline]
    fieldsets = (
        ('Order Information', {
            'fields': ('order_number', 'user', 'email')
        }),
        ('Order Totals', {
            'fields': ('subtotal', 'discount_total', 'shipping_cost', 'tax', 'total')
        }),
        ('Shipping Information', {
            'fields': ('first_name', 'last_name', 'address', 'city', 'state', 'postal_code', 'country', 'phone')
        }),
        ('Payment Information', {
            'fields': ('payment_method', 'payment_status', 'payment_id')
        }),
        ('Order Status', {
            'fields': ('order_status', 'notes', 'tracking_number', 'delivered_at')
        }),
    )

@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ['order', 'product_name', 'quantity', 'product_price', 'subtotal']
    list_filter = ['order__order_status']
    search_fields = ['product_name', 'order__order_number']
    readonly_fields = ['product_name', 'product_price', 'quantity', 'subtotal']