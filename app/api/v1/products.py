from datetime import datetime, timezone
from bson import ObjectId
from bson.errors import InvalidId
from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.api.v1.deps import require_admin
from app.db.session import get_product_collection
from app.schemas.product import ProductCreate, ProductResponse, ProductUpdate

router = APIRouter(prefix="/products", tags=["Products"])


def _serialize_product(doc: dict) -> dict:
    return {
        "id": str(doc["_id"]),
        "name": doc.get("name", ""),
        "description": doc.get("description"),
        "price": doc.get("price", 0),
        "stock": doc.get("stock", 0),
        "category": doc.get("category", ""),
    }


def _parse_object_id(product_id: str) -> ObjectId:
    try:
        return ObjectId(product_id)
    except InvalidId:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="product_id khong hop le",
        )


@router.post(
    "/",
    response_model=ProductResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_product(
    data: ProductCreate,
    admin: dict = Depends(require_admin),
):
    product_collection = get_product_collection()
    new_product = data.model_dump()
    new_product["created_at"] = datetime.now(timezone.utc)

    result = await product_collection.insert_one(new_product)
    new_product["_id"] = result.inserted_id
    return _serialize_product(new_product)


@router.get("/", response_model=list[ProductResponse])
async def get_products(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    category: str | None = None,
):
    product_collection = get_product_collection()
    query: dict = {}
    if category:
        query["category"] = category

    cursor = product_collection.find(query).skip(skip).limit(limit)
    products = await cursor.to_list(length=limit)
    return [_serialize_product(doc) for doc in products]


@router.get("/{product_id}", response_model=ProductResponse)
async def get_product_by_id(product_id: str):
    product_collection = get_product_collection()
    oid = _parse_object_id(product_id)

    doc = await product_collection.find_one({"_id": oid})
    if not doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Khong tim thay san pham",
        )
    return _serialize_product(doc)


@router.put("/{product_id}", response_model=ProductResponse)
async def update_product(
    product_id: str,
    data: ProductUpdate,
    admin: dict = Depends(require_admin),
):
    product_collection = get_product_collection()
    oid = _parse_object_id(product_id)

    update_data = data.model_dump(exclude_unset=True)
    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Khong co truong nao de cap nhat",
        )
    update_data["updated_at"] = datetime.now(timezone.utc)

    result = await product_collection.update_one({"_id": oid}, {"$set": update_data})
    if result.matched_count == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Khong tim thay san pham",
        )

    doc = await product_collection.find_one({"_id": oid})
    return _serialize_product(doc)


@router.delete("/{product_id}", status_code=status.HTTP_200_OK)
async def delete_product(
    product_id: str,
    admin: dict = Depends(require_admin),
):
    product_collection = get_product_collection()
    oid = _parse_object_id(product_id)

    result = await product_collection.delete_one({"_id": oid})
    if result.deleted_count == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Khong tim thay san pham",
        )
    return {"message": "Da xoa san pham thanh cong", "id": product_id}