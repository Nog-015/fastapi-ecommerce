from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from src.db.session import get_db
from src.middlewares.auth import require_admin
from src.schemas.category import CategoryCreate, CategoryRead, CategoryUpdate
from src.services import categories as category_service

router = APIRouter(prefix='/categories', tags=['Categories'])


@router.get('', response_model=list[CategoryRead])
def list_categories(db: Session = Depends(get_db)) -> list[CategoryRead]:
    """Lista todas las categorías."""
    return category_service.list_categories(db)


@router.get('/{category_id}', response_model=CategoryRead)
def get_category(
    category_id: int,
    db: Session = Depends(get_db),
) -> CategoryRead:
    """Obtiene una categoría por su identificador."""
    return category_service.get_category(db, category_id)


@router.post(
    '',
    response_model=CategoryRead,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_admin)],
)
def create_category(
    category_data: CategoryCreate,
    db: Session = Depends(get_db),
) -> CategoryRead:
    """Crea una categoría; requiere rol de administrador."""
    return category_service.create_category(db, category_data)


@router.put(
    '/{category_id}',
    response_model=CategoryRead,
    dependencies=[Depends(require_admin)],
)
def update_category(
    category_id: int,
    category_data: CategoryUpdate,
    db: Session = Depends(get_db),
) -> CategoryRead:
    """Actualiza los campos enviados de una categoría."""
    return category_service.update_category(db, category_id, category_data)


@router.delete(
    '/{category_id}',
    dependencies=[Depends(require_admin)],
)
def delete_category(
    category_id: int,
    db: Session = Depends(get_db),
) -> dict[str, str]:
    """Elimina una categoría; requiere rol de administrador."""
    return category_service.delete_category(db, category_id)
