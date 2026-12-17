from motor.motor_asyncio import AsyncIOMotorClient
from app.core.config import settings

client = AsyncIOMotorClient(settings.MONGODB_URL)
db = client[settings.DATABASE_NAME]

def get_user_collection():
    return db["users"]

def get_product_collection():
    return db["products"]


def get_order_collection():
    return db["orders"]

async def create_indexes():
    product_collection = get_product_collection()
    await product_collection.create_index("name")
    await product_collection.create_index("category")