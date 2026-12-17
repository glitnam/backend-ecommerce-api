from fastapi import APIRouter, HTTPException, status
from app.schemas.user import RegisterRequest, LoginRequest, UserResponse, TokenResponse
from app.core.security import hash_password, verify_password, create_access_token
from app.db.session import get_user_collection

router = APIRouter(prefix="/auth", tags=["Authentication"])

db_users = {} 

@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(data: RegisterRequest):
    user_collection = get_user_collection()


    existing_user = await user_collection.find_one({"email": data.email})
    if existing_user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email nay da ton tai")
    
    hashed_pwd = hash_password(data.password)
    user_document={
        "username": data.username,
        "email": data.email,
        "password_hash": hashed_pwd,
        "full_name": data.full_name,
        "role": "customer"
    }
    await user_collection.insert_one(user_document)
    return  {
        "username": data.username,
        "email": data.email
    }



@router.post("/login", response_model=TokenResponse)
async def login(data: LoginRequest):
    user_collection = get_user_collection()

    user = await user_collection.find_one({"email": data.email})
    stored_hash = user.get("password_hash") if user else None   
    print("DEBUG:", "user=", bool(user), "has_hash=", bool(stored_hash))
    if not user or not stored_hash or not verify_password(data.password, stored_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email hoac mat khau khong dung",
        )
    
    access_token = create_access_token(data={"sub": user["email"],"role": user.get("role", "customer")})
    return {"access_token": access_token, "token_type": "bearer"}


@router.get("/user")
async def get_all_user():
    users_list = [{"username": users["username"],"email": users["email"]} for users in db_users.values()]
    return {"total_users": len(users_list), "data": users_list}
