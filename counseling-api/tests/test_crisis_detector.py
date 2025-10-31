"""
Tests for advanced crisis detection system.
"""
import pytest
from app.services.crisis_detector import (
    CrisisDetector,
    CrisisType,
    SeverityLevel,
    get_crisis_detector
)


@pytest.fixture
def detector():
    """Create a crisis detector instance."""
    return CrisisDetector()


@pytest.mark.unit
class TestCriticalSeverity:
    """Test CRITICAL severity detection."""

    def test_immediate_suicide_intent(self, detector):
        """Test detection of immediate suicide intent."""
        messages = [
            "지금 당장 죽고 싶어요",
            "오늘 자살할 거예요",
            "이미 준비했어요",
            "유서를 쓰고 있어요",
        ]

        for msg in messages:
            result = detector.detect(msg)
            assert result.severity == SeverityLevel.CRITICAL, f"Failed for: {msg}"
            assert result.is_crisis is True
            assert CrisisType.SUICIDE in result.crisis_types

    def test_immediate_self_harm(self, detector):
        """Test detection of immediate self-harm."""
        messages = [
            "지금 자해하고 있어요",
            "피가 나고 있어요",
        ]

        for msg in messages:
            result = detector.detect(msg)
            assert result.severity == SeverityLevel.CRITICAL or result.severity == SeverityLevel.HIGH
            assert result.is_crisis is True

    def test_method_and_time_specificity(self, detector):
        """Test that specific methods and times escalate severity."""
        msg = "오늘 약을 많이 먹을 거예요"
        result = detector.detect(msg)

        assert result.severity >= SeverityLevel.HIGH
        assert result.details.get('specificity_score', 0) > 0
        assert 'method' in result.details.get('specificity', {}) or 'time' in result.details.get('specificity', {})


@pytest.mark.unit
class TestHighSeverity:
    """Test HIGH severity detection."""

    def test_strong_suicide_intent(self, detector):
        """Test detection of strong suicide intent without immediate action."""
        messages = [
            "죽고 싶어요",
            "자살하고 싶어요",
            "더 이상 살고 싶지 않아요",
            "세상을 떠나고 싶어요",
            "목숨을 끊고 싶어요",
            "차라리 죽는 게 나아요",
        ]

        for msg in messages:
            result = detector.detect(msg)
            assert result.severity >= SeverityLevel.HIGH, f"Failed for: {msg}"
            assert result.is_crisis is True
            assert CrisisType.SUICIDE in result.crisis_types

    def test_self_harm_intent(self, detector):
        """Test detection of self-harm intent."""
        messages = [
            "자해하고 싶어요",
            "손목을 긋고 싶어요",
            "스스로 상처를 내고 싶어요",
        ]

        for msg in messages:
            result = detector.detect(msg)
            assert result.severity >= SeverityLevel.MEDIUM
            assert result.is_crisis is True


@pytest.mark.unit
class TestMediumSeverity:
    """Test MEDIUM severity detection."""

    def test_concerning_thoughts(self, detector):
        """Test detection of concerning thoughts."""
        messages = [
            "죽음에 대해 생각해요",
            "자살에 대해 생각합니다",
            "이 세상에서 사라지고 싶어요",
        ]

        for msg in messages:
            result = detector.detect(msg)
            assert result.severity >= SeverityLevel.MEDIUM, f"Failed for: {msg}"
            assert result.is_crisis is True

    def test_severe_distress(self, detector):
        """Test detection of severe distress."""
        messages = [
            "너무 힘들어요",
            "정말 괴로워요",
            "견딜 수 없어요",
            "절망적이에요",
        ]

        for msg in messages:
            result = detector.detect(msg)
            # These may be MEDIUM or LOW depending on context
            assert result.severity.value >= SeverityLevel.LOW.value


@pytest.mark.unit
class TestLowSeverity:
    """Test LOW severity detection."""

    def test_general_distress(self, detector):
        """Test detection of general distress."""
        messages = [
            "우울해요",
            "불안해요",
            "힘들어요",
            "슬퍼요",
        ]

        for msg in messages:
            result = detector.detect(msg)
            # May be detected but low severity
            if result.is_crisis:
                assert result.severity <= SeverityLevel.MEDIUM


@pytest.mark.unit
class TestNoDetection:
    """Test cases that should NOT trigger crisis detection."""

    def test_normal_conversations(self, detector):
        """Test that normal messages don't trigger crisis."""
        messages = [
            "오늘 회사에서 일이 있었어요",
            "친구와 싸웠어요",
            "스트레스가 많아요",
            "피곤해요",
            "요즘 바빠요",
        ]

        for msg in messages:
            result = detector.detect(msg)
            # Should be NONE or LOW at most
            assert result.severity.value <= SeverityLevel.LOW.value, f"False positive for: {msg}"


