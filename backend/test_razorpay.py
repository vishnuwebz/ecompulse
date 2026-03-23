#!/usr/bin/env python
"""Test RazorPay API connection"""

import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecompulse.settings')
django.setup()

from django.conf import settings
import razorpay

print("=" * 60)
print("Testing RazorPay API Connection")
print("=" * 60)

print(f"\n1. Checking Settings:")
print(f"   RAZORPAY_KEY_ID: {settings.RAZORPAY_KEY_ID}")
print(f"   RAZORPAY_KEY_SECRET: {settings.RAZORPAY_KEY_SECRET[:10]}...")
print(f"   RAZORPAY_CURRENCY: {settings.RAZORPAY_CURRENCY}")

if not settings.RAZORPAY_KEY_ID or settings.RAZORPAY_KEY_ID == 'rzp_test_xxxxxxxxxxxxxx':
    print("\n❌ ERROR: Please update your .env file with actual RazorPay keys!")
    print("   Go to https://dashboard.razorpay.com/app/keys to get your keys")
    exit()

print("\n2. Initializing RazorPay client...")
client = razorpay.Client(
    auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET)
)

print("\n3. Creating test order...")
try:
    test_order = client.order.create({
        'amount': 10000,  # ₹100 in paise
        'currency': 'INR',
        'payment_capture': 1,
        'notes': {'test': 'true'}
    })
    print(f"   ✅ Order created successfully!")
    print(f"   Order ID: {test_order['id']}")
    print(f"   Amount: ₹{test_order['amount'] / 100}")
    print(f"   Status: {test_order['status']}")

except Exception as e:
    print(f"   ❌ Failed to create order!")
    print(f"   Error: {e}")
    if hasattr(e, 'response'):
        print(f"   Response: {e.response}")

print("\n" + "=" * 60)