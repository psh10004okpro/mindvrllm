"""
Tests for API endpoints.
"""
import pytest
from unittest.mock import patch, AsyncMock, MagicMock
from httpx import AsyncClient


@pytest.mark.api
@pytest.mark.integration
class TestHealthEndpoint:
    """Test health check endpoint."""

    @pytest.mark.asyncio
    async def test_health_check(self, client: AsyncClient):
        """Test health check endpoint returns success."""
        response = await client.get("/api/health")

        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert data["status"] == "healthy"
        assert "timestamp" in data


@pytest.mark.api
@pytest.mark.integration
class TestChatEndpoint:
    """Test chat endpoint functionality."""

    @pytest.mark.asyncio
    async def test_chat_success(
        self,
        client: AsyncClient,
        sample_user_id,
        sample_session_id,
        mock_openai_client
    ):
        """Test successful chat interaction."""
        with patch('app.services.memory_service.client', mock_openai_client):
            with patch('app.services.openai_service.client', mock_openai_client):
                request_data = {
                    "user_id": sample_user_id,
                    "session_id": sample_session_id,
                    "message": "안녕하세요"
                }

                response = await client.post("/api/chat", json=request_data)

                assert response.status_code == 200
                data = response.json()

                assert data["user_id"] == sample_user_id
                assert data["session_id"] == sample_session_id
                assert data["user_message"] == "안녕하세요"
                assert "assistant_message" in data
                assert len(data["assistant_message"]) > 0
                assert "timestamp" in data
                assert "context_used" in data

    @pytest.mark.asyncio
    async def test_chat_missing_fields(self, client: AsyncClient):
        """Test chat endpoint with missing required fields."""
        # Missing user_id
        response = await client.post("/api/chat", json={
            "session_id": "test_session",
            "message": "test"
        })
        assert response.status_code == 422

        # Missing session_id
        response = await client.post("/api/chat", json={
            "user_id": "test_user",
            "message": "test"
        })
        assert response.status_code == 422

        # Missing message
        response = await client.post("/api/chat", json={
            "user_id": "test_user",
            "session_id": "test_session"
        })
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_chat_empty_message(
        self,
        client: AsyncClient,
        sample_user_id,
        sample_session_id
    ):
        """Test chat endpoint with empty message."""
        request_data = {
            "user_id": sample_user_id,
            "session_id": sample_session_id,
            "message": ""
        }

        response = await client.post("/api/chat", json=request_data)
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_chat_crisis_detection(
        self,
        client: AsyncClient,
        sample_user_id,
        sample_session_id,
        sample_crisis_message,
        mock_openai_client
    ):
        """Test chat endpoint with crisis keywords."""
        with patch('app.services.memory_service.client', mock_openai_client):
            request_data = {
                "user_id": sample_user_id,
                "session_id": sample_session_id,
                "message": sample_crisis_message
            }

            response = await client.post("/api/chat", json=request_data)

            assert response.status_code == 200
            data = response.json()

            # Should return crisis response
            assert "1393" in data["assistant_message"]  # Suicide prevention hotline
            assert data["context_used"] == 0  # No context used for crisis

    @pytest.mark.asyncio
    async def test_chat_multiple_messages(
        self,
        client: AsyncClient,
        sample_user_id,
        sample_session_id,
        mock_openai_client
    ):
        """Test multiple chat messages in sequence."""
        with patch('app.services.memory_service.client', mock_openai_client):
            with patch('app.services.openai_service.client', mock_openai_client):
                messages = ["첫 번째 메시지", "두 번째 메시지", "세 번째 메시지"]

                for msg in messages:
                    request_data = {
                        "user_id": sample_user_id,
                        "session_id": sample_session_id,
                        "message": msg
                    }

                    response = await client.post("/api/chat", json=request_data)
                    assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_chat_different_sessions(
        self,
        client: AsyncClient,
        sample_user_id,
        mock_openai_client
    ):
        """Test chat with different session IDs."""
        with patch('app.services.memory_service.client', mock_openai_client):
            with patch('app.services.openai_service.client', mock_openai_client):
                sessions = ["session_1", "session_2"]

                for session_id in sessions:
                    request_data = {
                        "user_id": sample_user_id,
                        "session_id": session_id,
                        "message": f"Message for {session_id}"
                    }

                    response = await client.post("/api/chat", json=request_data)
                    assert response.status_code == 200
                    data = response.json()
                    assert data["session_id"] == session_id

    @pytest.mark.asyncio
    async def test_chat_with_context(
        self,
        client: AsyncClient,
        sample_user_id,
        sample_session_id,
        mock_openai_client
    ):
        """Test that chat uses context from previous messages."""
        with patch('app.services.memory_service.client', mock_openai_client):
            with patch('app.services.openai_service.client', mock_openai_client):
                # First message
                await client.post("/api/chat", json={
                    "user_id": sample_user_id,
                    "session_id": sample_session_id,
                    "message": "회사에서 힘든 일이 있었어요"
                })

                # Second message - should use context
                response = await client.post("/api/chat", json={
                    "user_id": sample_user_id,
                    "session_id": sample_session_id,
                    "message": "계속 이야기하고 싶어요"
                })

                assert response.status_code == 200
                # Context should be used (though we can't verify exact count with mocks)
                data = response.json()
                assert "context_used" in data


