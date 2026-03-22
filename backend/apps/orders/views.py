from rest_framework import status, generics, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from django.shortcuts import get_object_or_404
from django.conf import settings
from django.db import transaction
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils.html import strip_tags
import stripe
from .models import Order, OrderItem
from .serializers import (
    OrderListSerializer, OrderDetailSerializer, CheckoutSerializer
)
from apps.cart.models import Cart

stripe.api_key = settings.STRIPE_SECRET_KEY


class CreateOrderView(APIView):
    """Create order from cart"""
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    @transaction.atomic
    def post(self, request):
        # Get user's cart
        if request.user.is_authenticated:
            cart = Cart.objects.filter(user=request.user).first()
        else:
            return Response(
                {'error': 'Please login to checkout'},
                status=status.HTTP_401_UNAUTHORIZED
            )

        if not cart or not cart.items.exists():
            return Response(
                {'error': 'Your cart is empty'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Validate checkout data
        serializer = CheckoutSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        validated_data = serializer.validated_data

        # Create order
        order = Order.objects.create(
            user=request.user if request.user.is_authenticated else None,
            email=validated_data['email'],
            subtotal=cart.subtotal,
            discount_total=cart.discount_total,
            shipping_cost=0,  # You can implement shipping cost logic
            tax=0,  # You can implement tax logic
            total=cart.total,
            first_name=validated_data['first_name'],
            last_name=validated_data['last_name'],
            address=validated_data['address'],
            city=validated_data['city'],
            state=validated_data['state'],
            postal_code=validated_data['postal_code'],
            country=validated_data['country'],
            phone=validated_data['phone'],
            payment_method=validated_data['payment_method'],
            notes=validated_data.get('notes', ''),
        )

        # Create order items
        for cart_item in cart.items.all():
            OrderItem.objects.create(
                order=order,
                product=cart_item.product,
                product_name=cart_item.product.name,
                product_price=cart_item.product.price,
                quantity=cart_item.quantity,
                subtotal=cart_item.subtotal
            )

            # Update product stock
            cart_item.product.stock -= cart_item.quantity
            cart_item.product.save()

        # Clear cart
        cart.clear_cart()

        # Send confirmation email
        self.send_order_confirmation(order)

        return Response(
            OrderDetailSerializer(order).data,
            status=status.HTTP_201_CREATED
        )

    def send_order_confirmation(self, order):
        """Send order confirmation email"""
        subject = f'Order Confirmation - {order.order_number}'
        html_message = render_to_string('orders/order_confirmation.html', {
            'order': order,
            'items': order.items.all(),
        })
        plain_message = strip_tags(html_message)

        try:
            send_mail(
                subject,
                plain_message,
                settings.DEFAULT_FROM_EMAIL,
                [order.email],
                html_message=html_message,
                fail_silently=False,
            )
        except Exception as e:
            print(f"Email sending failed: {e}")


class CreatePaymentIntentView(APIView):
    """Create Stripe Payment Intent"""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        cart = Cart.objects.filter(user=request.user).first()

        if not cart or not cart.items.exists():
            return Response(
                {'error': 'Cart is empty'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            # Create PaymentIntent with order amount
            intent = stripe.PaymentIntent.create(
                amount=int(cart.total * 100),  # Stripe uses cents
                currency='usd',
                metadata={
                    'user_id': request.user.id,
                    'cart_total': str(cart.total),
                }
            )

            return Response({
                'client_secret': intent.client_secret,
                'payment_intent_id': intent.id,
            })

        except stripe.error.StripeError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )


class ConfirmPaymentView(APIView):
    """Confirm payment and update order"""
    permission_classes = [permissions.IsAuthenticated]

    @transaction.atomic
    def post(self, request):
        payment_intent_id = request.data.get('payment_intent_id')
        order_id = request.data.get('order_id')

        if not payment_intent_id or not order_id:
            return Response(
                {'error': 'Missing payment_intent_id or order_id'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            # Retrieve payment intent from Stripe
            intent = stripe.PaymentIntent.retrieve(payment_intent_id)

            if intent.status == 'succeeded':
                order = get_object_or_404(Order, id=order_id, user=request.user)
                order.process_payment(payment_intent_id)

                return Response({
                    'success': True,
                    'order': OrderDetailSerializer(order).data
                })
            else:
                return Response({
                    'success': False,
                    'error': f'Payment not successful. Status: {intent.status}'
                }, status=status.HTTP_400_BAD_REQUEST)

        except stripe.error.StripeError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )


class OrderListView(generics.ListAPIView):
    """List user orders"""
    serializer_class = OrderListSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user)


class OrderDetailView(generics.RetrieveAPIView):
    """Get order details"""
    serializer_class = OrderDetailSerializer
    permission_classes = [permissions.IsAuthenticated]
    lookup_field = 'order_number'

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user)


class CancelOrderView(APIView):
    """Cancel order"""
    permission_classes = [permissions.IsAuthenticated]

    @transaction.atomic
    def post(self, request, order_number):
        order = get_object_or_404(Order, order_number=order_number, user=request.user)

        if order.order_status not in ['pending', 'processing']:
            return Response(
                {'error': 'Cannot cancel order at this stage'},
                status=status.HTTP_400_BAD_REQUEST
            )

        order.cancel_order()

        return Response({
            'success': True,
            'message': 'Order cancelled successfully'
        })