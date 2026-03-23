from rest_framework import serializers
from django.db import models
from .models import Order, OrderItem
from apps.products.serializers import ProductListSerializer


class OrderItemSerializer(serializers.ModelSerializer):
    """Serializer for Order Items"""
    product_detail = ProductListSerializer(source='product', read_only=True)

    class Meta:
        model = OrderItem
        fields = [
            'id', 'product', 'product_detail', 'product_name',
            'product_price', 'quantity', 'subtotal'
        ]
        read_only_fields = ['id', 'product_name', 'product_price', 'subtotal']


class OrderListSerializer(serializers.ModelSerializer):
    """Serializer for Order List View"""
    total_items = serializers.SerializerMethodField()

    class Meta:
        model = Order
        fields = [
            'id', 'order_number', 'total', 'order_status',
            'payment_status', 'created_at', 'total_items'
        ]
        read_only_fields = ['id', 'order_number', 'created_at']

    def get_total_items(self, obj):
        try:
            return obj.items.aggregate(total=models.Sum('quantity'))['total'] or 0
        except:
            return 0


class OrderDetailSerializer(serializers.ModelSerializer):
    """Serializer for Order Detail View"""
    items = OrderItemSerializer(many=True, read_only=True)

    class Meta:
        model = Order
        fields = [
            'id', 'order_number', 'user', 'email',
            'subtotal', 'discount_total', 'shipping_cost', 'tax', 'total',
            'first_name', 'last_name', 'address', 'city', 'state',
            'postal_code', 'country', 'phone',
            'payment_method', 'payment_status',
            'razorpay_order_id', 'razorpay_payment_id', 'razorpay_signature',
            'order_status', 'notes', 'tracking_number',
            'items', 'created_at', 'updated_at', 'delivered_at'
        ]
        read_only_fields = ['id', 'order_number', 'created_at', 'updated_at']


class CheckoutSerializer(serializers.Serializer):
    """Serializer for Checkout"""
    # Shipping Information
    first_name = serializers.CharField(max_length=100)
    last_name = serializers.CharField(max_length=100)
    address = serializers.CharField()
    city = serializers.CharField(max_length=100)
    state = serializers.CharField(max_length=100)
    postal_code = serializers.CharField(max_length=20)
    country = serializers.CharField(max_length=100)
    phone = serializers.CharField(max_length=20)
    email = serializers.EmailField()

    # Payment
    payment_method = serializers.ChoiceField(choices=Order.PAYMENT_METHOD_CHOICES, default='razorpay')
    razorpay_order_id = serializers.CharField(required=False, allow_blank=True)
    razorpay_payment_id = serializers.CharField(required=False, allow_blank=True)
    razorpay_signature = serializers.CharField(required=False, allow_blank=True)

    # Optional
    notes = serializers.CharField(required=False, allow_blank=True)