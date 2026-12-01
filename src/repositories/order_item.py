from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from src.models.order_item import OrderItem


def create_many(
    db: Session,
    order_id: int,
    items: list[tuple[int, int, Decimal]],
) -> list[OrderItem]:

    order_items = [
        OrderItem(
            order_id=order_id,
            product_id=product_id,
            quantity=quantity,
            unit_price=unit_price,
        )

        for product_id, quantity, unit_price in items
    ]
    
    db.add_all(order_items)
    db.flush()
    return order_items


def get_by_order_ids(
    db: Session,
    order_ids: list[int],
) -> list[OrderItem]:
    if not order_ids:
        return []

    statement = (
        select(OrderItem)
        .where(OrderItem.order_id.in_(order_ids))
        .order_by(OrderItem.id)
    )
    return list(db.scalars(statement))


def get_by_order_id(db: Session, order_id: int) -> list[OrderItem]:
    statement = (
        select(OrderItem)
        .where(OrderItem.order_id == order_id)
        .order_by(OrderItem.id)
    )
    return list(db.scalars(statement))
