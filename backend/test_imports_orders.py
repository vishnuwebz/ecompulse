#!/usr/bin/env python
"""Test all orders app imports"""

import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecompulse.settings')
django.setup()

print("=" * 60)
print("📦 Testing Orders App Imports")
print("=" * 60)

# Test 1: Import models
print("\n1️⃣ Testing models import...")
try:
    from apps.orders.models import Order, OrderItem
    print("   ✅ Order and OrderItem imported successfully")
except Exception as e:
    print(f"   ❌ Error: {e}")

# Test 2: Import serializers
print("\n2️⃣ Testing serializers import...")
try:
    from apps.orders.serializers import (
        OrderListSerializer,
        OrderDetailSerializer,
        CheckoutSerializer,
        OrderItemSerializer
    )
    print("   ✅ All serializers imported successfully")
except Exception as e:
    print(f"   ❌ Error: {e}")

# Test 3: Import views
print("\n3️⃣ Testing views import...")
try:
    from apps.orders.views import (
        CreateOrderView,
        CreatePaymentIntentView,
        ConfirmPaymentView,
        OrderListView,
        OrderDetailView,
        CancelOrderView
    )
    print("   ✅ All views imported successfully")
except Exception as e:
    print(f"   ❌ Error: {e}")

# Test 4: Check if orders app is in INSTALLED_APPS
print("\n4️⃣ Checking INSTALLED_APPS...")
from django.conf import settings
if 'apps.orders' in settings.INSTALLED_APPS:
    print("   ✅ apps.orders is in INSTALLED_APPS")
else:
    print("   ❌ apps.orders NOT in INSTALLED_APPS!")
    print(f"   Current INSTALLED_APPS: {settings.INSTALLED_APPS}")

print("\n" + "=" * 60)
print("✅ Import test complete!")
print("=" * 60)