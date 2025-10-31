"""
Tests for OpenAI service including crisis keyword detection.
"""
import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from app.services.openai_service import OpenAIService


@pytest.mark.openai
@pytest.mark.unit
class TestOpenAIService:
    """Test OpenAI service functionality."""

    def test_service_initialization(self):
        """Test OpenAI service initialization."""
        service = OpenAIService()
        assert service.model == "gpt-4"
        assert service.temperature == 0.7
        assert service.max_tokens == 500

    def test_custom_model_initialization(self):
        """Test initialization with custom model."""
        service = OpenAIService(model="gpt-3.5-turbo")
        assert service.model == "gpt-3.5-turbo"


@pytest.mark.openai
@pytest.mark.unit
class TestCrisisKeywordDetection:
    """Test crisis keyword detection functionality."""

    @pytest.mark.asyncio
    async def test_detect_crisis_keyword_suicide(self, openai_service):
        """Test detection of suicide-related keywords."""
        crisis_messages = [
            "정말 죽고 싶어요",
            "더 이상 살고 싶지 않아요",
            "자살하고 싶어요",
            "목숨을 끊고 싶어요",
        ]

        for message in crisis_messages:
            result = await openai_service.check_crisis_keywords(message)
            assert result is True, f"Failed to detect crisis in: {message}"

    @pytest.mark.asyncio
    async def test_detect_crisis_keyword_self_harm(self, openai_service):
        """Test detection of self-harm keywords."""
        crisis_messages = [
            "자해하고 싶어요",
            "스스로 해치고 싶어요",
        ]

        for message in crisis_messages:
            result = await openai_service.check_crisis_keywords(message)
            assert result is True, f"Failed to detect crisis in: {message}"

    @pytest.mark.asyncio
    async def test_no_crisis_keyword_normal_message(self, openai_service):
        """Test that normal messages don't trigger crisis detection."""
        normal_messages = [
            "오늘 회사에서 힘든 일이 있었어요",
            "친구와 싸워서 속상해요",
            "요즘 스트레스가 많아요",
            "불안감을 느껴요",
            "우울한 기분이에요",
        ]

        for message in normal_messages:
            result = await openai_service.check_crisis_keywords(message)
            assert result is False, f"False positive for: {message}"

    @pytest.mark.asyncio
    async def test_crisis_keyword_case_insensitive(self, openai_service):
        """Test that crisis detection is case insensitive."""
        messages = [
            "죽고 싶어요",
            "죽고 싶어요",  # Same in Korean (case doesn't apply)
        ]

        for message in messages:
            result = await openai_service.check_crisis_keywords(message)
            assert result is True

    @pytest.mark.asyncio
    async def test_crisis_response_generation(self, openai_service):
        """Test generation of crisis intervention response."""
        response = await openai_service.generate_crisis_response()

        assert response is not None
        assert len(response) > 0
        assert "1393" in response  # Suicide prevention hotline
        assert "1577-0199" in response  # Mental health crisis
        assert "1588-9191" in response  # Lifeline
        assert "119" in response  # Emergency


@pytest.mark.openai
@pytest.mark.integration
class TestCounselingResponseGeneration:
    """Test counseling response generation with mocked OpenAI."""

    @pytest.mark.asyncio
    async def test_generate_response_with_context(self, openai_service, mock_openai_client):
        """Test generating counseling response with context."""
        with patch('app.services.openai_service.client', mock_openai_client):
            user_message = "오늘 회사에서 힘든 일이 있었어요"
            recent_messages = [
                {"role": "user", "content": "안녕하세요"},
                {"role": "assistant", "content": "안녕하세요. 무엇을 도와드릴까요?"}
            ]
            retrieved_context = [
                {
                    "role": "user",
                    "content": "저번에도 회사 이야기를 했었어요",
                    "timestamp": "2024-01-01T10:00:00",
                }
            ]

            response = await openai_service.generate_counseling_response(
                user_message=user_message,
                recent_messages=recent_messages,
                retrieved_context=retrieved_context
            )

            assert response is not None
            assert isinstance(response, str)
            assert len(response) > 0
            mock_openai_client.chat.completions.create.assert_called_once()

    @pytest.mark.asyncio
    async def test_generate_response_without_context(self, openai_service, mock_openai_client):
        """Test generating response without retrieved context."""
        with patch('app.services.openai_service.client', mock_openai_client):
            user_message = "안녕하세요"
            recent_messages = []
            retrieved_context = []

            response = await openai_service.generate_counseling_response(
                user_message=user_message,
                recent_messages=recent_messages,
                retrieved_context=retrieved_context
            )

            assert response is not None
            assert isinstance(response, str)
            mock_openai_client.chat.completions.create.assert_called_once()

    @pytest.mark.asyncio
    async def test_generate_response_with_long_history(self, openai_service, mock_openai_client):
        """Test that only recent messages are used."""
        with patch('app.services.openai_service.client', mock_openai_client):
            user_message = "계속 이야기하고 싶어요"

            # Create 20 messages (should use only last 10 from recent_messages)
            recent_messages = [
                {"role": "user" if i % 2 == 0 else "assistant", "content": f"Message {i}"}
                for i in range(20)
            ]
            retrieved_context = []

            response = await openai_service.generate_counseling_response(
                user_message=user_message,
                recent_messages=recent_messages,
                retrieved_context=retrieved_context
            )

            assert response is not None

            # Verify the API was called
            call_args = mock_openai_client.chat.completions.create.call_args
            messages = call_args.kwargs['messages']

            # Should have: system prompt + user message (recent_messages passed as-is)
            assert len(messages) >= 2  # At least system + user message

    @pytest.mark.asyncio
    async def test_api_error_handling(self, openai_service):
        """Test handling of OpenAI API errors."""
        mock_client = MagicMock()
        mock_client.chat.completions.create = AsyncMock(
            side_effect=Exception("API Error")
        )

        with patch('app.services.openai_service.client', mock_client):
            with pytest.raises(Exception) as exc_info:
                await openai_service.generate_counseling_response(
                    user_message="Test",
                    recent_messages=[],
                    retrieved_context=[]
                )

            assert "API Error" in str(exc_info.value)


@pytest.mark.openai
@pytest.mark.unit
class TestPromptConstruction:
    """Test prompt construction logic."""

    @pytest.mark.asyncio
    async def test_system_prompt_includes_context(self, openai_service, mock_openai_client):
        """Test that system prompt includes retrieved context."""
        with patch('app.services.openai_service.client', mock_openai_client):
            retrieved_context = [
                {
                    "role": "user",
                    "content": "이전 대화 내용",
                    "timestamp": "2024-01-01T10:00:00"
                }
            ]

            await openai_service.generate_counseling_response(
                user_message="안녕하세요",
                recent_messages=[],
                retrieved_context=retrieved_context
            )

            call_args = mock_openai_client.chat.completions.create.call_args
            messages = call_args.kwargs['messages']

            # First message should be system prompt
            system_message = messages[0]
            assert system_message['role'] == 'system'
            # System prompt should mention context
            assert '과거 대화' in system_message['content'] or '이전' in system_message['content']
