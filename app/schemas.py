from pydantic import BaseModel

from uuid import UUID


class WalletResponse(BaseModel):
    wallet_uuid: UUID
    balance: int
