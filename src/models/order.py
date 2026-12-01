from sqlalchemy import (CheckConstraint,Column,ForeignKey,Integer,Numeric,String,TIMESTAMP)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from src.db.session import Base


class Order(Base):
    # Nombre de la tabla (en plural y minúsculas para evitar conflicto con palabra reservada USER)
    __tablename__ = "orders"

    # Columnas
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey ('users.id'), nullable=False)
    status = Column(String(50), nullable=False, default='pending')
    total_amount = Column(Numeric(10,2), nullable=False)
    created_at = Column(TIMESTAMP(timezone=True), nullable=False, default=func.now())

    user = relationship('User')

    __table_args__ = (
        CheckConstraint(
            "status IN ('pending', 'paid', 'cancelled')",
            name="check_order_status",
        ),
    )
    