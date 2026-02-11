from fastapi import APIRouter, Depends, HTTPException, status, Body
from fastapi.security import OAuth2PasswordRequestForm
from typing import List
from datetime import timedelta
from models import UserCreate, UserInDB, Token, TransactionCreate, TransactionInDB
from database import get_database
from auth import get_password_hash, verify_password, create_access_token, get_current_user, ACCESS_TOKEN_EXPIRE_MINUTES

router = APIRouter()

@router.get("/version")
async def version():
    return {"version": "1.0.1"}

@router.post("/auth/register", response_model=Token)
async def register(user: UserCreate, db = Depends(get_database)):
    # Check if user exists
    existing_user = await db["users"].find_one({"email": user.email})
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    hashed_password = get_password_hash(user.password)
    user_in_db = UserInDB(**user.dict(), hashed_password=hashed_password)
    
    await db["users"].insert_one(user_in_db.dict())
    
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.email}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer", "full_name": user.full_name}

@router.post("/auth/login")
async def login(form_data: OAuth2PasswordRequestForm = Depends(), db = Depends(get_database)):
    print("DEBUG: Login endpoint hit")
    user = await db["users"].find_one({"email": form_data.username})
    if not user or not verify_password(form_data.password, user["hashed_password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user["email"]}, expires_delta=access_token_expires
    )
    full_name = user.get("full_name", "Unknown")
    response_data = {"access_token": access_token, "token_type": "bearer", "full_name": full_name}
    print(f"DEBUG: Login response data: {response_data}")
    return response_data

@router.get("/dashboard/summary")
async def get_dashboard_summary(current_user: dict = Depends(get_current_user), db = Depends(get_database)):
    # Aggregation for total income, expenses
    pipeline = [
        {"$match": {"user_id": str(current_user["_id"])}},
        {"$group": {
            "_id": "$type",
            "total": {"$sum": "$amount"}
        }}
    ]
    cursor = db["transactions"].aggregate(pipeline)
    totals = {doc["_id"]: doc["total"] for doc in await cursor.to_list(length=100)}
    
    total_income = totals.get("income", 0)
    total_expenses = totals.get("expense", 0)
    balance = total_income - total_expenses
    
    # Category breakdown for donut chart
    category_pipeline = [
        {"$match": {"user_id": str(current_user["_id"]), "type": "expense"}},
        {"$group": {
            "_id": "$category",
            "total": {"$sum": "$amount"}
        }}
    ]
    cursor = db["transactions"].aggregate(category_pipeline)
    categories = await cursor.to_list(length=100)
    # Format for chart: labels and data
    chart_data = {
        "labels": [c["_id"] for c in categories],
        "data": [c["total"] for c in categories]
    }
    
    return {
        "income": total_income,
        "expenses": total_expenses,
        "balance": balance,
        "chart_data": chart_data
    }

@router.post("/transactions", response_model=TransactionInDB)
async def create_transaction(transaction: TransactionCreate, current_user: dict = Depends(get_current_user), db = Depends(get_database)):
    transaction_in_db = TransactionInDB(**transaction.dict(), user_id=str(current_user["_id"]))
    new_transaction = await db["transactions"].insert_one(transaction_in_db.dict())
    return transaction_in_db

@router.get("/transactions", response_model=List[TransactionInDB])
async def get_transactions(current_user: dict = Depends(get_current_user), db = Depends(get_database)):
    cursor = db["transactions"].find({"user_id": str(current_user["_id"])}).sort("date", -1)
    return await cursor.to_list(length=100)
