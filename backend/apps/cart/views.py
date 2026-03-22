from rest_framework import status, generics
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.views import APIView
from django.shortcuts import get_object_or_404
from django.utils.crypto import get_random_string
from .models import Cart, CartItem
from .serializers import (
    CartSerializer, AddToCartSerializer,
    UpdateCartItemSerializer, CartItemSerializer
)
from apps.products.models import Product


class GetOrCreateCartMixin:
    """Mixin to get or create cart for user or session"""

    def get_cart(self, request):
        """Get or create cart based on authenticated user or session"""
        if request.user.is_authenticated:
            cart, created = Cart.objects.get_or_create(user=request.user)
            return cart
        else:
            session_id = request.session.get('cart_session_id')
            if not session_id:
                session_id = get_random_string(50)
                request.session['cart_session_id'] = session_id
            cart, created = Cart.objects.get_or_create(session_id=session_id)
            return cart


class CartView(APIView, GetOrCreateCartMixin):
    """View for cart operations"""
    permission_classes = [AllowAny]

    def get(self, request):
        """Get current cart"""
        cart = self.get_cart(request)
        serializer = CartSerializer(cart)
        return Response(serializer.data)

    def delete(self, request):
        """Clear all items from cart"""
        cart = self.get_cart(request)
        cart.clear_cart()
        return Response(status=status.HTTP_204_NO_CONTENT)


class CartAddItemView(APIView, GetOrCreateCartMixin):
    """View to add item to cart"""
    permission_classes = [AllowAny]

    def post(self, request):
        cart = self.get_cart(request)
        serializer = AddToCartSerializer(data=request.data)

        if serializer.is_valid():
            product_id = serializer.validated_data['product_id']
            quantity = serializer.validated_data['quantity']

            product = get_object_or_404(Product, id=product_id, is_active=True)

            # Check if product is in stock
            if product.stock < quantity:
                return Response(
                    {'error': f'Only {product.stock} items available'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            # Get or create cart item
            cart_item, created = CartItem.objects.get_or_create(
                cart=cart,
                product=product,
                defaults={'quantity': quantity}
            )

            if not created:
                cart_item.quantity += quantity
                cart_item.save()

            return Response(CartSerializer(cart).data, status=status.HTTP_200_OK)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class CartUpdateItemView(APIView, GetOrCreateCartMixin):
    """View to update cart item quantity"""
    permission_classes = [AllowAny]

    def put(self, request, item_id):
        cart = self.get_cart(request)
        cart_item = get_object_or_404(CartItem, id=item_id, cart=cart)

        serializer = UpdateCartItemSerializer(data=request.data)

        if serializer.is_valid():
            new_quantity = serializer.validated_data['quantity']

            if new_quantity <= 0:
                cart_item.delete()
            else:
                # Check stock
                if cart_item.product.stock < new_quantity:
                    return Response(
                        {'error': f'Only {cart_item.product.stock} items available'},
                        status=status.HTTP_400_BAD_REQUEST
                    )
                cart_item.quantity = new_quantity
                cart_item.save()

            return Response(CartSerializer(cart).data, status=status.HTTP_200_OK)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class CartRemoveItemView(APIView, GetOrCreateCartMixin):
    """View to remove item from cart"""
    permission_classes = [AllowAny]

    def delete(self, request, item_id):
        cart = self.get_cart(request)
        cart_item = get_object_or_404(CartItem, id=item_id, cart=cart)
        cart_item.delete()
        return Response(CartSerializer(cart).data, status=status.HTTP_200_OK)


class CartMergeView(APIView):
    """View to merge anonymous cart with user cart after login"""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        session_id = request.session.get('cart_session_id')

        if session_id:
            anonymous_cart = Cart.objects.filter(session_id=session_id).first()

            if anonymous_cart and anonymous_cart.items.exists():
                user_cart, created = Cart.objects.get_or_create(user=request.user)
                merged_cart = anonymous_cart.merge_with_user_cart(user_cart)

                # Clear session
                del request.session['cart_session_id']

                return Response(CartSerializer(merged_cart).data)

        # Get or create user cart
        user_cart, created = Cart.objects.get_or_create(user=request.user)
        return Response(CartSerializer(user_cart).data)