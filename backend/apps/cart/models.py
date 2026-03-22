from django.db import models
from django.conf import settings
from apps.products.models import Product


class Cart(models.Model):
    """Shopping Cart Model"""
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='cart'
    )
    session_id = models.CharField(max_length=100, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=['session_id']),
            models.Index(fields=['user']),
        ]

    def __str__(self):
        if self.user:
            return f"Cart - {self.user.email}"
        return f"Cart - Session: {self.session_id}"

    @property
    def total_items(self):
        """Get total number of items in cart"""
        return self.items.aggregate(
            total=models.Sum('quantity')
        )['total'] or 0

    @property
    def subtotal(self):
        """Get subtotal (sum of all item prices without discount)"""
        total = 0
        for item in self.items.all():
            total += item.subtotal
        return total

    @property
    def discount_total(self):
        """Get total discount amount"""
        total = 0
        for item in self.items.all():
            total += item.discount_amount
        return total

    @property
    def total(self):
        """Get final total after discounts"""
        return self.subtotal - self.discount_total

    def clear_cart(self):
        """Remove all items from cart"""
        self.items.all().delete()
        self.save()

    def merge_with_user_cart(self, user_cart):
        """Merge anonymous cart with user's cart"""
        for item in self.items.all():
            user_item = user_cart.items.filter(product=item.product).first()
            if user_item:
                user_item.quantity += item.quantity
                user_item.save()
            else:
                item.cart = user_cart
                item.save()
        self.delete()
        return user_cart


class CartItem(models.Model):
    """Individual Item in Cart"""
    cart = models.ForeignKey(
        Cart,
        on_delete=models.CASCADE,
        related_name='items'
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='cart_items'
    )
    quantity = models.PositiveIntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['cart', 'product']
        indexes = [
            models.Index(fields=['cart', 'product']),
        ]

    def __str__(self):
        return f"{self.quantity} x {self.product.name}"

    @property
    def unit_price(self):
        """Get current product price"""
        return self.product.price

    @property
    def compare_price(self):
        """Get compare price if available"""
        return self.product.compare_price

    @property
    def discount_percentage(self):
        """Get discount percentage for this item"""
        return self.product.discount_percentage

    @property
    def discount_amount(self):
        """Calculate discount amount for this item"""
        if self.product.compare_price and self.product.compare_price > self.product.price:
            discount_per_unit = self.product.compare_price - self.product.price
            return discount_per_unit * self.quantity
        return 0

    @property
    def subtotal(self):
        """Calculate subtotal for this item (without discount)"""
        return self.product.price * self.quantity

    @property
    def total(self):
        """Calculate total after discount"""
        return self.subtotal - self.discount_amount