import asyncio
from database import get_database
from auth import verify_password
import sys

async def check_login():
    db = await get_database()
    email = "test@example.com"
    password = "password123"
    
    print(f"Checking user: {email}")
    user = await db["users"].find_one({"email": email})
    
    if not user:
        print("User NOT found in database.")
        return
        
    print(f"User found: {user['_id']}")
    print(f"Stored Hash: {user['hashed_password']}")
    
    is_valid = verify_password(password, user["hashed_password"])
    if is_valid:
        print("SUCCESS: Password verified correctly.")
    else:
        print("FAILURE: Password verification failed.")
        
        # Debug hash generation
        from auth import get_password_hash
        new_hash = get_password_hash(password)
        print(f"New hash of '{password}': {new_hash}")
        print("If the new hash works and the old one doesn't, re-seeding might be needed.")

if __name__ == "__main__":
    try:
        asyncio.run(check_login())
    except Exception as e:
        print(f"Error: {e}")
