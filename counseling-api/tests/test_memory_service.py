"""
Tests for memory service and long-term memory system.
"""
import pytest
from unittest.mock import patch, AsyncMock, MagicMock
from app.services.memory_service import MemoryService
from app.database import ChatMessage


@pytest.mark.memory
@pytest.mark.unit
class TestMemoryServiceBasics:
    """Test basic memory service functionality."""

    @pytest.mark.asyncio
    async def test_create_embedding(self, memory_service, mock_openai_client):
        """Test creating embeddings for text."""
        with patch('app.services.memory_service.client', mock_openai_client):
            text = "테스트 메시지입니다"
            embedding = await memory_service.create_embedding(text)

            assert embedding is not None
            assert isinstance(embedding, list)
            assert len(embedding) == 1536
            mock_openai_client.embeddings.create.assert_called_once()

    @pytest.mark.asyncio
    async def test_create_embedding_error_handling(self, memory_service):
        """Test error handling in embedding creation."""
        mock_client = MagicMock()
        mock_client.embeddings.create = AsyncMock(
            side_effect=Exception("API Error")
        )

        with patch('app.services.memory_service.client', mock_client):
            with pytest.raises(Exception) as exc_info:
                await memory_service.create_embedding("test")

            assert "API Error" in str(exc_info.value)


@pytest.mark.memory
@pytest.mark.integration
class TestSaveMessage:
    """Test saving messages with embeddings."""

    @pytest.mark.asyncio
    async def test_save_user_message(
        self,
        memory_service,
        sample_user_id,
        sample_session_id,
        mock_openai_client
    ):
        """Test saving a user message."""
        with patch('app.services.memory_service.client', mock_openai_client):
            message = await memory_service.save_message(
                user_id=sample_user_id,
                session_id=sample_session_id,
                role="user",
                content="안녕하세요"
            )

            assert message is not None
            assert message.user_id == sample_user_id
            assert message.session_id == sample_session_id
            assert message.role == "user"
            assert message.content == "안녕하세요"
            assert message.embedding is not None

    @pytest.mark.asyncio
    async def test_save_assistant_message(
        self,
        memory_service,
        sample_user_id,
        sample_session_id,
        mock_openai_client
    ):
        """Test saving an assistant message."""
        with patch('app.services.memory_service.client', mock_openai_client):
            message = await memory_service.save_message(
                user_id=sample_user_id,
                session_id=sample_session_id,
                role="assistant",
                content="무엇을 도와드릴까요?"
            )

            assert message.role == "assistant"
            assert message.content == "무엇을 도와드릴까요?"

    @pytest.mark.asyncio
    async def test_save_multiple_messages(
        self,
        memory_service,
        sample_user_id,
        sample_session_id,
        mock_openai_client
    ):
        """Test saving multiple messages."""
        with patch('app.services.memory_service.client', mock_openai_client):
            messages = []
            for i in range(5):
                msg = await memory_service.save_message(
                    user_id=sample_user_id,
                    session_id=sample_session_id,
                    role="user" if i % 2 == 0 else "assistant",
                    content=f"Message {i}"
                )
                messages.append(msg)

            assert len(messages) == 5
            assert all(msg.id is not None for msg in messages)


@pytest.mark.memory
@pytest.mark.integration
class TestRetrieveContext:
    """Test retrieving relevant context using vector similarity."""

    @pytest.mark.asyncio
    async def test_get_relevant_context_empty_db(
        self,
        memory_service,
        sample_user_id,
        mock_openai_client
    ):
        """Test context retrieval with empty database."""
        with patch('app.services.memory_service.client', mock_openai_client):
            context = await memory_service.get_relevant_context(
                user_id=sample_user_id,
                query="테스트 쿼리",
                top_k=5
            )

            assert isinstance(context, list)
            assert len(context) == 0

    @pytest.mark.asyncio
    async def test_get_relevant_context_with_messages(
        self,
        memory_service,
        sample_user_id,
        sample_session_id,
        mock_openai_client
    ):
        """Test context retrieval with existing messages."""
        with patch('app.services.memory_service.client', mock_openai_client):
            # Save some messages first
            test_messages = [
                "회사에서 스트레스를 받았어요",
                "친구와 좋은 시간을 보냈어요",
                "운동을 시작했어요"
            ]

            for content in test_messages:
                await memory_service.save_message(
                    user_id=sample_user_id,
                    session_id=sample_session_id,
                    role="user",
                    content=content
                )

            # Retrieve context
            context = await memory_service.get_relevant_context(
                user_id=sample_user_id,
                query="회사 이야기",
                top_k=3
            )

            assert isinstance(context, list)
            assert len(context) <= 3
            # Note: In SQLite without pgvector, we can't test actual similarity
            # but we can test that the function returns data in correct format

    @pytest.mark.asyncio
    async def test_get_relevant_context_exclude_session(
        self,
        memory_service,
        sample_user_id,
        mock_openai_client
    ):
        """Test excluding current session from context retrieval."""
        with patch('app.services.memory_service.client', mock_openai_client):
            session1 = "session_1"
            session2 = "session_2"

            # Save messages in different sessions
            await memory_service.save_message(
                user_id=sample_user_id,
                session_id=session1,
                role="user",
                content="Session 1 message"
            )
            await memory_service.save_message(
                user_id=sample_user_id,
                session_id=session2,
                role="user",
                content="Session 2 message"
            )

            # Retrieve context excluding session1
            context = await memory_service.get_relevant_context(
                user_id=sample_user_id,
                query="test query",
                top_k=5,
                exclude_session=session1
            )

            # Should not include session1 messages
            assert all(msg['session_id'] != session1 for msg in context)

    @pytest.mark.asyncio
    async def test_get_relevant_context_top_k_limit(
        self,
        memory_service,
        sample_user_id,
        sample_session_id,
        mock_openai_client
    ):
        """Test that top_k limits the number of results."""
        with patch('app.services.memory_service.client', mock_openai_client):
            # Save 10 messages
            for i in range(10):
                await memory_service.save_message(
                    user_id=sample_user_id,
                    session_id=sample_session_id,
                    role="user",
                    content=f"Message {i}"
                )

            # Retrieve with top_k=3
            context = await memory_service.get_relevant_context(
                user_id=sample_user_id,
                query="test",
                top_k=3
            )

            assert len(context) <= 3

    @pytest.mark.asyncio
    async def test_context_format(
        self,
        memory_service,
        sample_user_id,
        sample_session_id,
        mock_openai_client
    ):
        """Test that retrieved context has correct format."""
        with patch('app.services.memory_service.client', mock_openai_client):
            await memory_service.save_message(
                user_id=sample_user_id,
                session_id=sample_session_id,
                role="user",
                content="Test message"
            )

            context = await memory_service.get_relevant_context(
                user_id=sample_user_id,
                query="test",
                top_k=1
            )

            if len(context) > 0:
                msg = context[0]
                assert 'role' in msg
                assert 'content' in msg
                assert 'timestamp' in msg
                assert 'session_id' in msg


