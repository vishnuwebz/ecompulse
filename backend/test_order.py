#!/usr/bin/env python
"""Test Order API endpoints"""

import requests
import json

BASE_URL = "http://127.0.0.1:8000"
print("=" * 70)
print("📦 ORDER & CHECKOUT API TESTING")
print("=" * 70)

# First, login to get token
print("\n🔐 Logging in...")
login_data = {
    "email": "test@example.com",
    "password": "Test@12345"
}
response = requests.post(f"{BASE_URL}/api/auth/login/", json=login_data)

if response.status_code == 200:
    token = response.json().get('access_token')
    headers = {"Authorization": f"Bearer {token}"}
    print("   ✅ Login successful")
else:
    print("   ❌ Login failed. Creating test user...")
    # Try to register a new user
    register_data = {
        "username": "testuser",
        "email": "test@example.com",
        "password1": "Test@12345",
        "password2": "Test@12345",
        "first_name": "Test",
        "last_name": "User"
    }
    response = requests.post(f"{BASE_URL}/api/auth/registration/", json=register_data)
    if response.status_code == 201:
        print("   ✅ Test user created successfully")
        # Login again
        response = requests.post(f"{BASE_URL}/api/auth/login/", json=login_data)
        if response.status_code == 200:
            token = response.json().get('access_token')
            headers = {"Authorization": f"Bearer {token}"}
            print("   ✅ Login successful after registration")
        else:
            print("   ❌ Still cannot login")
            exit()
    else:
        print(f"   ❌ Registration failed: {response.json()}")
        exit()

# 1. Check if cart has items, if not, add some
print("\n1️⃣ Checking cart...")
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
                exit()
        else:
            print(f"   ❌ Failed to fetch products: {products_response.status_code}")
            exit()
    else:
        print("   ✅ Cart already has items")

# 2. View cart after adding
print("\n2️⃣ Viewing cart...")
response = requests.get(f"{BASE_URL}/api/cart/", headers=headers)
if response.status_code == 200:
    cart = response.json()
    print(f"   📊 Total items: {cart.get('total_items', 0)}")
    print(f"   💰 Subtotal: ${cart.get('subtotal', 0)}")
    print(f"   💰 Total: ${cart.get('total', 0)}")
    print(f"   📦 Items:")
    for item in cart.get('items', []):
        print(
            f"      - {item['product_detail']['name']}: {item['quantity']} x ${item['unit_price']} = ${item['subtotal']}")
else:
    print(f"   ❌ Failed: {response.status_code}")

# 3. Create payment intent
print("\n3️⃣ Creating Stripe Payment Intent...")
response = requests.post(f"{BASE_URL}/api/orders/create-payment-intent/", headers=headers)
if response.status_code == 200:
    payment_data = response.json()
    client_secret = payment_data.get('client_secret')
    payment_intent_id = payment_data.get('payment_intent_id')
    print(f"   ✅ Payment intent created")
    print(f"   🔑 Client Secret: {client_secret[:50]}..." if client_secret else "   🔑 No client secret")
else:
    print(f"   ❌ Failed: {response.status_code}")
    print(f"   Response: {response.json()}")

# 4. Checkout
print("\n4️⃣ Creating order...")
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
    print(f"   ✅ Order created: {order_number}")
    print(f"   🆔 Order ID: {order_id}")
    print(f"   💰 Total: ${order.get('total')}")
    print(f"   📍 Status: {order.get('order_status')}")
    print(f"   💳 Payment Status: {order.get('payment_status')}")
    print(f"   📦 Items: {len(order.get('items', []))}")
else:
    print(f"   ❌ Failed: {response.status_code}")
    print(f"   Response: {response.json()}")
    exit()

# 5. Confirm payment (simulate with Stripe test mode)
if 'payment_intent_id' in locals() and payment_intent_id:
    print("\n5️⃣ Confirming payment...")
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
            print(f"   ⚠️ Payment confirmation: {result.get('error')}")
    else:
        print(f"   ❌ Failed: {response.status_code}")

# 6. Get order list
print("\n6️⃣ Getting order list...")
response = requests.get(f"{BASE_URL}/api/orders/", headers=headers)
if response.status_code == 200:
    orders = response.json()
    print(f"   ✅ Found {len(orders)} orders")
    for order in orders[:3]:
        print(f"      - {order['order_number']}: ${order['total']} ({order['order_status']})")
else:
    print(f"   ❌ Failed: {response.status_code}")

# 7. Get order details
if 'order_number' in locals():
    print(f"\n7️⃣ Getting order details for {order_number}...")
    response = requests.get(f"{BASE_URL}/api/orders/{order_number}/", headers=headers)
    if response.status_code == 200:
        order_detail = response.json()
        print(f"   ✅ Order found")
        print(f"   📧 Email: {order_detail.get('email')}")
        print(f"   📍 Shipping: {order_detail.get('address')}, {order_detail.get('city')}")
        print(f"   📦 Items: {len(order_detail.get('items', []))}")
        print(f"   💰 Subtotal: ${order_detail.get('subtotal')}")
        print(f"   💰 Total: ${order_detail.get('total')}")
    else:
        print(f"   ❌ Failed: {response.status_code}")

# 8. Test order cancellation
print("\n8️⃣ Testing order cancellation...")
response = requests.post(f"{BASE_URL}/api/orders/{order_number}/cancel/", headers=headers)
if response.status_code == 200:
    result = response.json()
    print(f"   ✅ {result.get('message')}")
else:
    print(f"   ⚠️ Could not cancel: {response.status_code}")

print("\n" + "=" * 70)
print("✅ ORDER API TESTING COMPLETE!")
print("=" * 70)