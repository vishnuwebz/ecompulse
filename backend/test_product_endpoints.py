#!/usr/bin/env python
"""Test all product API endpoints"""

import requests
import json

BASE_URL = "http://127.0.0.1:8000"
print("=" * 70)
print("🛍️  PRODUCT API ENDPOINT TESTING")
print("=" * 70)


def get_data(response):
    """Extract data from response (handles both paginated and non-paginated)"""
    if isinstance(response, dict):
        if 'results' in response:
            return response['results']
        return response
    return response


# 1. Get all categories
print("\n1️⃣ GET /api/products/categories/")
response = requests.get(f"{BASE_URL}/api/products/categories/")
if response.status_code == 200:
    data = response.json()
    # Handle both paginated and non-paginated responses
    if isinstance(data, dict) and 'results' in data:
        categories = data['results']
        print(f"   ✅ Found {data.get('count', len(categories))} categories (paginated)")
    else:
        categories = data
        print(f"   ✅ Found {len(categories)} categories")

    for cat in categories[:5]:
        print(f"      - {cat['name']}: {cat.get('product_count', 0)} products")
else:
    print(f"   ❌ Failed: {response.status_code}")

# 2. Get featured products
print("\n2️⃣ GET /api/products/featured/")
response = requests.get(f"{BASE_URL}/api/products/featured/")
if response.status_code == 200:
    products = response.json()
    print(f"   ✅ Found {len(products)} featured products")
else:
    print(f"   ❌ Failed: {response.status_code}")

# 3. Get all products (check pagination)
print("\n3️⃣ GET /api/products/")
response = requests.get(f"{BASE_URL}/api/products/")
if response.status_code == 200:
    data = response.json()
    print(f"   ✅ Total products: {data.get('count', 0)}")
    print(f"   ✅ Results on page 1: {len(data.get('results', []))}")
    print(f"   ✅ Next page: {data.get('next', 'None')}")
else:
    print(f"   ❌ Failed: {response.status_code}")

# 4. Filter by category (laptops)
print("\n4️⃣ GET /api/products/?category__slug=laptops")
response = requests.get(f"{BASE_URL}/api/products/?category__slug=laptops")
if response.status_code == 200:
    data = response.json()
    products = data.get('results', data) if isinstance(data, dict) else data
    print(f"   ✅ Found {data.get('count', len(products)) if isinstance(data, dict) else len(products)} laptops")
    for product in products[:3]:
        print(f"      - {product['name']}: ${product['price']}")
else:
    print(f"   ❌ Failed: {response.status_code}")

# 5. Search products
print("\n5️⃣ GET /api/products/?search=phone")
response = requests.get(f"{BASE_URL}/api/products/?search=phone")
if response.status_code == 200:
    data = response.json()
    print(f"   ✅ Found {data.get('count', 0)} products with 'phone'")
else:
    print(f"   ❌ Failed: {response.status_code}")

# 6. Price range filter
print("\n6️⃣ GET /api/products/?min_price=100&max_price=300")
response = requests.get(f"{BASE_URL}/api/products/?min_price=100&max_price=300")
if response.status_code == 200:
    data = response.json()
    print(f"   ✅ Found {data.get('count', 0)} products in $100-$300 range")
else:
    print(f"   ❌ Failed: {response.status_code}")

# 7. Advanced search
print("\n7️⃣ GET /api/products/search/?q=laptop")
response = requests.get(f"{BASE_URL}/api/products/search/?q=laptop")
if response.status_code == 200:
    data = response.json()
    print(f"   ✅ Found {data['count']} products matching 'laptop'")
    for product in data['results'][:3]:
        print(f"      - {product['name']}")
else:
    print(f"   ❌ Failed: {response.status_code}")

# 8. Get single product (first product from list)
print("\n8️⃣ GET /api/products/[slug]/")
# First get a product to get its slug
response = requests.get(f"{BASE_URL}/api/products/")
if response.status_code == 200:
    data = response.json()
    products = data.get('results', [])
    if products:
        first_product = products[0]
        slug = first_product['slug']
        response = requests.get(f"{BASE_URL}/api/products/{slug}/")
        if response.status_code == 200:
            product = response.json()
            print(f"   ✅ Product details for: {product['name']}")
            print(f"      - Price: ${product['price']}")
            # Handle both nested category object and category_id
            if product.get('category'):
                if isinstance(product['category'], dict):
                    print(f"      - Category: {product['category'].get('name', 'N/A')}")
                else:
                    print(f"      - Category ID: {product['category']}")
            print(f"      - Stock: {product['stock']}")
        else:
            print(f"   ❌ Failed: {response.status_code}")

print("\n" + "=" * 70)
print("✅ PRODUCT API TESTING COMPLETE!")
print("=" * 70)