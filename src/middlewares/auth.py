from typing import TypedDict

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from src.core.config import settings
from src.core.security import JWT_ALGORITHM

# Controlamos el error aquí para devolver 401 con el formato común de la API.
bearer_scheme = HTTPBearer(auto_error=False)


class AuthenticatedUser(TypedDict):
    id: int
    role: str


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
) -> AuthenticatedUser:
    """Valida el token Bearer y devuelve la identidad del usuario."""
    if credentials is None:
        raise _unauthorized()

    try:
        token_claims = jwt.decode(
            credentials.credentials,
            settings.jwt_secret.get_secret_value(),
            algorithms=[JWT_ALGORITHM],
            options={'require': ['exp', 'sub', 'role']},
        )
    except jwt.PyJWTError as error:
        raise _unauthorized() from error

    user_id = token_claims.get('sub')
    user_role = token_claims.get('role')
    if (
        not isinstance(user_id, str)
        or not user_id.isdecimal()
        or not isinstance(user_role, str)
        or user_role not in ('user', 'admin')
    ):
        raise _unauthorized()

    return {'id': int(user_id), 'role': user_role}


def require_admin(
    current_user: AuthenticatedUser = Depends(get_current_user),
) -> AuthenticatedUser:
    """Permite continuar solo a usuarios con rol de administrador."""
    if current_user['role'] != 'admin':
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail='Se requieren permisos de administrador',
        )
    return current_user


def _unauthorized() -> HTTPException:
    """Crea el error estándar para credenciales ausentes o inválidas."""
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail='No se pudo validar la autenticación',
        headers={'WWW-Authenticate': 'Bearer'},
    )