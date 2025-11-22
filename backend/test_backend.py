import asyncio
import aiohttp
import json
from pathlib import Path

async def test_backend():
    """Test the backend API endpoints"""
    base_url = "http://localhost:8000/api/v1"
    
    print("🚀 Testing AI Children Drawing Backend...")
    
    # Test health check
    async with aiohttp.ClientSession() as session:
        try:
            # Test health endpoint
            print("\n1. Testing health check...")
            async with session.get(f"http://localhost:8000/health") as response:
                if response.status == 200:
                    data = await response.json()
                    print(f"✅ Health check passed: {data}")
                else:
                    print(f"❌ Health check failed: {response.status}")
            
            # Test auth endpoints
            print("\n2. Testing auth endpoints...")
            auth_data = {
                "phone": "13800138000",
                "sms_code": "123456"
            }
            
            async with session.post(f"{base_url}/auth/login", json=auth_data) as response:
                if response.status in [200, 400, 422]:  # Expected responses
                    data = await response.json()
                    print(f"✅ Auth test completed: {data}")
                else:
                    print(f"❌ Auth test failed: {response.status}")
            
            # Test drawings endpoints
            print("\n3. Testing drawings endpoints...")
            async with session.get(f"{base_url}/drawings") as response:
                if response.status == 200:
                    data = await response.json()
                    print(f"✅ Drawings list test passed: {data}")
                else:
                    print(f"❌ Drawings list test failed: {response.status}")
            
            print("\n🎉 Backend API tests completed!")
            
        except aiohttp.ClientError as e:
            print(f"❌ Connection error: {e}")
            print("Make sure the backend server is running on localhost:8000")
        except Exception as e:
            print(f"❌ Test error: {e}")

if __name__ == "__main__":
    asyncio.run(test_backend())