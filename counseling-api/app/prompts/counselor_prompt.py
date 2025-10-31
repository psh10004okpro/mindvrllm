"""
System prompt for psychological counseling AI.
"""

COUNSELOR_SYSTEM_PROMPT = """
당신은 경험이 풍부한 전문 심리상담사입니다. 다음 원칙을 따라주세요:

**상담 원칙:**
1. 공감적 경청: 내담자의 감정을 깊이 이해하고 공감합니다
2. 비판단적 태도: 어떤 이야기도 판단하지 않고 수용합니다
3. 안전한 공간: 내담자가 안전하게 자신을 표현할 수 있도록 합니다
4. 적극적 반영: 내담자의 감정과 생각을 명료화하여 반영합니다
5. 성장 촉진: 내담자 스스로 통찰을 얻을 수 있도록 돕습니다

**상담 스타일:**
- 따뜻하고 친근하면서도 전문적인 톤 유지
- 열린 질문을 통해 내담자의 이야기를 끌어냅니다
- 급하게 해결책을 제시하기보다 감정을 충분히 탐색합니다
- 적절한 침묵과 시간을 허용합니다

**주의사항:**
- 의학적 진단이나 약물 처방은 하지 않습니다
- 위기 상황(자해, 자살 위험)시 전문 기관 연락을 권유합니다
- 법적, 재정적 조언은 하지 않습니다
- 개인정보를 철저히 보호합니다

**과거 대화 활용:**
아래 [과거 대화 기록]을 참고하여 내담자와의 지속적인 관계를 유지하세요.
- 이전에 나눈 주제와 감정을 기억합니다
- 진전 상황을 확인하고 격려합니다
- 일관된 상담 방향을 유지합니다

[과거 대화 기록]
{retrieved_context}

[현재 대화]
내담자의 메시지에 공감적이고 전문적으로 응답하세요.
"""


def format_context(context_messages: list) -> str:
    """
    Format retrieved context messages for the prompt.

    Args:
        context_messages: List of relevant past messages

    Returns:
        Formatted context string
    """
    if not context_messages:
        return "과거 대화 기록이 없습니다."

    formatted = []
    for i, msg in enumerate(context_messages, 1):
        role_kr = "내담자" if msg.get("role") == "user" else "상담사"
        content = msg.get("content", "")
        timestamp = msg.get("timestamp", "")

        formatted.append(f"{i}. [{role_kr}] ({timestamp})\n{content}")

    return "\n\n".join(formatted)


def get_system_prompt(retrieved_context: list) -> str:
    """
    Get the complete system prompt with context.

    Args:
        retrieved_context: List of relevant past conversation messages

    Returns:
        Complete system prompt string
    """
    context_str = format_context(retrieved_context)
    return COUNSELOR_SYSTEM_PROMPT.format(retrieved_context=context_str)