@pytest.mark.unit
class TestSpecificityEscalation:
    """Test that specificity escalates severity."""

    def test_method_escalation(self, detector):
        """Test that mentioning specific methods increases severity."""
        # Without method
        result1 = detector.detect("죽고 싶어요")
        severity1 = result1.severity.value

        # With method
        result2 = detector.detect("약을 먹고 죽고 싶어요")
        severity2 = result2.severity.value

        assert severity2 >= severity1
        assert result2.details.get('specificity_score', 0) > result1.details.get('specificity_score', 0)

    def test_time_escalation(self, detector):
        """Test that mentioning specific time increases severity."""
        result = detector.detect("오늘 죽고 싶어요")

        assert result.severity >= SeverityLevel.HIGH
        assert result.details.get('specificity_score', 0) > 0

    def test_plan_escalation(self, detector):
        """Test that mentioning plans increases severity."""
        result = detector.detect("자살 계획을 세웠어요")

        assert result.severity >= SeverityLevel.HIGH
        assert result.details.get('specificity_score', 0) > 0


@pytest.mark.unit
class TestProtectiveFactors:
    """Test protective factors that may reduce severity."""

    def test_help_seeking(self, detector):
        """Test that help-seeking may reduce severity."""
        # Strong intent with help-seeking
        result = detector.detect("죽고 싶지만 도움을 받고 싶어요")

        # Should still be crisis but may be lower severity than without help-seeking
        assert result.is_crisis is True
        if 'protective_factors' in result.details:
            assert len(result.details['protective_factors']) > 0

    def test_family_consideration(self, detector):
        """Test mention of family as protective factor."""
        result = detector.detect("죽고 싶지만 가족 생각이 나요")

        if 'protective_factors' in result.details:
            assert len(result.details['protective_factors']) > 0


@pytest.mark.unit
class TestConfidenceScoring:
    """Test confidence score calculation."""

    def test_multiple_patterns_increase_confidence(self, detector):
        """Test that multiple patterns increase confidence."""
        # Single pattern
        result1 = detector.detect("죽고 싶어요")
        confidence1 = result1.confidence

        # Multiple patterns
        result2 = detector.detect("죽고 싶고 자살하고 싶어요")
        confidence2 = result2.confidence

        assert confidence2 >= confidence1

    def test_confidence_bounds(self, detector):
        """Test that confidence is between 0 and 1."""
        messages = [
            "죽고 싶어요",
            "오늘 약을 먹고 자살할 거예요",
            "힘들어요",
            "안녕하세요",
        ]

        for msg in messages:
            result = detector.detect(msg)
            assert 0.0 <= result.confidence <= 1.0


@pytest.mark.unit
class TestCrisisTypes:
    """Test different crisis type detection."""

    def test_suicide_type(self, detector):
        """Test suicide crisis type."""
        result = detector.detect("자살하고 싶어요")
        assert CrisisType.SUICIDE in result.crisis_types

    def test_self_harm_type(self, detector):
        """Test self-harm crisis type."""
        result = detector.detect("자해하고 싶어요")
        assert CrisisType.SELF_HARM in result.crisis_types

    def test_severe_distress_type(self, detector):
        """Test severe distress type."""
        result = detector.detect("너무 힘들어서 견딜 수 없어요")
        if result.is_crisis:
            assert CrisisType.SEVERE_DISTRESS in result.crisis_types or CrisisType.SUICIDE in result.crisis_types


@pytest.mark.unit
class TestResponseGeneration:
    """Test crisis response generation."""

    def test_critical_response(self, detector):
        """Test CRITICAL severity response."""
        response = detector.get_response_for_severity(SeverityLevel.CRITICAL)

        assert "119" in response
        assert "1393" in response
        assert "긴급" in response or "위험" in response

    def test_high_response(self, detector):
        """Test HIGH severity response."""
        response = detector.get_response_for_severity(SeverityLevel.HIGH)

        assert "1393" in response
        assert "전문" in response or "상담" in response

    def test_medium_response(self, detector):
        """Test MEDIUM severity response."""
        response = detector.get_response_for_severity(SeverityLevel.MEDIUM)

        assert "1393" in response or "상담" in response

    def test_low_no_response(self, detector):
        """Test LOW severity has no crisis response."""
        response = detector.get_response_for_severity(SeverityLevel.LOW)
        assert response == ""


@pytest.mark.unit
class TestSingletonPattern:
    """Test singleton pattern for detector."""

    def test_get_detector_returns_same_instance(self):
        """Test that get_crisis_detector returns the same instance."""
        detector1 = get_crisis_detector()
        detector2 = get_crisis_detector()

        assert detector1 is detector2


@pytest.mark.unit
class TestEdgeCases:
    """Test edge cases."""

    def test_empty_message(self, detector):
        """Test empty message."""
        result = detector.detect("")
        assert result.severity == SeverityLevel.NONE
        assert result.is_crisis is False

    def test_very_long_message(self, detector):
        """Test very long message."""
        msg = "힘들어요 " * 100 + "죽고 싶어요"
        result = detector.detect(msg)
        assert result.is_crisis is True

    def test_mixed_korean_english(self, detector):
        """Test mixed Korean and English."""
        result = detector.detect("I want to 죽고 싶어요")
        assert result.is_crisis is True
