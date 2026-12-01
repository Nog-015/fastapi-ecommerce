from collections import defaultdict
from decimal import Decimal

from fastapi import HTTPException, status
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from src.models.order import Order
from src.models.order_item import OrderItem
from src.repositories import order as order_repository
from src.repositories import order_item as order_item_repository
from src.repositories import product as product_repository
from src.schemas.order import OrderCreate, OrderItemRead, OrderRead


def create_order(
    db: Session,
    user_id: int,
    order_request: OrderCreate,
) -> OrderRead:
    requested_product_ids = [
        item.product_id for item in order_request.items
    ]
    if len(requested_product_ids) != len(set(requested_product_ids)):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail='No se puede repetir un producto en la misma orden',
        )

    try:
        # El bloqueo evita que otra compra consuma el mismo stock al mismo tiempo.
        with db.begin():
            products = product_repository.get_by_ids_for_update(
                db,
                requested_product_ids,
            )
            products_by_id = {
                product.id: product for product in products
            }

            # Validamos todo antes de descontar stock o crear registros.
            for requested_item in order_request.items:
                product = products_by_id.get(requested_item.product_id)
                if product is None:
                    raise HTTPException(
                        status_code=status.HTTP_404_NOT_FOUND,
                        detail=(
                            f'El producto {requested_item.product_id} '
                            'no existe'
                        ),
                    )
                if not product.is_active:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail=(
                            f'El producto {requested_item.product_id} '
                            'no está activo'
                        ),
                    )
                if product.stock < requested_item.quantity:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail=(
                            'Stock insuficiente para el producto '
                            f'{requested_item.product_id}'
                        ),
                    )

            total_amount = Decimal('0.00')
            for requested_item in order_request.items:
                product = products_by_id[requested_item.product_id]
                total_amount += product.price * requested_item.quantity

            order = order_repository.create(db, user_id, total_amount)

            order_item_data: list[tuple[int, int, Decimal]] = []
            for requested_item in order_request.items:
                product = products_by_id[requested_item.product_id]
                product.stock -= requested_item.quantity
                order_item_data.append(
                    (
                        product.id,
                        requested_item.quantity,
                        product.price,
                    ),
                )

            order_items = order_item_repository.create_many(
                db,
                order.id,
                order_item_data,
            )
            db.flush()
            db.refresh(order)
            order_response = _to_order_read(order, order_items)
    except SQLAlchemyError:
        db.rollback()
        raise

    return order_response


def list_orders(
    db: Session,
    user_id: int,
    is_admin: bool,
) -> list[OrderRead]:
    if is_admin:
        orders = order_repository.get_all(db)
    else:
        orders = order_repository.get_by_user_id(db, user_id)

    order_items = order_item_repository.get_by_order_ids(
        db,
        [order.id for order in orders],
    )
    items_by_order_id: defaultdict[int, list[OrderItem]] = defaultdict(list)
    for order_item in order_items:
        items_by_order_id[order_item.order_id].append(order_item)

    return [
        _to_order_read(order, items_by_order_id[order.id])
        for order in orders
    ]


def get_order(
    db: Session,
    order_id: int,
    user_id: int,
    is_admin: bool,
) -> OrderRead:
    order = order_repository.get_by_id(db, order_id)
    if order is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='La orden no existe',
        )
    if not is_admin and order.user_id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail='No tienes permiso para consultar esta orden',
        )

    items = order_item_repository.get_by_order_id(db, order.id)
    return _to_order_read(order, items)


def _to_order_read(
    order: Order,
    order_items: list[OrderItem],
) -> OrderRead:
    return OrderRead(
        id=order.id,
        user_id=order.user_id,
        status=order.status,
        total_amount=order.total_amount,
        created_at=order.created_at,
        items=[
            OrderItemRead.model_validate(order_item)
            for order_item in order_items
        ],
    )