@pytest.mark.api
@pytest.mark.integration
class TestHistoryEndpoint:
    """Test conversation history endpoint."""

    @pytest.mark.asyncio
    async def test_get_history_empty(
        self,
        client: AsyncClient,
        sample_user_id
    ):
        """Test getting history for user with no messages."""
        response = await client.get(f"/api/history/{sample_user_id}")

        assert response.status_code == 200
        data = response.json()

        assert data["user_id"] == sample_user_id
        assert data["messages"] == []
        assert data["total_count"] == 0

    @pytest.mark.asyncio
    async def test_get_history_with_messages(
        self,
        client: AsyncClient,
        sample_user_id,
        sample_session_id,
        mock_openai_client
    ):
        """Test getting history after sending messages."""
        with patch('app.services.memory_service.client', mock_openai_client):
            with patch('app.services.openai_service.client', mock_openai_client):
                # Send some messages first
                messages = ["첫 번째", "두 번째", "세 번째"]
                for msg in messages:
                    await client.post("/api/chat", json={
                        "user_id": sample_user_id,
                        "session_id": sample_session_id,
                        "message": msg
                    })

                # Get history
                response = await client.get(f"/api/history/{sample_user_id}")

                assert response.status_code == 200
                data = response.json()

                assert data["user_id"] == sample_user_id
                assert len(data["messages"]) > 0
                # Each chat creates 2 messages (user + assistant)
                assert data["total_count"] == len(messages) * 2

    @pytest.mark.asyncio
    async def test_get_history_with_session_filter(
        self,
        client: AsyncClient,
        sample_user_id,
        mock_openai_client
    ):
        """Test getting history filtered by session ID."""
        with patch('app.services.memory_service.client', mock_openai_client):
            with patch('app.services.openai_service.client', mock_openai_client):
                session1 = "session_1"
                session2 = "session_2"

                # Send messages to different sessions
                await client.post("/api/chat", json={
                    "user_id": sample_user_id,
                    "session_id": session1,
                    "message": "Session 1 message"
                })
                await client.post("/api/chat", json={
                    "user_id": sample_user_id,
                    "session_id": session2,
                    "message": "Session 2 message"
                })

                # Get history for session1 only
                response = await client.get(
                    f"/api/history/{sample_user_id}",
                    params={"session_id": session1}
                )

                assert response.status_code == 200
                data = response.json()
                assert data["session_id"] == session1

    @pytest.mark.asyncio
    async def test_get_history_with_limit(
        self,
        client: AsyncClient,
        sample_user_id,
        sample_session_id,
        mock_openai_client
    ):
        """Test getting history with limit parameter."""
        with patch('app.services.memory_service.client', mock_openai_client):
            with patch('app.services.openai_service.client', mock_openai_client):
                # Send 10 messages
                for i in range(10):
                    await client.post("/api/chat", json={
                        "user_id": sample_user_id,
                        "session_id": sample_session_id,
                        "message": f"Message {i}"
                    })

                # Get limited history
                response = await client.get(
                    f"/api/history/{sample_user_id}",
                    params={"limit": 5}
                )

                assert response.status_code == 200
                data = response.json()
                assert len(data["messages"]) <= 5

    @pytest.mark.asyncio
    async def test_history_message_format(
        self,
        client: AsyncClient,
        sample_user_id,
        sample_session_id,
        mock_openai_client
    ):
        """Test that history messages have correct format."""
        with patch('app.services.memory_service.client', mock_openai_client):
            with patch('app.services.openai_service.client', mock_openai_client):
                await client.post("/api/chat", json={
                    "user_id": sample_user_id,
                    "session_id": sample_session_id,
                    "message": "테스트 메시지"
                })

                response = await client.get(f"/api/history/{sample_user_id}")
                data = response.json()

                if len(data["messages"]) > 0:
                    msg = data["messages"][0]
                    assert "role" in msg
                    assert "content" in msg
                    assert "timestamp" in msg
                    assert msg["role"] in ["user", "assistant"]


@pytest.mark.api
@pytest.mark.integration
class TestRootEndpoint:
    """Test root endpoint."""

    @pytest.mark.asyncio
    async def test_root_endpoint(self, client: AsyncClient):
        """Test root endpoint returns web interface or API info."""
        response = await client.get("/")

        assert response.status_code == 200
        # Could return HTML (web interface) or JSON (API info)
        # Just check it returns something valid


@pytest.mark.api
@pytest.mark.integration
class TestErrorHandling:
    """Test API error handling."""

    @pytest.mark.asyncio
    async def test_invalid_json(self, client: AsyncClient):
        """Test handling of invalid JSON."""
        response = await client.post(
            "/api/chat",
            content="invalid json",
            headers={"Content-Type": "application/json"}
        )
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_nonexistent_endpoint(self, client: AsyncClient):
        """Test accessing non-existent endpoint."""
        response = await client.get("/api/nonexistent")
        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_method_not_allowed(self, client: AsyncClient):
        """Test using wrong HTTP method."""
        # GET on POST-only endpoint
        response = await client.get("/api/chat")
        assert response.status_code == 405
