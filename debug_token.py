import requests
import json

BACKEND_URL = "http://localhost:8000"

# Register and login
response = requests.post(
    f"{BACKEND_URL}/api/auth/register",
    json={
        "email": "debug@test.com",
        "password": "Test123!@#",
        "full_name": "Debug User"
    }
)
print("Registration:", response.status_code)

# Login
response = requests.post(
    f"{BACKEND_URL}/api/auth/login",
    json={"email": "debug@test.com", "password": "Test123!@#"}
)
print("Login:", response.status_code)
data = response.json()
print("Token:", data)

# Try to access /me
token = data.get("access_token")
response = requests.get(
    f"{BACKEND_URL}/api/auth/me",
    headers={"Authorization": f"Bearer {token}"}
)
print("\n/me endpoint:")
print("Status:", response.status_code)
print("Response:", response.text)

# Decode the token locally
from jose import jwt
SECRET_KEY = "your-super-secret-key-change-this-in-production-8a9b7c6d5e4f3a2b1c0d9e8f7a6b5c4d3e2f1a0b9c8d7e6f5a4b3c2d1e0f9a8b7c6d5e4f3"
payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
print("\nDecoded payload:", payload)
