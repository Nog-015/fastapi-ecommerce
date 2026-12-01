from typing import Any

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from src.models.category import Category
from src.repositories import category as category_repository
from src.schemas.category import CategoryCreate, CategoryUpdate


def list_categories(db: Session) -> list[Category]:
    """Devuelve todas las categorías."""
    return category_repository.get_all(db)


def get_category(db: Session, category_id: int) -> Category:
    category = category_repository.get_by_id(db, category_id)
    if category is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='La categoría no existe',
        )
    return category


def create_category(db: Session, category_data: CategoryCreate) -> Category:
    if category_repository.get_by_name(db, category_data.name) is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail='Ya existe una categoría con ese nombre',
        )

    try:
        category = category_repository.create(
            db,
            category_data.model_dump(),
        )
        db.commit()
        db.refresh(category)
    except IntegrityError as error:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail='Ya existe una categoría con ese nombre',
        ) from error
    except SQLAlchemyError:
        db.rollback()
        raise

    return category


def update_category(
    db: Session,
    category_id: int,
    category_data: CategoryUpdate,
) -> Category:
    category = get_category(db, category_id)
    changes: dict[str, Any] = category_data.model_dump(exclude_unset=True)

    if not changes:
        return category

    if 'name' in changes:
        new_name = changes['name']
        if new_name is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail='El nombre de la categoría no puede estar vacío',
            )

        existing_category = category_repository.get_by_name(db, new_name)
        if existing_category is not None and existing_category.id != category_id:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail='Ya existe una categoría con ese nombre',
            )

    try:
        category = category_repository.update(db, category, changes)
        db.commit()
        db.refresh(category)
    except IntegrityError as error:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail='Ya existe una categoría con ese nombre',
        ) from error
    except SQLAlchemyError:
        db.rollback()
        raise

    return category


def delete_category(db: Session, category_id: int) -> dict[str, str]:
    category = get_category(db, category_id)

    try:
        category_repository.delete(db, category)
        db.commit()
    except IntegrityError as error:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail='No se puede eliminar una categoría que tiene productos asociados',
        ) from error
    except SQLAlchemyError:
        db.rollback()
        raise

    return {'message': 'Categoría eliminada'}
