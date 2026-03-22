from django.core.management.base import BaseCommand
from apps.products.models import Category


class Command(BaseCommand):
    help = 'Seed initial categories'

    def handle(self, *args, **options):
        categories = [
            'Electronics', 'Clothing', 'Books', 'Home & Garden',
            'Sports', 'Toys', 'Beauty', 'Automotive'
        ]

        for cat in categories:
            Category.objects.get_or_create(name=cat)
            self.stdout.write(f'Created category: {cat}')

        self.stdout.write(self.style.SUCCESS('Categories seeded successfully!'))