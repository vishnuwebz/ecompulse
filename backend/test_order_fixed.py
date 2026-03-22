#!/usr/bin/env python
"""Test Order API endpoints - Fixed Version"""

import requests
import json
import time

BASE_URL = "http://127.0.0.1:8000"
print("=" * 70)
print("📦 ORDER & CHECKOUT API TESTING (FIXED)")
print("=" * 70)

# Step 1: Login to get token
print("\n🔐 Step 1: Logging in...")
login_data = {
    "email": "test@example.com",
    "password": "Test@12345"
}

response = requests.post(f"{BASE_URL}/api/auth/login/", json=login_data)

if response.status_code != 200:
    print(f"   ❌ Login failed: {response.status_code}")
    print(f"   Response: {response.json()}")
    exit()

tokens = response.json()
access_token = tokens.get('access_token')
refresh_token = tokens.get('refresh_token')

if not access_token:
    print("   ❌ No access token received")
    exit()

print(f"   ✅ Login successful")
print(f"   🔑 Access Token: {access_token[:50]}...")
print(f"   🔄 Refresh Token: {refresh_token[:50]}...")

# Step 2: Verify token works
print("\n🔐 Step 2: Verifying token...")
headers = {"Authorization": f"Bearer {access_token}"}
response = requests.get(f"{BASE_URL}/api/auth/user/", headers=headers)

if response.status_code == 200:
    user_data = response.json()
    print(f"   ✅ Token verified! User: {user_data.get('email')}")
else:
    print(f"   ❌ Token verification failed: {response.status_code}")
    print(f"   Response: {response.json()}")
    exit()

# Step 3: Check if cart has items, if not, add some
print("\n🛒 Step 3: Checking cart...")
response = requests.get(f"{BASE_URL}/api/cart/", headers=headers)

if response.status_code == 200:
    cart = response.json()
    total_items = cart.get('total_items', 0)
    print(f"   📊 Cart has {total_items} items")

    if total_items == 0:
        print("   🛒 Cart is empty. Adding items...")
        # Get a product
        products_response = requests.get(f"{BASE_URL}/api/products/")
        if products_response.status_code == 200:
            products_data = products_response.json()
            products = products_data.get('results', [])

            if products:
                # Add first product
                product_id = products[0]['id']
                product_name = products[0]['name']
                add_data = {"product_id": product_id, "quantity": 2}
                response = requests.post(f"{BASE_URL}/api/cart/add/", json=add_data, headers=headers)
                if response.status_code == 200:
                    print(f"   ✅ Added {product_name} to cart")
                else:
                    print(f"   ❌ Failed to add product: {response.status_code}")
                    print(f"   Response: {response.json()}")

                # Add second product if available
                if len(products) > 1:
                    product_id2 = products[1]['id']
                    product_name2 = products[1]['name']
                    add_data = {"product_id": product_id2, "quantity": 1}
                    response = requests.post(f"{BASE_URL}/api/cart/add/", json=add_data, headers=headers)
                    if response.status_code == 200:
                        print(f"   ✅ Added {product_name2} to cart")
            else:
                print("   ❌ No products found in database")
                print("   Run: python manage.py seed_products --clear")
                exit()
        else:
            print(f"   ❌ Failed to fetch products: {products_response.status_code}")
            exit()
    else:
        print("   ✅ Cart already has items")

        # Show cart items
        for item in cart.get('items', []):
            print(f"      - {item['product_detail']['name']}: {item['quantity']} x ${item['unit_price']}")
else:
    print(f"   ❌ Failed to get cart: {response.status_code}")
    print(f"   Response: {response.json()}")
    exit()

# Step 4: View cart after adding
print("\n🛒 Step 4: Viewing cart...")
response = requests.get(f"{BASE_URL}/api/cart/", headers=headers)
if response.status_code == 200:
    cart = response.json()
    print(f"   📊 Total items: {cart.get('total_items', 0)}")
    print(f"   💰 Subtotal: ${cart.get('subtotal', 0)}")
    print(f"   💰 Total: ${cart.get('total', 0)}")
    if cart.get('items'):
        print(f"   📦 Items:")
        for item in cart.get('items', []):
            print(
                f"      - {item['product_detail']['name']}: {item['quantity']} x ${item['unit_price']} = ${item['subtotal']}")
else:
    print(f"   ❌ Failed: {response.status_code}")

