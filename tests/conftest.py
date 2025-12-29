import os
import pytest_asyncio
import asyncio
import sys

# Set environment variable BEFORE importing app/database
# This tells the database engine to use NullPool for tests
os.environ.setdefault("USE_NULL_POOL", "true")

from httpx import AsyncClient, ASGITransport  # noqa: E402
from app.database import AsyncSessionLocal  # noqa: E402
from app.main import app  # noqa: E402

if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())


@pytest_asyncio.fixture(scope="function")
async def async_client():
    """Create a fresh transport and client for each test."""
    transport = ASGITransport(app=app)
    async with AsyncClient(
        transport=transport, base_url="http://test"
    ) as client:
        yield client


@pytest_asyncio.fixture(scope="function")
async def db_session():
    """Create a database session for each test."""
    async with AsyncSessionLocal() as session:
        yield session
        await session.rollback()
