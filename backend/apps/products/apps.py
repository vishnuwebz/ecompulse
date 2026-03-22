from django.apps import AppConfig

class ProductsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.products'  # Change from 'products' to 'apps.products'
    verbose_name = 'Products'