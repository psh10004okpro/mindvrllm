"""
Tests for database models and operations.
"""
import pytest
from sqlalchemy import select
from app.database import ChatMessage


@pytest.mark.unit
class TestChatMessage:
    """Test ChatMessage model."""

    async def test_create_chat_message(self, test_db, sample_user_id, sample_session_id):
        """Test creating a chat message."""
        message = ChatMessage(
            user_id=sample_user_id,
            session_id=sample_session_id,
            role="user",
            content="Test message",
            embedding=[0.1] * 1536
        )

        test_db.add(message)
        await test_db.commit()
        await test_db.refresh(message)

        assert message.id is not None
        assert message.user_id == sample_user_id
        assert message.session_id == sample_session_id
        assert message.role == "user"
        assert message.content == "Test message"
        assert message.timestamp is not None
        assert len(message.embedding) == 1536

    async def test_query_messages_by_user(self, test_db, sample_user_id, sample_session_id):
        """Test querying messages by user ID."""
        # Create multiple messages
        messages = [
            ChatMessage(
                user_id=sample_user_id,
                session_id=sample_session_id,
                role="user",
                content=f"Message {i}",
                embedding=[0.1] * 1536
            )
            for i in range(3)
        ]

        for msg in messages:
            test_db.add(msg)
        await test_db.commit()

        # Query messages
        stmt = select(ChatMessage).where(ChatMessage.user_id == sample_user_id)
        result = await test_db.execute(stmt)
        retrieved_messages = result.scalars().all()

        assert len(retrieved_messages) == 3
        assert all(msg.user_id == sample_user_id for msg in retrieved_messages)

    async def test_query_messages_by_session(self, test_db, sample_user_id):
        """Test querying messages by session ID."""
        session1 = "session_1"
        session2 = "session_2"

        # Create messages for different sessions
        test_db.add(ChatMessage(
            user_id=sample_user_id,
            session_id=session1,
            role="user",
            content="Session 1 message",
            embedding=[0.1] * 1536
        ))
        test_db.add(ChatMessage(
            user_id=sample_user_id,
            session_id=session2,
            role="user",
            content="Session 2 message",
            embedding=[0.2] * 1536
        ))
        await test_db.commit()

        # Query session 1 messages
        stmt = select(ChatMessage).where(ChatMessage.session_id == session1)
        result = await test_db.execute(stmt)
        session1_messages = result.scalars().all()

        assert len(session1_messages) == 1
        assert session1_messages[0].content == "Session 1 message"

    async def test_message_ordering(self, test_db, sample_user_id, sample_session_id):
        """Test message ordering by timestamp."""
        import asyncio

        # Create messages with slight delay
        for i in range(3):
            message = ChatMessage(
                user_id=sample_user_id,
                session_id=sample_session_id,
                role="user",
                content=f"Message {i}",
                embedding=[0.1] * 1536
            )
            test_db.add(message)
            await test_db.commit()
            if i < 2:
                await asyncio.sleep(0.01)  # Small delay to ensure different timestamps

        # Query messages ordered by timestamp
        stmt = select(ChatMessage).where(
            ChatMessage.user_id == sample_user_id
        ).order_by(ChatMessage.timestamp)
        result = await test_db.execute(stmt)
        messages = result.scalars().all()

        assert len(messages) == 3
        assert messages[0].content == "Message 0"
        assert messages[1].content == "Message 1"
        assert messages[2].content == "Message 2"

        # Verify timestamps are in order
        assert messages[0].timestamp <= messages[1].timestamp
        assert messages[1].timestamp <= messages[2].timestamp

    async def test_delete_message(self, test_db, sample_user_id, sample_session_id):
        """Test deleting a message."""
        message = ChatMessage(
            user_id=sample_user_id,
            session_id=sample_session_id,
            role="user",
            content="To be deleted",
            embedding=[0.1] * 1536
        )

        test_db.add(message)
        await test_db.commit()
        message_id = message.id

        # Delete the message
        await test_db.delete(message)
        await test_db.commit()

        # Verify deletion
        stmt = select(ChatMessage).where(ChatMessage.id == message_id)
        result = await test_db.execute(stmt)
        deleted_message = result.scalar_one_or_none()

        assert deleted_message is None

    async def test_message_repr(self, sample_user_id, sample_session_id):
        """Test ChatMessage string representation."""
        message = ChatMessage(
            user_id=sample_user_id,
            session_id=sample_session_id,
            role="user",
            content="Test",
            embedding=[0.1] * 1536
        )
        message.id = 123

        repr_str = repr(message)
        assert "ChatMessage" in repr_str
        assert "123" in repr_str
        assert sample_user_id in repr_str
        assert "user" in repr_str
