from sqlalchemy import CheckConstraint, Column, Integer, String, TIMESTAMP
from sqlalchemy.sql import func

from src.db.session import Base


class User(Base):
    # Nombre de la tabla (en plural y minúsculas para evitar conflicto con palabra reservada USER)
    __tablename__ = "users"
    __table_args__ = (
        CheckConstraint(
            "role IN ('user', 'admin')",
            name='ck_users_role_valid',
        ),
    )

    # Columnas
    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    role = Column(String(50), nullable=False, default="user")
    created_at = Column(TIMESTAMP(timezone=True), nullable=False, default=func.now())

