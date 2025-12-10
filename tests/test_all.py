
# test_all.py - Simple Test Script
import requests

print("🧪 Starting DipLora API Tests...")
print("=" * 50)

# API URL
BASE_URL = "http://localhost:8001"

# Test endpoints
tests = [
    ("Homepage", "/"),
    ("Health Check", "/health"),
    ("All Questions", "/questions"),
    ("Computer Questions", "/questions/computer"),
    ("Topics", "/topics"),
    ("AI Test", "/ai/test"),
]

print(f"Testing {len(tests)} endpoints...\n")

passed = 0
failed = 0

for name, endpoint in tests:
    print(f"📋 {name}: {endpoint}")
    
    try:
        # Send GET request
        response = requests.get(BASE_URL + endpoint, timeout=5)
        
        if response.status_code == 200:
            print(f"   ✅ Status: {response.status_code} - PASSED")
            passed += 1
        else:
            print(f"   ❌ Status: {response.status_code} - FAILED")
            failed += 1
            
    except requests.exceptions.ConnectionError:
        print(f"   ❌ Error: Cannot connect to server!")
        print(f"   💡 Make sure server is running: python main.py")
        failed += 1
    except Exception as e:
        print(f"   ❌ Error: {str(e)[:50]}")
        failed += 1
    
    print()

# Results
print("=" * 50)
print(f"📊 RESULTS: {passed} passed, {failed} failed")

if failed == 0:
    print("🎉 ALL TESTS PASSED!")
else:
    print("⚠️ Some tests failed. Check above for errors.")

print(f"\n🌐 API Docs: {BASE_URL}/docs")
print(f"🏠 Homepage: {BASE_URL}/")