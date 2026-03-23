import random
from datetime import datetime, timedelta
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from apps.products.models import Product
from apps.orders.models import Order, OrderItem

User = get_user_model()


class Command(BaseCommand):
    help = 'Create test orders for development'

    def add_arguments(self, parser):
        parser.add_argument(
            '--count',
            type=int,
            default=5,
            help='Number of test orders to create'
        )
        parser.add_argument(
            '--email',
            type=str,
            default='test@example.com',
            help='User email for orders'
        )

    def handle(self, *args, **options):
        count = options['count']
        email = options['email']

        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            self.stdout.write(self.style.ERROR(f'User {email} not found!'))
            return

        products = list(Product.objects.all())
        if not products:
            self.stdout.write(self.style.ERROR('No products found! Run seed_products first.'))
            return

        order_statuses = ['pending', 'processing', 'confirmed', 'shipped', 'delivered', 'cancelled']

        created_count = 0
        for i in range(count):
            # Random date within last 30 days
            days_ago = random.randint(1, 30)
            created_date = datetime.now() - timedelta(days=days_ago)

            order_status = random.choice(order_statuses)
            payment_status = 'paid' if order_status not in ['pending', 'cancelled'] else 'pending'

            num_items = random.randint(1, 3)
            selected_products = random.sample(products, min(num_items, len(products)))

            subtotal = sum([p.price for p in selected_products])
            total = subtotal

            order = Order.objects.create(
                user=user,
                email=user.email,
                subtotal=subtotal,
                discount_total=0,
                shipping_cost=0,
                tax=0,
                total=total,
                first_name=user.first_name or 'Test',
                last_name=user.last_name or 'User',
                address=f"{random.randint(100, 999)} Test Street",
                city='Mumbai',
                state='Maharashtra',
                postal_code='400001',
                country='India',
                phone='9876543210',
                payment_method='razorpay',
                payment_status=payment_status,
                order_status=order_status,
                created_at=created_date,
            )

            for product in selected_products:
                quantity = random.randint(1, 2)
                OrderItem.objects.create(
                    order=order,
                    product=product,
                    product_name=product.name,
                    product_price=product.price,
                    quantity=quantity,
                    subtotal=product.price * quantity
                )

            created_count += 1
            self.stdout.write(f"✅ Created order {order.order_number}: {order_status}")

        self.stdout.write(self.style.SUCCESS(f'\n🎉 Created {created_count} test orders for {user.email}'))