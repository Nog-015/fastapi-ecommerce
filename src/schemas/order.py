from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class OrderItemCreate(BaseModel):
    product_id: int
    quantity: int = Field(gt=0)


class OrderCreate(BaseModel):
    items: list[OrderItemCreate] = Field(min_length=1)

    model_config = ConfigDict(extra='forbid')


class OrderItemRead(BaseModel):
    id: int
    product_id: int
    quantity: int
    unit_price: Decimal = Field(gt=0, max_digits=10, decimal_places=2)

    model_config = ConfigDict(from_attributes=True)


class OrderRead(BaseModel):
    id: int
    user_id: int
    status: str
    total_amount: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    created_at: datetime
    items: list[OrderItemRead]

    model_config = ConfigDict(from_attributes=True)