# Step 5: Create payment intent
print("\n💳 Step 5: Creating Stripe Payment Intent...")
response = requests.post(f"{BASE_URL}/api/orders/create-payment-intent/", headers=headers)
if response.status_code == 200:
    payment_data = response.json()
    client_secret = payment_data.get('client_secret')
    payment_intent_id = payment_data.get('payment_intent_id')
    print(f"   ✅ Payment intent created")
    print(f"   🆔 Payment Intent ID: {payment_intent_id}")
    print(f"   🔑 Client Secret: {client_secret[:50]}..." if client_secret else "   🔑 No client secret")
else:
    print(f"   ❌ Failed: {response.status_code}")
    print(f"   Response: {response.json()}")
    # Continue anyway to test checkout without payment

# Step 6: Checkout
print("\n📦 Step 6: Creating order...")
checkout_data = {
    "first_name": "John",
    "last_name": "Doe",
    "address": "123 Main Street",
    "city": "New York",
    "state": "NY",
    "postal_code": "10001",
    "country": "USA",
    "phone": "+1234567890",
    "email": "test@example.com",
    "payment_method": "stripe"
}
response = requests.post(f"{BASE_URL}/api/orders/checkout/", json=checkout_data, headers=headers)

if response.status_code == 201:
    order = response.json()
    order_number = order.get('order_number')
    order_id = order.get('id')
    print(f"   ✅ Order created successfully!")
    print(f"   🆔 Order ID: {order_id}")
    print(f"   🔢 Order Number: {order_number}")
    print(f"   💰 Total: ${order.get('total')}")
    print(f"   📍 Status: {order.get('order_status')}")
    print(f"   💳 Payment Status: {order.get('payment_status')}")
    print(f"   📦 Items: {len(order.get('items', []))}")

    # Show order items
    for item in order.get('items', []):
        print(f"      - {item['product_name']}: {item['quantity']} x ${item['product_price']} = ${item['subtotal']}")
else:
    print(f"   ❌ Failed to create order: {response.status_code}")
    print(f"   Response: {response.json()}")
    exit()

# Step 7: Confirm payment (if we have payment_intent_id)
if 'payment_intent_id' in locals() and payment_intent_id:
    print("\n💳 Step 7: Confirming payment...")
    confirm_data = {
        "payment_intent_id": payment_intent_id,
        "order_id": order_id
    }
    response = requests.post(f"{BASE_URL}/api/orders/confirm-payment/", json=confirm_data, headers=headers)
    if response.status_code == 200:
        result = response.json()
        if result.get('success'):
            print("   ✅ Payment confirmed successfully!")
            order_data = result.get('order', {})
            print(f"   💳 Payment Status: {order_data.get('payment_status')}")
            print(f"   📍 Order Status: {order_data.get('order_status')}")
        else:
            print(f"   ⚠️ Payment confirmation failed: {result.get('error')}")
    else:
        print(f"   ❌ Payment confirmation request failed: {response.status_code}")
        print(f"   Response: {response.json()}")

# Step 8: Get order list
print("\n📋 Step 8: Getting order list...")
response = requests.get(f"{BASE_URL}/api/orders/", headers=headers)
if response.status_code == 200:
    orders = response.json()
    print(f"   ✅ Found {len(orders)} orders")
    for order in orders[:3]:
        print(f"      - {order['order_number']}: ${order['total']} ({order['order_status']})")
else:
    print(f"   ❌ Failed: {response.status_code}")

# Step 9: Get order details
if 'order_number' in locals():
    print(f"\n🔍 Step 9: Getting order details for {order_number}...")
    response = requests.get(f"{BASE_URL}/api/orders/{order_number}/", headers=headers)
    if response.status_code == 200:
        order_detail = response.json()
        print(f"   ✅ Order found")
        print(f"   📧 Email: {order_detail.get('email')}")
        print(f"   📍 Shipping: {order_detail.get('address')}, {order_detail.get('city')}")
        print(f"   📦 Items: {len(order_detail.get('items', []))}")
        print(f"   💰 Subtotal: ${order_detail.get('subtotal')}")
        print(f"   💰 Discount: ${order_detail.get('discount_total')}")
        print(f"   💰 Total: ${order_detail.get('total')}")
    else:
        print(f"   ❌ Failed: {response.status_code}")

# Step 10: Test order cancellation (only if order is still pending)
print("\n❌ Step 10: Testing order cancellation...")
response = requests.post(f"{BASE_URL}/api/orders/{order_number}/cancel/", headers=headers)
if response.status_code == 200:
    result = response.json()
    print(f"   ✅ {result.get('message')}")
else:
    print(f"   ⚠️ Could not cancel order: {response.status_code}")
    if response.status_code == 400:
        print(f"   Response: {response.json()}")

print("\n" + "=" * 70)
print("✅ ORDER API TESTING COMPLETE!")
print("=" * 70)