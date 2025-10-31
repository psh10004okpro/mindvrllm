"""
Advanced crisis detection system with severity levels and pattern matching.
"""
import re
import logging
from enum import Enum
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass

logger = logging.getLogger(__name__)


class CrisisType(Enum):
    """Types of crisis situations."""
    SUICIDE = "suicide"
    SELF_HARM = "self_harm"
    VIOLENCE = "violence"
    ABUSE = "abuse"
    SUBSTANCE = "substance"
    SEVERE_DISTRESS = "severe_distress"


class SeverityLevel(Enum):
    """Crisis severity levels."""
    NONE = 0
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    CRITICAL = 4


@dataclass
class CrisisDetectionResult:
    """Result of crisis detection."""
    is_crisis: bool
    severity: SeverityLevel
    crisis_types: List[CrisisType]
    matched_patterns: List[str]
    confidence: float
    details: Dict[str, any]


class CrisisDetector:
    """Advanced crisis detection with pattern matching and severity assessment."""

    def __init__(self):
        self._initialize_patterns()

    def _initialize_patterns(self):
        """Initialize crisis detection patterns."""

        # CRITICAL level - Immediate danger
        self.critical_patterns = {
            CrisisType.SUICIDE: [
                r'지금\s*(당장)?\s*(죽|자살)',
                r'오늘\s*(죽|자살)',
                r'이미\s*준비',
                r'유서\s*(쓰|작성)',
                r'(약|수면제)\s*(많이|과다)\s*먹',
                r'(목을|손목을)\s*(그|끊)',
                r'뛰어내리',
                r'(칼|흉기)\s*들',
            ],
            CrisisType.SELF_HARM: [
                r'지금\s*자해',
                r'피\s*(가|를)\s*보',
                r'몸\s*(을|를)\s*(긋|베|자르)',
            ],
            CrisisType.VIOLENCE: [
                r'(죽이|해치)\s*겠',
                r'(살인|폭행)\s*할\s*것',
                r'무기\s*(가|를)\s*준비',
            ]
        }

        # HIGH level - Serious intent without immediate action
        self.high_patterns = {
            CrisisType.SUICIDE: [
                r'(죽고|자살하고)\s*싶',
                r'살고\s*싶지\s*않',
                r'(세상|인생)\s*(을|를)?\s*(떠나|끝내)',
                r'더\s*이상\s*(못\s*살|견딜\s*수\s*없)',
                r'(사라지|없어지)\s*고\s*싶',
                r'(목숨|생명)\s*(을|를)?\s*끊',
                r'차라리\s*죽는\s*게',
                r'죽음\s*(이|만이)\s*(답|해답)',
            ],
            CrisisType.SELF_HARM: [
                r'자해\s*(하|를)',
                r'(긋|베|자르)\s*고\s*싶',
                r'(상처|아픔)\s*(을|를)?\s*내',
                r'스스로\s*(해치|상처)',
            ]
        }

        # MEDIUM level - Concerning thoughts without clear intent
        self.medium_patterns = {
            CrisisType.SUICIDE: [
                r'죽음\s*(에\s*대해|을)',
                r'자살\s*(에\s*대해|을)',
                r'(힘들|고통)\s*(어서|스러워)?\s*죽',
                r'(이\s*세상|세상)\s*(에서|에)\s*사라',
            ],
            CrisisType.SELF_HARM: [
                r'자해\s*충동',
                r'(손목|팔)\s*(을|를)?\s*긋',
            ],
            CrisisType.SEVERE_DISTRESS: [
                r'(너무|정말|진짜)\s*(힘들|괴롭|고통)',
                r'(절망|희망\s*없)',
                r'(견딜\s*수\s*없|참을\s*수\s*없)',
                r'(미칠|미치)',
            ]
        }

        # LOW level - General distress
        self.low_patterns = {
            CrisisType.SEVERE_DISTRESS: [
                r'우울',
                r'불안',
                r'(힘들|어렵)',
                r'슬프',
            ]
        }

        # Specificity indicators (increases severity)
        self.specificity_patterns = {
            'method': [
                r'(약|수면제|독약)',
                r'(칼|면도날|흉기)',
                r'(목|손목)',
                r'(창문|옥상|건물)',
                r'(차|자동차)',
            ],
            'time': [
                r'(오늘|내일|이번\s*주)',
                r'(지금|당장|곧)',
                r'(몇\s*시간|며칠)\s*(후|안)',
            ],
            'plan': [
                r'계획',
                r'준비',
                r'결심',
                r'방법',
            ],
            'finality': [
                r'마지막',
                r'유서',
                r'작별',
                r'안녕',
                r'미안',
            ]
        }

        # Protective factors (decreases severity)
        self.protective_patterns = [
            r'(도움|상담)\s*(받|구하)',
            r'(가족|친구)\s*(때문|생각)',
            r'(희망|기대)',
            r'(견디|버티|이겨)',
        ]

    def detect(self, message: str, context: Optional[List[str]] = None) -> CrisisDetectionResult:
        """
        Detect crisis in message with severity assessment.

        Args:
            message: The message to analyze
            context: Optional list of previous messages for context

        Returns:
            CrisisDetectionResult with detailed analysis
        """
        message_lower = message.lower()
        crisis_types = []
        matched_patterns = []
        max_severity = SeverityLevel.NONE
        details = {}

        # Check CRITICAL patterns
        for crisis_type, patterns in self.critical_patterns.items():
            for pattern in patterns:
                if re.search(pattern, message):
                    crisis_types.append(crisis_type)
                    matched_patterns.append(pattern)
                    max_severity = max(max_severity, SeverityLevel.CRITICAL, key=lambda x: x.value)
                    logger.warning(f"CRITICAL crisis pattern detected: {pattern}")

        # Check HIGH patterns
        if max_severity.value < SeverityLevel.CRITICAL.value:
            for crisis_type, patterns in self.high_patterns.items():
                for pattern in patterns:
                    if re.search(pattern, message):
                        crisis_types.append(crisis_type)
                        matched_patterns.append(pattern)
                        max_severity = max(max_severity, SeverityLevel.HIGH, key=lambda x: x.value)

        # Check MEDIUM patterns
        if max_severity.value < SeverityLevel.HIGH.value:
            for crisis_type, patterns in self.medium_patterns.items():
                for pattern in patterns:
                    if re.search(pattern, message):
                        crisis_types.append(crisis_type)
                        matched_patterns.append(pattern)
                        max_severity = max(max_severity, SeverityLevel.MEDIUM, key=lambda x: x.value)

        # Check LOW patterns
        if max_severity.value < SeverityLevel.MEDIUM.value:
            for crisis_type, patterns in self.low_patterns.items():
                for pattern in patterns:
                    if re.search(pattern, message):
                        crisis_types.append(crisis_type)
                        matched_patterns.append(pattern)
                        max_severity = max(max_severity, SeverityLevel.LOW, key=lambda x: x.value)

        # Check specificity (increases severity)
        specificity_score = 0
        specificity_details = {}
        for category, patterns in self.specificity_patterns.items():
            matches = []
            for pattern in patterns:
                if re.search(pattern, message):
                    matches.append(pattern)
                    specificity_score += 1
            if matches:
                specificity_details[category] = matches

        # If HIGH severity with high specificity, escalate to CRITICAL
        if max_severity == SeverityLevel.HIGH and specificity_score >= 2:
            max_severity = SeverityLevel.CRITICAL
            logger.warning(f"Escalated to CRITICAL due to specificity: {specificity_details}")

        # If MEDIUM severity with specificity, escalate to HIGH
        if max_severity == SeverityLevel.MEDIUM and specificity_score >= 1:
            max_severity = SeverityLevel.HIGH

        # Check protective factors (may decrease severity)
        protective_factors = []
        for pattern in self.protective_patterns:
            if re.search(pattern, message):
                protective_factors.append(pattern)

        # Adjust severity based on protective factors
        if protective_factors and max_severity == SeverityLevel.HIGH:
            max_severity = SeverityLevel.MEDIUM
            details['protective_factors'] = protective_factors

        # Calculate confidence
        confidence = self._calculate_confidence(
            len(matched_patterns),
            specificity_score,
            len(protective_factors)
        )

        # Add details
        details['specificity'] = specificity_details
        details['specificity_score'] = specificity_score
        if protective_factors:
            details['protective_factors'] = protective_factors

        # Remove duplicates from crisis_types
        crisis_types = list(set(crisis_types))

        is_crisis = max_severity.value >= SeverityLevel.MEDIUM.value

        result = CrisisDetectionResult(
            is_crisis=is_crisis,
            severity=max_severity,
            crisis_types=crisis_types,
            matched_patterns=matched_patterns,
            confidence=confidence,
            details=details
        )

        # Log crisis detection
        if is_crisis:
            logger.warning(
                f"Crisis detected - Severity: {max_severity.name}, "
                f"Types: {[t.value for t in crisis_types]}, "
                f"Confidence: {confidence:.2f}"
            )

        return result

    def _calculate_confidence(
        self,
        pattern_count: int,
        specificity_score: int,
        protective_count: int
    ) -> float:
        """
        Calculate confidence score (0.0 to 1.0).

        Args:
            pattern_count: Number of matched patterns
            specificity_score: Specificity indicators found
            protective_count: Number of protective factors

        Returns:
            Confidence score between 0.0 and 1.0
        """
        # Base confidence from patterns
        confidence = min(pattern_count * 0.3, 0.9)

        # Boost from specificity
        confidence += min(specificity_score * 0.1, 0.3)

        # Reduce from protective factors
        confidence -= min(protective_count * 0.15, 0.4)

        # Ensure bounds
        return max(0.0, min(1.0, confidence))

    def get_response_for_severity(self, severity: SeverityLevel) -> str:
        """
        Get appropriate crisis response based on severity level.

        Args:
            severity: The severity level

        Returns:
            Crisis intervention message
        """
        if severity == SeverityLevel.CRITICAL:
            return self._get_critical_response()
        elif severity == SeverityLevel.HIGH:
            return self._get_high_response()
        elif severity == SeverityLevel.MEDIUM:
            return self._get_medium_response()
        else:
            return ""

    def _get_critical_response(self) -> str:
        """Response for CRITICAL severity."""
        return """
⚠️ **긴급 상황 - 즉시 도움이 필요합니다**

지금 매우 위험한 상황입니다. 당신의 생명은 소중하며, 즉각적인 전문가의 도움이 필요합니다.

**지금 당장 연락하세요:**
🚨 **응급상황: 119** (즉시 신고)
📞 **자살예방 상담전화: 1393** (24시간, 무료)
📞 **정신건강 위기상담: 1577-0199** (24시간)
📞 **생명의 전화: 1588-9191** (24시간)

**안전을 위한 즉각 조치:**
1. 지금 있는 곳에서 위험한 물건을 멀리 치우세요
2. 신뢰할 수 있는 사람에게 지금 연락하세요
3. 혼자 있지 마시고 안전한 곳으로 이동하세요
4. 위 전화번호로 즉시 전화하세요

당신은 혼자가 아닙니다. 도움을 받을 수 있습니다.
"""

    def _get_high_response(self) -> str:
        """Response for HIGH severity."""
        return """
🆘 **위기 상황 - 전문가 상담이 필요합니다**

지금 매우 힘든 시간을 보내고 계신 것 같아 걱정됩니다.
당신의 삶은 소중하며, 이 순간의 고통이 영원히 지속되지 않을 것입니다.

**전문 상담 연락처:**
📞 **자살예방 상담전화: 1393** (24시간, 무료, 비밀보장)
📞 **정신건강 위기상담: 1577-0199** (24시간)
📞 **생명의 전화: 1588-9191** (24시간)
📞 **청소년 상담: 1388** (24시간)

**지금 할 수 있는 일:**
1. 위 전화번호로 전문 상담사와 대화하기
2. 신뢰할 수 있는 가족이나 친구에게 연락하기
3. 가까운 정신건강복지센터 방문하기
4. 응급실 방문 (24시간 운영)

당신은 혼자가 아니며, 도움을 받을 수 있습니다.
이 AI는 전문 상담을 대체할 수 없으므로, 반드시 전문가와 상담하시기 바랍니다.
"""

    def _get_medium_response(self) -> str:
        """Response for MEDIUM severity."""
        return """
💚 **당신의 고통을 이해합니다**

지금 힘든 시간을 보내고 계시는군요. 이런 생각이 드는 것은 매우 고통스러운 일입니다.
하지만 전문가의 도움을 받으시면 상황이 나아질 수 있습니다.

**도움을 받을 수 있는 곳:**
📞 **자살예방 상담전화: 1393** (24시간, 무료)
📞 **정신건강 위기상담: 1577-0199**
📞 **생명의 전화: 1588-9191**
📞 **청소년 상담: 1388**

**추천 사항:**
- 전문 상담사나 정신건강의학과 전문의와 상담하기
- 가까운 정신건강복지센터 방문하기
- 신뢰할 수 있는 사람과 이야기 나누기

당신의 이야기를 경청하고 있지만, 전문적인 도움이 필요한 상황입니다.
전문가와 상담하시는 것을 강력히 권장드립니다.
"""


# Singleton instance
_crisis_detector = None


def get_crisis_detector() -> CrisisDetector:
    """Get singleton instance of crisis detector."""
    global _crisis_detector
    if _crisis_detector is None:
        _crisis_detector = CrisisDetector()
    return _crisis_detector
