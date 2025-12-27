from fastapi import Depends
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from fastapi import APIRouter
from fastapi import HTTPException
from .models import Wallet
from .schemas import OperationType

from .database import engine, AsyncSessionLocal, Base, get_db
from .schemas import WalletResponse, WalletOperation
from .models import Wallet


router = APIRouter()


@router.get("/api/v1/wallets/{wallet_uuid}", response_model=WalletResponse)
async def get_balance(wallet_uuid: UUID, db: AsyncSession = Depends(get_db)):
    """
    Get wallet balance
    param wallet_uuid: UUID users wallet
    param db: Session for database
    return: Information about wallet
    """
    result = await db.execute(select(Wallet).where(Wallet.id == wallet_uuid))
    wallet = result.scalar_one_or_none()

    if wallet is None:
        return WalletResponse(wallet_uuid=wallet_uuid, balance=0)

    return WalletResponse(wallet_uuid=wallet.id, balance=wallet.balance)


@router.post("/api/v1/wallets/{wallet_uuid}/operation", response_model=WalletResponse)
async def wallet_operation(
    wallet_uuid: UUID, operation: WalletOperation, db: AsyncSession = Depends(get_db)
):
    """
    Change wallet balance
    param wallet_uuid: UUID users wallet
    param operation: Operation with the wallet
    param db: Session for database
    return: Information about wallet after operation
    """
    async with db.begin():
        wallet = await operate_wallet(
            db, wallet_uuid, operation.operation_type, operation.amount
        )

    return WalletResponse(wallet_uuid=wallet.id, balance=wallet.balance)


async def operate_wallet(
    session: AsyncSession, wallet_uuid: UUID, operation_type: str, amount: int
) -> Wallet:
    """
    Change wallet balance
    param wallet_uuid: UUID users wallet
    param operation_type: Name type of the operation with the wallet
    param amount: Amount of the operation
    param db: Session for database
    return: The wallet object in which the change was made
    """
    result = await session.execute(
        select(Wallet).where(Wallet.id == wallet_uuid).with_for_update()
    )
    wallet = result.scalar_one_or_none()

    if wallet is None:
        wallet = Wallet(id=wallet_uuid, balance=0)
        session.add(wallet)
        await session.flush()

    if operation_type == OperationType.DEPOSIT:
        wallet.balance += amount

    elif operation_type == OperationType.WITHDRAW:
        if wallet.balance < amount:
            raise HTTPException(400, "Недостаточно средств")
        wallet.balance -= amount

    return wallet
