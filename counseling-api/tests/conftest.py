"""
Pytest configuration and fixtures for testing.
"""
import os
import pytest
import asyncio
from typing import AsyncGenerator, Generator
from unittest.mock import AsyncMock, MagicMock
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.pool import NullPool

from app.main import app
from app.database import Base, get_db
from app.services.memory_service import MemoryService
from app.services.openai_service import OpenAIService

# Test database URL (use SQLite for testing)
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"


@pytest.fixture(scope="session")
def event_loop() -> Generator:
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
async def test_engine():
    """Create a test database engine."""
    engine = create_async_engine(
        TEST_DATABASE_URL,
        poolclass=NullPool,
        echo=False
    )

    # Create tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield engine

    # Drop tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

    await engine.dispose()


@pytest.fixture
async def test_db(test_engine) -> AsyncGenerator[AsyncSession, None]:
    """Create a test database session."""
    async_session = async_sessionmaker(
        test_engine,
        class_=AsyncSession,
        expire_on_commit=False
    )

    async with async_session() as session:
        yield session
        await session.rollback()


@pytest.fixture
async def client(test_db: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    """Create a test client with database override."""
    async def override_get_db():
        yield test_db

    app.dependency_overrides[get_db] = override_get_db

    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac

    app.dependency_overrides.clear()


@pytest.fixture
def mock_openai_client():
    """Mock OpenAI client for testing."""
    mock_client = MagicMock()

    # Mock embeddings
    mock_embedding_response = MagicMock()
    mock_embedding_response.data = [MagicMock(embedding=[0.1] * 1536)]
    mock_client.embeddings.create = AsyncMock(return_value=mock_embedding_response)

    # Mock chat completions
    mock_completion_response = MagicMock()
    mock_completion_response.choices = [
        MagicMock(message=MagicMock(content="This is a test response from the counselor."))
    ]
    mock_client.chat.completions.create = AsyncMock(return_value=mock_completion_response)

    return mock_client


@pytest.fixture
def memory_service(test_db: AsyncSession):
    """Create a MemoryService instance for testing."""
    return MemoryService(test_db)


@pytest.fixture
def openai_service():
    """Create an OpenAIService instance for testing."""
    return OpenAIService()


@pytest.fixture
def sample_user_id() -> str:
    """Sample user ID for testing."""
    return "test_user_123"


@pytest.fixture
def sample_session_id() -> str:
    """Sample session ID for testing."""
    return "test_session_456"


@pytest.fixture
def sample_message() -> str:
    """Sample message for testing."""
    return "오늘 회사에서 힘든 일이 있었어요."


@pytest.fixture
def sample_crisis_message() -> str:
    """Sample crisis message for testing."""
    return "정말 죽고 싶어요. 더 이상 살고 싶지 않아요."


@pytest.fixture
def sample_embedding() -> list:
    """Sample embedding vector for testing."""
    return [0.1] * 1536


@pytest.fixture
def mock_openai_env(monkeypatch):
    """Set mock OpenAI API key for testing."""
    monkeypatch.setenv("OPENAI_API_KEY", "test-api-key-123")


# Pytest markers
def pytest_configure(config):
    """Configure custom pytest markers."""
    config.addinivalue_line("markers", "unit: Unit tests")
    config.addinivalue_line("markers", "integration: Integration tests")
    config.addinivalue_line("markers", "api: API endpoint tests")
    config.addinivalue_line("markers", "memory: Memory service tests")
    config.addinivalue_line("markers", "openai: OpenAI service tests")
