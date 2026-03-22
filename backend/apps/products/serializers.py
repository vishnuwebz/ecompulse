from rest_framework import serializers
from .models import Category, Product


class CategorySerializer(serializers.ModelSerializer):
    """Category Serializer"""
    product_count = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = ['id', 'name', 'slug', 'description', 'image', 'product_count', 'created_at']
        read_only_fields = ['id', 'slug', 'created_at']

    def get_product_count(self, obj):
        return obj.products.filter(is_active=True).count()


class ProductListSerializer(serializers.ModelSerializer):
    """Product Serializer for list view (minimal)"""
    category_name = serializers.CharField(source='category.name', read_only=True)
    category_slug = serializers.CharField(source='category.slug', read_only=True)
    discount = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = [
            'id', 'name', 'slug', 'price', 'compare_price', 'discount',
            'images', 'category', 'category_name', 'category_slug',
            'rating', 'stock', 'is_active', 'is_featured', 'created_at'
        ]

    def get_discount(self, obj):
        return obj.discount_percentage


class ProductDetailSerializer(serializers.ModelSerializer):
    """Product Serializer for detail view (full)"""
    category = CategorySerializer(read_only=True)
    category_id = serializers.PrimaryKeyRelatedField(
        queryset=Category.objects.all(), source='category', write_only=True
    )

    class Meta:
        model = Product
        fields = [
            'id', 'name', 'slug', 'description', 'price', 'compare_price',
            'category', 'category_id', 'images', 'stock', 'is_active',
            'is_featured', 'rating', 'num_reviews', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'slug', 'rating', 'num_reviews', 'created_at', 'updated_at']


class ProductCreateUpdateSerializer(serializers.ModelSerializer):
    """Serializer for creating/updating products"""

    class Meta:
        model = Product
        fields = [
            'name', 'description', 'price', 'compare_price', 'category',
            'images', 'stock', 'is_active', 'is_featured'
        ]

    def validate_price(self, value):
        if value <= 0:
            raise serializers.ValidationError("Price must be greater than 0")
        return value

    def validate_stock(self, value):
        if value < 0:
            raise serializers.ValidationError("Stock cannot be negative")
        return value