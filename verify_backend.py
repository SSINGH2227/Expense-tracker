import requests
import sys

BASE_URL = "http://localhost:8000"

def run_verification():
    print("Starting verification...")
    
    # 1. Register
    email = "test@example.com"
    password = "password123"
    payload = {
        "email": email,
        "full_name": "Test User",
        "password": password
    }
    
    # Register might fail if user exists, so we try login too
    print("Registering...")
    response = requests.post(f"{BASE_URL}/auth/register", json=payload)
    if response.status_code == 200:
        print("Registration successful")
        token = response.json().get("access_token")
    elif response.status_code == 400 and "already registered" in response.text:
        print("User already registered, logging in...")
        # Login
        response = requests.post(f"{BASE_URL}/auth/login", data={"username": email, "password": password})
        if response.status_code == 200:
            token = response.json().get("access_token")
            print("Login successful")
        else:
            print(f"Login failed: {response.text}")
            sys.exit(1)
    else:
        print(f"Registration failed: {response.text}")
        sys.exit(1)

    headers = {"Authorization": f"Bearer {token}"}
    
    # 2. Add Transaction
    print("Adding transaction...")
    trans_payload = {
        "amount": 100.50,
        "category": "Food",
        "type": "expense",
        "description": "Lunch"
    }
    resp = requests.post(f"{BASE_URL}/transactions", json=trans_payload, headers=headers)
    if resp.status_code == 200:
        print("Transaction added")
    else:
        print(f"Failed to add transaction: {resp.text}")

    # 3. Get Dashboard
    print("Fetching dashboard...")
    resp = requests.get(f"{BASE_URL}/dashboard/summary", headers=headers)
    if resp.status_code == 200:
        data = resp.json()
        print(f"Dashboard Data: {data}")
        assert "income" in data
        assert "expenses" in data
        assert "balance" in data
        assert "chart_data" in data
        print("Verification PASSED!")
    else:
        print(f"Failed to get dashboard: {resp.text}")
        sys.exit(1)

if __name__ == "__main__":
    run_verification()
