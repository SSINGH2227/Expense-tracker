import requests
import json

# Test login to see what response is being sent
url = "http://localhost:8000/auth/login"
data = {
    "username": "test@example.com",
    "password": "password123"
}

response = requests.post(url, data=data)
print("Status Code:", response.status_code)
print("\nFull Response Text:", response.text)
print("\nParsed JSON:")
print(json.dumps(response.json(), indent=2))
