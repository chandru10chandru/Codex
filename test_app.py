import asyncio
import httpx
import json

async def test_codex_api():
    """Test the main features of Codex API"""
    base_url = "http://localhost:8000"
    async with httpx.AsyncClient() as client:
        print("\n🚀 Testing Codex API...")
        
        # 1. Health Check
        print("\n1. Testing Health Check...")
        resp = await client.get(f"{base_url}/health")
        print(f"Health Check Response: {resp.json()}")
        
        # 2. User Signup
        print("\n2. Testing User Signup...")
        signup_data = {
            "username": "testuser",
            "email": "test@example.com",
            "password": "testpass123",
            "full_name": "Test User"
        }
        resp = await client.post(f"{base_url}/auth/signup", json=signup_data)
        print(f"Signup Response: {resp.json()}")
        
        # 3. User Login
        print("\n3. Testing Login...")
        login_data = {
            "username": "test@example.com",  # using email as username
            "password": "testpass123"
        }
        resp = await client.post(f"{base_url}/auth/login", data=login_data)
        token_data = resp.json()
        print(f"Login Response: {token_data}")
        
        # Get auth header for subsequent requests
        headers = {
            "Authorization": f"Bearer {token_data['access_token']}"
        }
        
        # 4. Upload Sample Code
        print("\n4. Testing Code Upload...")
        test_code = """
def calculate_fibonacci(n: int) -> int:
    \"\"\"Calculate the nth Fibonacci number.\"\"\"
    if n <= 1:
        return n
    return calculate_fibonacci(n-1) + calculate_fibonacci(n-2)

def generate_sequence(length: int) -> list:
    \"\"\"Generate Fibonacci sequence of given length.\"\"\"
    return [calculate_fibonacci(i) for i in range(length)]
        """
        files = {
            "file": ("test.py", test_code.encode(), "text/plain")
        }
        resp = await client.post(f"{base_url}/upload/text", headers=headers, files=files)
        print(f"Upload Response: {resp.json()}")
        
        # 5. Test Query
        print("\n5. Testing Code Query...")
        query_data = {
            "query": "How does the Fibonacci sequence generation work in this code?"
        }
        resp = await client.post(f"{base_url}/query", headers=headers, json=query_data)
        print("\nQuery Response:")
        print(json.dumps(resp.json(), indent=2))

if __name__ == "__main__":
    asyncio.run(test_codex_api())