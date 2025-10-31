"""
OpenAI service for generating counseling responses.
"""
import logging
import os
from typing import List, Dict
from openai import AsyncOpenAI

from app.prompts.counselor_prompt import get_system_prompt

# Configure logging
logger = logging.getLogger(__name__)

# Initialize OpenAI client
client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))


class OpenAIService:
    """Service for generating AI counseling responses."""

    def __init__(self, model: str = "gpt-4"):
        self.model = model
        self.temperature = 0.7
        self.max_tokens = 500

    async def generate_counseling_response(
        self,
        user_message: str,
        recent_messages: List[Dict[str, str]],
        retrieved_context: List[Dict[str, str]]
    ) -> str:
        """
        Generate counseling response using OpenAI GPT-4.

        Args:
            user_message: Current user message
            recent_messages: Recent conversation history
            retrieved_context: Relevant past conversations

        Returns:
            AI-generated counseling response
        """
        try:
            # Build system prompt with context
            system_prompt = get_system_prompt(retrieved_context)

            # Build messages for API
            messages = [
                {"role": "system", "content": system_prompt}
            ]

            # Add recent conversation history
            messages.extend(recent_messages)

            # Add current user message (if not already in recent_messages)
            if not recent_messages or recent_messages[-1]["content"] != user_message:
                messages.append({"role": "user", "content": user_message})

            logger.info(f"Generating response with {len(messages)} messages")
            logger.debug(f"Context used: {len(retrieved_context)} past conversations")

            # Call OpenAI API
            response = await client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=self.temperature,
                max_tokens=self.max_tokens
            )

            assistant_message = response.choices[0].message.content

            logger.info("Successfully generated counseling response")
            return assistant_message

        except Exception as e:
            logger.error(f"Failed to generate response: {e}")
            raise

    async def check_crisis_keywords(self, message: str) -> bool:
        """
        Check if message contains crisis keywords (self-harm, suicide, etc.).

        Args:
            message: User message to check

        Returns:
            True if crisis keywords detected
        """
        crisis_keywords = [
            "자살", "죽고 싶", "자해", "목숨", "끝내고 싶",
            "살고 싶지 않", "죽는 게 나아", "혼자 죽고"
        ]

        message_lower = message.lower()
        for keyword in crisis_keywords:
            if keyword in message_lower:
                logger.warning(f"Crisis keyword detected: {keyword}")
                return True

        return False

    async def generate_crisis_response(self) -> str:
        """
        Generate appropriate crisis intervention response.

        Returns:
            Crisis intervention message
        """
        return """
지금 매우 힘든 시간을 보내고 계시는 것 같아 걱정됩니다.

당신의 삶은 소중하며, 이 순간의 고통이 영원히 지속되지 않을 것입니다.
하지만 이런 생각이 들 때는 즉시 전문가의 도움을 받으시는 것이 중요합니다.

**긴급 상담 연락처:**
- 자살예방 상담전화: 1393 (24시간)
- 정신건강 위기상담: 1577-0199
- 생명의 전화: 1588-9191
- 청소년 상담: 1388

지금 당장 위험한 상황이라면 119로 연락하시거나 가까운 응급실로 가주세요.

당신은 혼자가 아니며, 도움을 받을 수 있습니다. 제가 계속 여기 있겠습니다.
"""
