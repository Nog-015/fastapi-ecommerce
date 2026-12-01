from typing import Any, Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from src.models.product import Product


def get_by_ids_for_update(db: Session, product_ids: list[int]) -> list[Product]:
    statement = (
        select(Product)
        .where(Product.id.in_(product_ids))
        .order_by(Product.id)
        .with_for_update()
    )
    return list(db.scalars(statement))


def get_all(db: Session) -> list[Product]:
    """Obtiene todos los productos ordenados por su identificador."""
    return list(db.scalars(select(Product).order_by(Product.id)))


def get_by_id(db: Session, product_id: int) -> Optional[Product]:
    """Obtiene un producto por su identificador."""
    return db.get(Product, product_id) 


def create(db: Session, data: dict[str, Any]) -> Product:
    """Agrega un producto a la sesión actual."""
    product = Product(**data, is_active=True)
    db.add(product)
    db.flush()
    return product


def update(
    db: Session,
    product: Product,
    changes: dict[str, Any],
) -> Product:
    """Aplica los cambios enviados al producto."""
    for key, value in changes.items():
        setattr(product, key, value)
    db.flush()
    return product


def delete(db: Session, product: Product) -> None:
    """Marca el producto para eliminarlo al confirmar la transacción."""
    db.delete(product)
    db.flush()
