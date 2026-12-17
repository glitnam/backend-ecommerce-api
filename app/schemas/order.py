from datetime import datetime
from pydantic import BaseModel, Field
from typing import Literal


class OrderItemCreate(BaseModel):
    product_id: str
    quantity: int = Field(..., gt=0)


class OrderCreate(BaseModel):
    items: list[OrderItemCreate] = Field(..., min_length=1)


class OrderItemResponse(BaseModel):
    product_id: str
    name: str
    price: float
    quantity: int


class OrderResponse(BaseModel):
    id: str
    user_id: str
    items: list[OrderItemResponse]
    total_price: float
    status: str
    created_at: datetime

class OrderStatusUpdate(BaseModel):
    status: Literal["pending","paid", "shipped", "delivered", "cancelled"]