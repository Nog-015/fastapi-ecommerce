from datetime import UTC, datetime, timedelta

import bcrypt
import jwt
from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from src.core.config import settings
from src.repositories import user as user_repository
from src.schemas.user import TokenResponse, UserAuth, UserResponse

#algoritmo que se usa para firmar y verificar el JWT.
JWT_ALGORITHM = 'HS256'


def register_user(db: Session, payload: UserAuth) -> UserResponse:

    email = str(payload.email)
    if user_repository.get_by_email(db, email) is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail='Ya existe una cuenta registrada con ese correo',)

    hashed_password = bcrypt.hashpw(
        payload.password.encode('utf-8'),
        bcrypt.gensalt(),
    ).decode('utf-8')

    try:
        user = user_repository.create(
            db,
            email=email,
            hashed_password=hashed_password,
            role='user',)

        db.commit()
        db.refresh(user)
    except IntegrityError as error:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail='Ya existe una cuenta registrada con ese correo',
        ) from error
    except SQLAlchemyError:
        db.rollback()
        raise

    return UserResponse.model_validate(user)


def login_user(db: Session, payload: UserAuth) -> TokenResponse:

    user = user_repository.get_by_email(db, str(payload.email))
    password_matches = user is not None and bcrypt.checkpw(
        payload.password.encode('utf-8'),
        user.hashed_password.encode('utf-8'),)

    if not password_matches:

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail='Correo o contraseña incorrectos',
            headers={'WWW-Authenticate': 'Bearer'},
        )

    expires_at = datetime.now(UTC) + timedelta(
        minutes=settings.jwt_expiration_minutes,)

    access_token = jwt.encode(
        {
            'sub': str(user.id),
            'role': user.role,
            'exp': expires_at,
        },

        settings.jwt_secret.get_secret_value(),
        algorithm=JWT_ALGORITHM,
    )
    return TokenResponse(access_token=access_token)
