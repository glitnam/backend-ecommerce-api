from datetime import datetime, timedelta
from passlib.context import CryptContext
import jwt

SECRET_KEY = "YOUR_SUPER_SECRET_KEY_FOR_JWT_TOKEN_SHOULD_BE_LONG"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# 👉 ĐẢM BẢO CÓ HÀM NÀY
def hash_password(password: str) -> str:
    return pwd_context.hash(password)

# 👉 ĐẢM BẢO CÓ HÀM NÀY
def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

# 👉 ĐẢM BẢO CÓ HÀM NÀY
def create_access_token(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
