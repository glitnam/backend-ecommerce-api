from datetime import datetime, timezone
from bson import ObjectId
from bson.errors import InvalidId
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, status

from app.api.v1.deps import get_current_user, require_admin
from app.db.session import get_order_collection, get_product_collection
from app.schemas.order import OrderCreate, OrderResponse, OrderStatusUpdate

router = APIRouter(prefix="/orders", tags=["Orders"])

# State Machine: định nghĩa các bước chuyển trạng thái hợp lệ
ALLOWED_STATUS_TRANSITIONS: dict[str, set[str]] = {
    "pending": {"paid", "cancelled"},
    "paid": {"shipped", "cancelled"},
    "shipped": {"completed"},
    "completed": set(),
    "cancelled": set(),
}


def _send_order_confirmation(email: str, order_id: str, total_price: float) -> None:
    # Giả lập gửi email xác nhận đơn hàng bất đồng bộ
    print(f"[EMAIL] Đã gửi xác nhận đơn {order_id} ({total_price:,.0f}đ) tới {email}")


def _serialize_order(doc: dict) -> dict:
    return {
        "id": str(doc["_id"]),
        "user_id": doc["user_id"],
        "items": doc["items"],
        "total_price": doc["total_price"],
        "status": doc["status"],
        "created_at": doc["created_at"],
    }


@router.post(
    "/",
    response_model=OrderResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_order(
    data: OrderCreate,
    background_tasks: BackgroundTasks,
    current_user: dict = Depends(get_current_user),
):
    product_collection = get_product_collection()
    order_collection = get_order_collection()

    order_items: list[dict] = []
    deducted_items: list[tuple[ObjectId, int]] = []
    total_price = 0.0

    for item in data.items:
        try:
            oid = ObjectId(item.product_id)
        except InvalidId:
            # Rollback các món đã trừ kho trước đó
            for prev_oid, prev_qty in deducted_items:
                await product_collection.update_one(
                    {"_id": prev_oid}, {"$inc": {"stock": prev_qty}}
                )
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"product_id khong hop le: {item.product_id}",
            )

        # Atomic update: chỉ trừ kho nếu stock >= quantity (chống overselling)
        product = await product_collection.find_one_and_update(
            {"_id": oid, "stock": {"$gte": item.quantity}},
            {"$inc": {"stock": -item.quantity}},
        )

        if not product:
            # Rollback các món đã trừ kho trước đó
            for prev_oid, prev_qty in deducted_items:
                await product_collection.update_one(
                    {"_id": prev_oid}, {"$inc": {"stock": prev_qty}}
                )
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"San pham {item.product_id} khong ton tai hoac khong du ton kho",
            )

        deducted_items.append((oid, item.quantity))
        price = float(product.get("price", 0))
        total_price += price * item.quantity

        order_items.append(
            {
                "product_id": str(product["_id"]),
                "name": product.get("name", ""),
                "price": price,
                "quantity": item.quantity,
            }
        )

    new_order = {
        "user_id": str(current_user["_id"]),
        "items": order_items,
        "total_price": total_price,
        "status": "pending",
        "created_at": datetime.now(timezone.utc),
    }

    result = await order_collection.insert_one(new_order)
    new_order["_id"] = result.inserted_id

    background_tasks.add_task(
        _send_order_confirmation,
        current_user.get("email", ""),
        str(result.inserted_id),
        total_price,
    )

    return _serialize_order(new_order)


@router.get("/me", response_model=list[OrderResponse])
async def get_my_orders(current_user: dict = Depends(get_current_user)):
    order_collection = get_order_collection()
    cursor = order_collection.find({"user_id": str(current_user["_id"])}).sort(
        "created_at", -1
    )
    orders = await cursor.to_list(length=50)
    return [_serialize_order(doc) for doc in orders]


@router.patch("/{order_id}/status", response_model=OrderResponse)
async def update_order_status(
    order_id: str,
    data: OrderStatusUpdate,
    _admin: dict = Depends(require_admin),
):
    order_collection = get_order_collection()

    try:
        oid = ObjectId(order_id)
    except InvalidId:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="order_id khong hop le",
        )

    order = await order_collection.find_one({"_id": oid})
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Khong tim thay don hang",
        )

    current_status = order.get("status", "pending")
    if data.status not in ALLOWED_STATUS_TRANSITIONS.get(current_status, set()):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Khong the chuyen trang thai tu '{current_status}' sang '{data.status}'",
        )

    updated = await order_collection.find_one_and_update(
        {"_id": oid},
        {"$set": {"status": data.status}},
        return_document=True,
    )
    return _serialize_order(updated)