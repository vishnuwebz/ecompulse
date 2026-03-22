#!/usr/bin/env python
"""Test Cart API endpoints"""

import requests
import json

BASE_URL = "http://127.0.0.1:8000"
print("=" * 70)
print("🛒 SHOPPING CART API TESTING")
print("=" * 70)

# First, get a product ID to add to cart
print("\n📦 Fetching a product...")
response = requests.get(f"{BASE_URL}/api/products/")
if response.status_code == 200:
    data = response.json()
    products = data.get('results', [])
    if products:
        product_id = products[0]['id']
        product_name = products[0]['name']
        print(f"   ✅ Using product: {product_name} (ID: {product_id})")
    else:
        print("   ❌ No products found")
        exit()
else:
    print(f"   ❌ Failed to fetch products: {response.status_code}")
    exit()

# 1. Get empty cart
print("\n1️⃣ GET /api/cart/ (Empty cart)")
response = requests.get(f"{BASE_URL}/api/cart/")
if response.status_code == 200:
    cart = response.json()
    print(f"   ✅ Cart has {cart.get('total_items', 0)} items")
else:
    print(f"   ❌ Failed: {response.status_code}")

# 2. Add item to cart
print(f"\n2️⃣ POST /api/cart/add/ (Add {product_name})")
add_data = {
    "product_id": product_id,
    "quantity": 2
}
response = requests.post(f"{BASE_URL}/api/cart/add/", json=add_data)
if response.status_code == 200:
    cart = response.json()
    print(f"   ✅ Added to cart!")
    print(f"   📊 Cart total items: {cart.get('total_items', 0)}")
    print(f"   💰 Subtotal: ${cart.get('subtotal', 0)}")
    print(f"   💰 Total after discount: ${cart.get('total', 0)}")

    # Get item ID for later
    if cart.get('items'):
        item_id = cart['items'][0]['id']
        print(f"   🆔 Item ID: {item_id}")
else:
    print(f"   ❌ Failed: {response.status_code}")
    print(f"   Response: {response.json()}")

# 3. Get cart details
print("\n3️⃣ GET /api/cart/ (After adding)")
response = requests.get(f"{BASE_URL}/api/cart/")
if response.status_code == 200:
    cart = response.json()
    print(f"   ✅ Cart has {cart.get('total_items', 0)} items")
    print(f"   📊 Items:")
    for item in cart.get('items', []):
        print(
            f"      - {item['product_detail']['name']}: {item['quantity']} x ${item['unit_price']} = ${item['subtotal']}")
    print(f"   💰 Subtotal: ${cart.get('subtotal', 0)}")
    print(f"   💰 Discount: ${cart.get('discount_total', 0)}")
    print(f"   💰 Total: ${cart.get('total', 0)}")

# 4. Update item quantity
if 'item_id' in locals():
    print(f"\n4️⃣ PUT /api/cart/item/{item_id}/ (Update quantity to 3)")
    update_data = {"quantity": 3}
    response = requests.put(f"{BASE_URL}/api/cart/item/{item_id}/", json=update_data)
    if response.status_code == 200:
        cart = response.json()
        print(f"   ✅ Updated! New quantity: {cart['items'][0]['quantity'] if cart.get('items') else 'N/A'}")
        print(f"   💰 New total: ${cart.get('total', 0)}")
    else:
        print(f"   ❌ Failed: {response.status_code}")

# 5. Add another item
print("\n5️⃣ POST /api/cart/add/ (Add second product)")
# Get a different product
for product in products[1:]:
    if product['id'] != product_id:
        second_product_id = product['id']
        second_product_name = product['name']
        break

add_data = {"product_id": second_product_id, "quantity": 1}
response = requests.post(f"{BASE_URL}/api/cart/add/", json=add_data)
if response.status_code == 200:
    cart = response.json()
    print(f"   ✅ Added {second_product_name}!")
    print(f"   📊 Total items: {cart.get('total_items', 0)}")
    print(f"   💰 Total: ${cart.get('total', 0)}")
else:
    print(f"   ❌ Failed: {response.status_code}")

# 6. Remove item
if 'item_id' in locals():
    print(f"\n6️⃣ DELETE /api/cart/remove/{item_id}/ (Remove first item)")
    response = requests.delete(f"{BASE_URL}/api/cart/remove/{item_id}/")
    if response.status_code == 200:
        cart = response.json()
        print(f"   ✅ Removed! Now {cart.get('total_items', 0)} items in cart")
    else:
        print(f"   ❌ Failed: {response.status_code}")

# 7. Clear cart
print("\n7️⃣ DELETE /api/cart/ (Clear all items)")
response = requests.delete(f"{BASE_URL}/api/cart/")
if response.status_code == 204:
    print("   ✅ Cart cleared successfully!")
else:
    print(f"   ❌ Failed: {response.status_code}")

# 8. Verify cart is empty
print("\n8️⃣ GET /api/cart/ (Verify empty)")
response = requests.get(f"{BASE_URL}/api/cart/")
if response.status_code == 200:
    cart = response.json()
    print(f"   ✅ Cart is empty: {cart.get('total_items', 0)} items")
else:
    print(f"   ❌ Failed: {response.status_code}")

print("\n" + "=" * 70)
print("✅ SHOPPING CART API TESTING COMPLETE!")
print("=" * 70)