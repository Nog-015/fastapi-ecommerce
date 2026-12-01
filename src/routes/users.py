from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from src.db.session import get_db
from src.schemas.user import TokenResponse, UserAuth, UserResponse
from src.services import auth as auth_service

router = APIRouter(tags=['Users'])


@router.post(
    '/register',
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
def register(
    payload: UserAuth,
    db: Session = Depends(get_db),
) -> UserResponse:
    return auth_service.register_user(db, payload)


@router.post('/login', response_model=TokenResponse)
def login(
    payload: UserAuth,
    db: Session = Depends(get_db),
) -> TokenResponse:
    return auth_service.login_user(db, payload)