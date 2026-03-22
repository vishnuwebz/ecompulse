from django.apps import AppConfig

class CartConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.cart'  # Change from 'cart' to 'apps.cart'
    verbose_name = 'Cart'