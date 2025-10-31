"""
Memory service for storing and retrieving conversation history with vector embeddings.
"""
import logging
from typing import List, Dict, Any
from datetime import datetime
from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession
from openai import AsyncOpenAI
import os

from app.database import ChatMessage

# Configure logging
logger = logging.getLogger(__name__)

# Initialize OpenAI client
client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))


class MemoryService:
    """Service for managing conversation memory with vector embeddings."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_embedding(self, text: str) -> List[float]:
        """
        Create embedding vector for text using OpenAI.

        Args:
            text: Text to embed

        Returns:
            Embedding vector
        """
        try:
            response = await client.embeddings.create(
                model="text-embedding-3-small",
                input=text
            )
            return response.data[0].embedding
        except Exception as e:
            logger.error(f"Failed to create embedding: {e}")
            raise

    async def save_message(
        self,
        user_id: str,
        session_id: str,
        role: str,
        content: str
    ) -> ChatMessage:
        """
        Save a chat message with its embedding.

        Args:
            user_id: User identifier
            session_id: Session identifier
            role: Message role ('user' or 'assistant')
            content: Message content

        Returns:
            Saved ChatMessage object
        """
        try:
            # Create embedding
            embedding = await self.create_embedding(content)

            # Create message
            message = ChatMessage(
                user_id=user_id,
                session_id=session_id,
                role=role,
                content=content,
                embedding=embedding
            )

            self.db.add(message)
            await self.db.flush()

            logger.info(f"Saved message for user {user_id}, session {session_id}")
            return message

        except Exception as e:
            logger.error(f"Failed to save message: {e}")
            raise

    async def get_relevant_context(
        self,
        user_id: str,
        query: str,
        top_k: int = 5,
        exclude_session: str = None
    ) -> List[Dict[str, Any]]:
        """
        Get relevant past conversations using vector similarity search.

        Args:
            user_id: User identifier
            query: Query text to find similar conversations
            top_k: Number of similar messages to retrieve
            exclude_session: Optional session ID to exclude from search

        Returns:
            List of relevant messages with metadata
        """
        try:
            # Create query embedding
            query_embedding = await self.create_embedding(query)

            # Build query with vector similarity
            stmt = select(ChatMessage).where(
                ChatMessage.user_id == user_id
            )

            # Exclude current session if specified
            if exclude_session:
                stmt = stmt.where(ChatMessage.session_id != exclude_session)

            # Order by vector similarity and limit
            stmt = stmt.order_by(
                ChatMessage.embedding.cosine_distance(query_embedding)
            ).limit(top_k)

            result = await self.db.execute(stmt)
            messages = result.scalars().all()

            # Format results
            context = []
            for msg in messages:
                context.append({
                    "role": msg.role,
                    "content": msg.content,
                    "timestamp": msg.timestamp.isoformat(),
                    "session_id": msg.session_id
                })

            logger.info(f"Retrieved {len(context)} relevant messages for user {user_id}")
            return context

        except Exception as e:
            logger.error(f"Failed to retrieve context: {e}")
            return []

    async def get_recent_messages(
        self,
        user_id: str,
        session_id: str,
        limit: int = 10
    ) -> List[Dict[str, str]]:
        """
        Get recent messages from current session.

        Args:
            user_id: User identifier
            session_id: Session identifier
            limit: Maximum number of messages to retrieve

        Returns:
            List of recent messages formatted for OpenAI API
        """
        try:
            stmt = select(ChatMessage).where(
                and_(
                    ChatMessage.user_id == user_id,
                    ChatMessage.session_id == session_id
                )
            ).order_by(
                ChatMessage.timestamp.desc()
            ).limit(limit)

            result = await self.db.execute(stmt)
            messages = result.scalars().all()

            # Format for OpenAI API (reverse order - oldest first)
            formatted = []
            for msg in reversed(messages):
                formatted.append({
                    "role": msg.role,
                    "content": msg.content
                })

            return formatted

        except Exception as e:
            logger.error(f"Failed to retrieve recent messages: {e}")
            return []

    async def get_conversation_history(
        self,
        user_id: str,
        session_id: str = None,
        limit: int = 100
    ) -> List[ChatMessage]:
        """
        Get conversation history for a user.

        Args:
            user_id: User identifier
            session_id: Optional session identifier
            limit: Maximum number of messages

        Returns:
            List of ChatMessage objects
        """
        try:
            stmt = select(ChatMessage).where(
                ChatMessage.user_id == user_id
            )

            if session_id:
                stmt = stmt.where(ChatMessage.session_id == session_id)

            stmt = stmt.order_by(ChatMessage.timestamp.desc()).limit(limit)

            result = await self.db.execute(stmt)
            messages = result.scalars().all()

            return list(messages)

        except Exception as e:
            logger.error(f"Failed to retrieve conversation history: {e}")
            return []
