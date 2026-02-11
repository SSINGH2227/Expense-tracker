import requests

# Test login to see what response is being sent
url = "http://localhost:8000/auth/login"
data = {
    "username": "test@example.com",
    "password": "password123"
}

response = requests.post(url, data=data)
print("Status Code:", response.status_code)
json_response = response.json()
print("Full Name:", json_response.get("full_name"))
print("Keys:", list(json_response.keys()))
