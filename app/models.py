from sqlalchemy import Column, Integer
from sqlalchemy.dialects.postgresql import UUID
from uuid import uuid4
from .database import Base


class Wallet(Base):
    __tablename__ = "wallets"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    balance = Column(Integer, nullable=False, default=0)
