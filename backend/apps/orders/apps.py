from django.apps import AppConfig

class OrdersConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.orders'  # Change from 'orders' to 'apps.orders'
    verbose_name = 'Orders'