@pytest.mark.memory
@pytest.mark.integration
class TestRecentMessages:
    """Test retrieving recent messages from current session."""

    @pytest.mark.asyncio
    async def test_get_recent_messages(
        self,
        memory_service,
        sample_user_id,
        sample_session_id,
        mock_openai_client
    ):
        """Test getting recent messages."""
        with patch('app.services.memory_service.client', mock_openai_client):
            # Save some messages
            for i in range(5):
                await memory_service.save_message(
                    user_id=sample_user_id,
                    session_id=sample_session_id,
                    role="user" if i % 2 == 0 else "assistant",
                    content=f"Message {i}"
                )

            # Get recent messages
            recent = await memory_service.get_recent_messages(
                user_id=sample_user_id,
                session_id=sample_session_id,
                limit=10
            )

            assert len(recent) == 5
            assert all('role' in msg and 'content' in msg for msg in recent)

    @pytest.mark.asyncio
    async def test_recent_messages_limit(
        self,
        memory_service,
        sample_user_id,
        sample_session_id,
        mock_openai_client
    ):
        """Test that limit works correctly."""
        with patch('app.services.memory_service.client', mock_openai_client):
            # Save 10 messages
            for i in range(10):
                await memory_service.save_message(
                    user_id=sample_user_id,
                    session_id=sample_session_id,
                    role="user",
                    content=f"Message {i}"
                )

            # Get only 5 most recent
            recent = await memory_service.get_recent_messages(
                user_id=sample_user_id,
                session_id=sample_session_id,
                limit=5
            )

            assert len(recent) == 5

    @pytest.mark.asyncio
    async def test_recent_messages_ordering(
        self,
        memory_service,
        sample_user_id,
        sample_session_id,
        mock_openai_client
    ):
        """Test that messages are ordered oldest first."""
        with patch('app.services.memory_service.client', mock_openai_client):
            messages = ["First", "Second", "Third"]
            for content in messages:
                await memory_service.save_message(
                    user_id=sample_user_id,
                    session_id=sample_session_id,
                    role="user",
                    content=content
                )

            recent = await memory_service.get_recent_messages(
                user_id=sample_user_id,
                session_id=sample_session_id,
                limit=10
            )

            # Should be in chronological order (oldest first)
            assert recent[0]['content'] == "First"
            assert recent[-1]['content'] == "Third"


@pytest.mark.memory
@pytest.mark.integration
class TestConversationHistory:
    """Test retrieving full conversation history."""

    @pytest.mark.asyncio
    async def test_get_conversation_history(
        self,
        memory_service,
        sample_user_id,
        sample_session_id,
        mock_openai_client
    ):
        """Test getting conversation history."""
        with patch('app.services.memory_service.client', mock_openai_client):
            # Save messages
            for i in range(5):
                await memory_service.save_message(
                    user_id=sample_user_id,
                    session_id=sample_session_id,
                    role="user",
                    content=f"Message {i}"
                )

            history = await memory_service.get_conversation_history(
                user_id=sample_user_id,
                session_id=sample_session_id
            )

            assert len(history) == 5

    @pytest.mark.asyncio
    async def test_get_history_all_sessions(
        self,
        memory_service,
        sample_user_id,
        mock_openai_client
    ):
        """Test getting history across all sessions."""
        with patch('app.services.memory_service.client', mock_openai_client):
            # Save messages in different sessions
            for session_num in range(3):
                session_id = f"session_{session_num}"
                for i in range(2):
                    await memory_service.save_message(
                        user_id=sample_user_id,
                        session_id=session_id,
                        role="user",
                        content=f"Message {i}"
                    )

            # Get all history (no session filter)
            history = await memory_service.get_conversation_history(
                user_id=sample_user_id
            )

            assert len(history) == 6  # 3 sessions * 2 messages

    @pytest.mark.asyncio
    async def test_get_history_with_limit(
        self,
        memory_service,
        sample_user_id,
        sample_session_id,
        mock_openai_client
    ):
        """Test history retrieval with limit."""
        with patch('app.services.memory_service.client', mock_openai_client):
            # Save 20 messages
            for i in range(20):
                await memory_service.save_message(
                    user_id=sample_user_id,
                    session_id=sample_session_id,
                    role="user",
                    content=f"Message {i}"
                )

            # Get limited history
            history = await memory_service.get_conversation_history(
                user_id=sample_user_id,
                session_id=sample_session_id,
                limit=10
            )

            assert len(history) == 10
