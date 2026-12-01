from sqlalchemy import Column, Integer, String, TIMESTAMP
from sqlalchemy.sql import func

from src.db.session import Base


class User(Base):
    # Nombre de la tabla (en plural y minúsculas para evitar conflicto con palabra reservada USER)
    __tablename__ = "User"

    # Columnas
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    role = Column(String(50), nullable=False, default="user")
    created_at = Column(TIMESTAMP(timezone=True), nullable=False, server_default=func.now())

    