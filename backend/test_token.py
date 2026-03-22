#!/usr/bin/env python
"""Simple token test"""

import requests

BASE_URL = "http://127.0.0.1:8000"

# Login
print("1. Logging in...")
response = requests.post(f"{BASE_URL}/api/auth/login/", json={
    "email": "test@example.com",
    "password": "Test@12345"
})

if response.status_code == 200:
    token = response.json().get('access_token')
    print(f"✅ Got token: {token[:50]}...")

    # Test token
    print("\n2. Testing token...")
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(f"{BASE_URL}/api/auth/user/", headers=headers)

    if response.status_code == 200:
        print(f"✅ Token works! User: {response.json().get('email')}")
    else:
        print(f"❌ Token failed: {response.status_code}")
        print(f"Response: {response.json()}")
else:
    print(f"❌ Login failed: {response.status_code}")
    print(f"Response: {response.json()}")