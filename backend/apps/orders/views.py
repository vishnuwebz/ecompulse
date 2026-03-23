from rest_framework import status, generics, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from django.shortcuts import get_object_or_404
from django.conf import settings
from django.db import transaction
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils.html import strip_tags
import razorpay
import hmac
import hashlib
from .models import Order, OrderItem
from .serializers import (
    OrderListSerializer, OrderDetailSerializer, CheckoutSerializer
)
from apps.cart.models import Cart

# Initialize RazorPay client
razorpay_client = razorpay.Client(
    auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET)
)


class CreateRazorPayOrderView(APIView):
    """Create RazorPay Order"""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        cart = Cart.objects.filter(user=request.user).first()

        if not cart or not cart.items.exists():
            return Response(
                {'error': 'Cart is empty'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            # Create RazorPay Order (amount in paise)
            razorpay_order = razorpay_client.order.create({
                'amount': int(cart.total * 100),  # Convert to paise
                'currency': 'INR',
                'payment_capture': 1,  # Auto capture payment
                'notes': {
                    'user_id': request.user.id,
                    'user_email': request.user.email,
                }
            })

            return Response({
                'razorpay_order_id': razorpay_order['id'],
                'amount': cart.total,
                'currency': 'INR',
                'formatted_amount': f"₹{cart.total:,.2f}"
            })

        except Exception as e:
            print(f"RazorPay Error: {e}")
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )


class CreateOrderView(APIView):
    """Create order after RazorPay payment"""
    permission_classes = [permissions.IsAuthenticated]

    @transaction.atomic
    def post(self, request):
        # Get user's cart
        cart = Cart.objects.filter(user=request.user).first()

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

        # Get RazorPay order details
        razorpay_order_id = validated_data.get('razorpay_order_id')
        razorpay_payment_id = validated_data.get('razorpay_payment_id')
        razorpay_signature = validated_data.get('razorpay_signature')

        # Verify signature
        if razorpay_order_id and razorpay_payment_id and razorpay_signature:
            params_dict = {
                'razorpay_order_id': razorpay_order_id,
                'razorpay_payment_id': razorpay_payment_id,
                'razorpay_signature': razorpay_signature
            }

            try:
                razorpay_client.utility.verify_payment_signature(params_dict)
                payment_status = 'paid'
            except:
                payment_status = 'failed'
        else:
            payment_status = 'pending'

        # Create order
        order = Order.objects.create(
            user=request.user,
            email=validated_data['email'],
            subtotal=cart.subtotal,
            discount_total=cart.discount_total,
            shipping_cost=0,
            tax=0,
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
            razorpay_order_id=razorpay_order_id,
            razorpay_payment_id=razorpay_payment_id,
            razorpay_signature=razorpay_signature,
            payment_status=payment_status,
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


class VerifyPaymentView(APIView):
    """Verify RazorPay Payment"""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        razorpay_order_id = request.data.get('razorpay_order_id')
        razorpay_payment_id = request.data.get('razorpay_payment_id')
        razorpay_signature = request.data.get('razorpay_signature')

        if not all([razorpay_order_id, razorpay_payment_id, razorpay_signature]):
            return Response(
                {'error': 'Missing payment details'},
                status=status.HTTP_400_BAD_REQUEST
            )

        params_dict = {
            'razorpay_order_id': razorpay_order_id,
            'razorpay_payment_id': razorpay_payment_id,
            'razorpay_signature': razorpay_signature
        }

        try:
            # Verify signature
            razorpay_client.utility.verify_payment_signature(params_dict)

            return Response({
                'success': True,
                'message': 'Payment verified successfully'
            })
        except Exception as e:
            return Response({
                'success': False,
                'error': str(e)
            }, status=status.HTTP_400_BAD_REQUEST)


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

