from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from src.db.session import get_db
from src.middlewares.auth import AuthenticatedUser, get_current_user
from src.schemas.order import OrderCreate, OrderRead
from src.services import orders as order_service

router = APIRouter(prefix='/orders', tags=['Orders'])


@router.post(
    '',
    response_model=OrderRead,
    status_code=status.HTTP_201_CREATED,
)
def create_order(
    order_data: OrderCreate,
    db: Session = Depends(get_db),
    current_user: AuthenticatedUser = Depends(get_current_user),
) -> OrderRead:

    """Crea una orden para el usuario autenticado."""
    return order_service.create_order(
        db=db,
        user_id=current_user['id'],
        order_request=order_data,
    )


@router.get('', response_model=list[OrderRead])
def list_orders(
    db: Session = Depends(get_db),
    current_user: AuthenticatedUser = Depends(get_current_user),
) -> list[OrderRead]:
    """Lista las órdenes propias o todas si el usuario es administrador."""
    is_admin = current_user['role'] == 'admin'
    return order_service.list_orders(
        db=db,
        user_id=current_user['id'],
        is_admin=is_admin,
    )


@router.get('/{order_id}', response_model=OrderRead)
def get_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: AuthenticatedUser = Depends(get_current_user),
) -> OrderRead:

    """Muestra una orden si pertenece al usuario o si es administrador."""
    is_admin = current_user['role'] == 'admin'
    return order_service.get_order(
        db=db,
        order_id=order_id,
        user_id=current_user['id'],
        is_admin=is_admin,
    )
