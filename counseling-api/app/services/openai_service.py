"""
OpenAI service for generating counseling responses.
"""
import logging
import os
from typing import List, Dict, Optional
from openai import AsyncOpenAI

from app.prompts.counselor_prompt import get_system_prompt
from app.services.crisis_detector import get_crisis_detector, CrisisDetectionResult, SeverityLevel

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
        self.crisis_detector = get_crisis_detector()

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

    def detect_crisis(self, message: str, context: Optional[List[str]] = None) -> CrisisDetectionResult:
        """
        Detect crisis in message with advanced pattern matching and severity assessment.

        Args:
            message: User message to check
            context: Optional conversation context

        Returns:
            CrisisDetectionResult with detailed analysis
        """
        return self.crisis_detector.detect(message, context)

    async def check_crisis_keywords(self, message: str) -> bool:
        """
        Check if message contains crisis keywords (backward compatibility).

        Args:
            message: User message to check

        Returns:
            True if crisis detected (MEDIUM severity or higher)
        """
        result = self.detect_crisis(message)
        return result.is_crisis

    def generate_crisis_response(self, severity: SeverityLevel = SeverityLevel.HIGH) -> str:
        """
        Generate appropriate crisis intervention response based on severity.

        Args:
            severity: The severity level of the crisis

        Returns:
            Crisis intervention message
        """
        return self.crisis_detector.get_response_for_severity(severity)
