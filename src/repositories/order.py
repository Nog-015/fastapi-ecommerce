from decimal import Decimal
from sqlalchemy import select
from sqlalchemy.orm import Session

from src.models.order import Order


def create(db: Session, user_id: int, total_amount: Decimal) -> Order:
    
    order = Order(
        user_id=user_id,
        total_amount=total_amount,
        status='pending',
    )

    db.add(order)
    db.flush()
    return order


def get_by_id(db: Session, order_id: int) -> Order | None:
    return db.get(Order, order_id)

def get_all(db: Session) -> list[Order]:
    
    statement = select(Order).order_by(Order.id)
    return list(db.scalars(statement))

def get_by_user_id(db: Session, user_id: int) -> list[Order]:
    
    statement = (
        select(Order)
        .where(Order.user_id == user_id)
        .order_by(Order.id)
        )

    return list(db.scalars(statement))
