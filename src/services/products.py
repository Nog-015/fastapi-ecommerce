from typing import Any

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from src.models.product import Product
from src.repositories import category as category_repository
from src.repositories import product as product_repository
from src.schemas.product import ProductCreate, ProductUpdate


def list_products(db: Session) -> list[Product]:
    """Devuelve los productos ordenados por identificador."""
    return product_repository.get_all(db)


def create_product(db: Session, product_data: ProductCreate) -> Product:
    if category_repository.get_by_id(db, product_data.category_id) is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='La categoría indicada no existe',
        )

    try:
        product = product_repository.create(
            db,
            product_data.model_dump(),
        )
        db.commit()
        db.refresh(product)
    except SQLAlchemyError:
        db.rollback()
        raise

    return product


def update_product(
    db: Session,
    product_id: int,
    product_data: ProductUpdate,
) -> Product:
    product = product_repository.get_by_id(db, product_id)
    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='El producto no existe',
        )

    changes: dict[str, Any] = product_data.model_dump(exclude_unset=True)
    required_fields = ('name', 'price', 'stock', 'category_id', 'is_active')
    for field in required_fields:
        if field in changes and changes[field] is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f'El campo {field} no puede ser nulo',
            )

    if 'category_id' in changes and category_repository.get_by_id(
        db,
        changes['category_id'],
    ) is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='La categoría indicada no existe',
        )

    if not changes:
        return product

    try:
        product = product_repository.update(db, product, changes)
        db.commit()
        db.refresh(product)
    except SQLAlchemyError:
        db.rollback()
        raise

    return product


def delete_product(db: Session, product_id: int) -> dict[str, str]:
    product = product_repository.get_by_id(db, product_id)
    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='El producto no existe',
        )

    try:
        product_repository.delete(db, product)
        db.commit()
    except IntegrityError as error:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail='No se puede eliminar el producto porque está asociado a una orden',
        ) from error
    except SQLAlchemyError:
        db.rollback()
        raise

    return {'message': 'Producto eliminado'}
