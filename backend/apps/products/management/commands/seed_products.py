import requests
from django.core.management.base import BaseCommand
from django.utils.text import slugify
from apps.products.models import Category, Product
import time


class Command(BaseCommand):
    help = 'Seed products from DummyJSON API with duplicate handling'

    def add_arguments(self, parser):
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear existing products before seeding',
        )
        parser.add_argument(
            '--force',
            action='store_true',
            help='Force seed even if products exist',
        )

    def handle(self, *args, **options):
        self.stdout.write('🌱 Seeding products from DummyJSON API...')

        # Clear if flag is set
        if options['clear']:
            self.stdout.write('🗑️  Clearing existing products...')
            Product.objects.all().delete()
            self.stdout.write('   Products cleared')

        # Check if we already have products
        existing_count = Product.objects.count()
        if existing_count > 0 and not options['force']:
            self.stdout.write(self.style.WARNING(f'⚠️  Found {existing_count} existing products'))
            self.stdout.write('   Use --force to seed anyway, or --clear to clear first')
            return

        # Fetch products from free API
        url = 'https://dummyjson.com/products?limit=100'
        response = requests.get(url)

        if response.status_code != 200:
            self.stdout.write(self.style.ERROR('❌ Failed to fetch products'))
            return

        data = response.json()
        products_data = data.get('products', [])

        self.stdout.write(f'📦 Found {len(products_data)} products from API')

        # Create or get categories
        categories_map = {}
        created_categories = 0
        for product_data in products_data:
            category_name = product_data.get('category', 'Uncategorized')
            if category_name not in categories_map:
                category, created = Category.objects.get_or_create(
                    name=category_name.title()
                )
                categories_map[category_name] = category
                if created:
                    created_categories += 1
                    self.stdout.write(f'  ✅ Created category: {category_name}')

        self.stdout.write(f'📁 Categories: {created_categories} new, {Category.objects.count()} total')

        # Create products with duplicate handling
        created_count = 0
        skipped_count = 0
        updated_count = 0

        for product_data in products_data:
            category = categories_map.get(product_data.get('category', 'Uncategorized'))
            product_name = product_data.get('title')
            product_slug = slugify(product_name)

            # Check if product already exists by slug
            existing_product = Product.objects.filter(slug=product_slug).first()

            # Prepare images list
            images = [product_data.get('thumbnail', '')] + product_data.get('images', [])[:3]

            # Calculate compare price (20% higher than current price)
            compare_price = product_data.get('price', 0) * 1.2

            if existing_product:
                # Update existing product
                existing_product.name = product_name
                existing_product.description = product_data.get('description', '')
                existing_product.price = product_data.get('price', 0)
                existing_product.compare_price = compare_price
                existing_product.category = category
                existing_product.stock = product_data.get('stock', 10)
                existing_product.images = images
                existing_product.rating = product_data.get('rating', 0)
                existing_product.num_reviews = product_data.get('reviews', {}).get('total', 0) if isinstance(
                    product_data.get('reviews'), dict) else 0
                existing_product.is_active = True
                existing_product.is_featured = product_data.get('id', 0) % 10 == 0
                existing_product.save()
                updated_count += 1
            else:
                # Create new product
                try:
                    product = Product.objects.create(
                        name=product_name,
                        description=product_data.get('description', ''),
                        price=product_data.get('price', 0),
                        compare_price=compare_price,
                        category=category,
                        stock=product_data.get('stock', 10),
                        images=images,
                        rating=product_data.get('rating', 0),
                        num_reviews=product_data.get('reviews', {}).get('total', 0) if isinstance(
                            product_data.get('reviews'), dict) else 0,
                        is_active=True,
                        is_featured=product_data.get('id', 0) % 10 == 0
                    )
                    created_count += 1
                except Exception as e:
                    self.stdout.write(self.style.WARNING(f'  ⚠️  Skipped {product_name}: {str(e)[:50]}'))
                    skipped_count += 1

            # Progress indicator
            total_processed = created_count + updated_count + skipped_count
            if total_processed % 20 == 0:
                self.stdout.write(f'  📦 Processed {total_processed} products...')

        self.stdout.write(self.style.SUCCESS(f'\n✅ Seeding complete!'))
        self.stdout.write(f'   📊 Created: {created_count} new products')
        self.stdout.write(f'   📊 Updated: {updated_count} existing products')
        self.stdout.write(f'   📊 Skipped: {skipped_count} products')
        self.stdout.write(f'   📊 Total categories: {Category.objects.count()}')
        self.stdout.write(f'   📊 Total products: {Product.objects.count()}')