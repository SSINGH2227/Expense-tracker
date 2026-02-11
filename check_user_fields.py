import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from database import MONGO_URL

async def check_user():
    client = AsyncIOMotorClient(MONGO_URL)
    db = client["expense_tracker"]
    
    # Find the test user
    user = await db["users"].find_one({"email": "test@example.com"})
    
    if user:
        print("User found:")
        print(f"Email: {user.get('email')}")
        print(f"Full Name: {user.get('full_name')}")
        print(f"Has full_name field: {'full_name' in user}")
        print("\nAll fields in user document:")
        for key in user.keys():
            print(f"  - {key}: {user[key]}")
    else:
        print("User not found!")
    
    client.close()

asyncio.run(check_user())
