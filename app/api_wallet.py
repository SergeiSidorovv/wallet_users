from fastapi import FastAPI, Depends
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from fastapi import APIRouter

from .database import engine, AsyncSessionLocal, Base, get_db
from .schemas import WalletResponse
from .models import Wallet


router = APIRouter()


@router.get("/api/v1/wallets/{wallet_uuid}", response_model=WalletResponse)
async def get_balance(wallet_uuid: UUID, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Wallet).where(Wallet.id == wallet_uuid))
    wallet = result.scalar_one_or_none()

    if wallet is None:
        return WalletResponse(wallet_uuid=wallet_uuid, balance=0)

    return WalletResponse(wallet_uuid=wallet.id, balance=wallet.balance)


