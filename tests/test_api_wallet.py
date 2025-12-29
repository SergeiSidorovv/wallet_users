import pytest
from uuid import uuid4
from app.models import Wallet
from sqlalchemy.ext.asyncio import AsyncSession
from app.schemas import OperationType
from app.api_wallet import operate_wallet


@pytest.mark.asyncio
async def test_get_nonexistent_wallet(async_client):
    """Test getting balance for a non-existent wallet."""
    wallet_uuid = uuid4()
    response = await async_client.get(f"/api/v1/wallets/{wallet_uuid}")

    assert response.status_code == 200
    data = response.json()
    assert data["wallet_uuid"] == str(wallet_uuid)
    assert data["balance"] == 0


@pytest.mark.asyncio
async def test_get_balance_existing_wallet(async_client):
    """Test getting balance for an existing wallet with balance."""
    wallet_uuid = uuid4()

    deposit_data = {"operation_type": OperationType.DEPOSIT, "amount": 250}
    deposit_response = await async_client.post(
        f"/api/v1/wallets/{wallet_uuid}/operation", json=deposit_data
    )
    assert deposit_response.status_code == 200
    assert deposit_response.json()["wallet_uuid"] == str(wallet_uuid)
    assert deposit_response.json()["balance"] == 250


@pytest.mark.asyncio
async def test_get_balance_after_operations(async_client):
    """Test getting balance reflects changes after multiple operations."""
    wallet_uuid = uuid4()

    deposit_data = {"operation_type": OperationType.DEPOSIT, "amount": 100}
    await async_client.post(
        f"/api/v1/wallets/{wallet_uuid}/operation", json=deposit_data
    )

    deposit_data2 = {"operation_type": OperationType.DEPOSIT, "amount": 50}
    await async_client.post(
        f"/api/v1/wallets/{wallet_uuid}/operation", json=deposit_data2
    )

    response = await async_client.get(f"/api/v1/wallets/{wallet_uuid}")
    assert response.status_code == 200
    assert response.json()["balance"] == 150


@pytest.mark.asyncio
async def test_operate_wallet_withdraw_insufficient_funds(db_session: AsyncSession):
    """Test operate_wallet with withdraw when insufficient funds."""
    wallet_uuid = uuid4()

    wallet = Wallet(id=wallet_uuid, balance=50)
    db_session.add(wallet)
    await db_session.commit()

    with pytest.raises(Exception) as exc_info:
        async with db_session.begin():
            await operate_wallet(db_session, wallet_uuid, OperationType.WITHDRAW, 100)

    assert "Недостаточно средств" in str(exc_info.value)



@pytest.mark.asyncio
async def test_get_nonexistent_wallet(async_client):
    """Test getting balance for a non-existent wallet."""
    wallet_uuid = uuid4()
    response = await async_client.get(f"/api/v1/wallets/{wallet_uuid}")

    assert response.status_code == 200
    data = response.json()
    assert data["wallet_uuid"] == str(wallet_uuid)
    assert data["balance"] == 0