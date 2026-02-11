from auth import get_password_hash

try:
    print("Hashing 'test'...")
    h = get_password_hash("test")
    print(f"Hashed: {h}")
    
    print("Hashing 'password123'...")
    h2 = get_password_hash("password123")
    print(f"Hashed: {h2}")
except Exception as e:
    print(f"Error: {e}")
