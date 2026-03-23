#!/usr/bin/env python
"""Test .env file loading"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Get the backend directory
backend_dir = Path(__file__).resolve().parent
env_path = backend_dir / '.env'

print("=" * 60)
print("Testing .env File Loading")
print("=" * 60)

print(f"\n1. Looking for .env file at: {env_path}")
print(f"   File exists: {env_path.exists()}")

if env_path.exists():
    print("\n2. .env file content (first 10 lines):")
    with open(env_path, 'r') as f:
        lines = f.readlines()[:10]
        for line in lines:
            if 'SECRET' not in line and 'PASSWORD' not in line:
                print(f"   {line.strip()}")
else:
    print("   ❌ .env file not found!")
    print("   Please create .env file in the backend directory")

print("\n3. Loading .env with load_dotenv()...")
load_dotenv(env_path)

print("\n4. Environment variables loaded:")
print(f"   RAZORPAY_KEY_ID: {os.getenv('RAZORPAY_KEY_ID', 'NOT SET')}")
print(f"   RAZORPAY_KEY_SECRET: {os.getenv('RAZORPAY_KEY_SECRET', 'NOT SET')[:10] + '...' if os.getenv('RAZORPAY_KEY_SECRET') else 'NOT SET'}")
print(f"   RAZORPAY_CURRENCY: {os.getenv('RAZORPAY_CURRENCY', 'NOT SET')}")

print("\n" + "=" * 60)

if os.getenv('RAZORPAY_KEY_ID') and os.getenv('RAZORPAY_KEY_ID') != 'rzp_test_xxxxxxxxxxxxxx':
    print("✅ .env file loaded successfully with actual keys!")
else:
    print("❌ .env file not loading correctly. Please check:")
    print("   1. File is named '.env' (with dot)")
    print("   2. File is in the backend directory")
    print("   3. No quotes around values")
    print("   4. No spaces around = sign")
    print("   5. Values are correct")