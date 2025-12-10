import requests

BASE_URL = "http://localhost:8001"

def test_diplora():
    print("🧪 Testing DipLora API...\n")
    
    # Test home endpoint
    response = requests.get(f"{BASE_URL}/")
    data = response.json()
    
    print(f"✅ Platform: {data.get('message', 'N/A')}")
    print(f"✅ Description: {data.get('description', 'N/A')}")
    
    # Test topics
    response = requests.get(f"{BASE_URL}/topics")
    topics = response.json()
    print(f"\n📚 Available Topics: {topics.get('total_topics', 0)}")
    
    # Test digital literacy endpoint
    response = requests.get(f"{BASE_URL}/digital-literacy")
    digital = response.json()
    print(f"\n🎯 Focus Area: {digital.get('focus', 'N/A')}")
    
    print("\n🚀 DipLora is ready!")

if __name__ == "__main__":
    test_diplora()