from pydantic import BaseModel, Field

from uuid import UUID
from enum import Enum


class WalletResponse(BaseModel):
    wallet_uuid: UUID
    balance: int


class OperationType(str, Enum):
    DEPOSIT = "DEPOSIT"
    WITHDRAW = "WITHDRAW"


class WalletOperation(BaseModel):
    operation_type: OperationType
    amount: int = Field(gt=0)
