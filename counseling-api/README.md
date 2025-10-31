# Psychological Counseling API

AI 기반 심리상담 서비스를 위한 REST API입니다. OpenAI GPT-4와 pgvector를 활용하여 장기 기억 기능을 갖춘 전문적인 심리상담을 제공합니다.

## 주요 기능

- **웹 채팅 인터페이스**: 브라우저에서 바로 테스트 가능한 실시간 채팅 UI
- **AI 심리상담**: GPT-4를 활용한 전문적이고 공감적인 상담 응답
- **장기 기억 시스템**: pgvector를 통한 벡터 임베딩 기반 과거 대화 검색
- **세션 관리**: 사용자별, 세션별 대화 기록 관리
- **위기 감지**: 자해/자살 관련 키워드 감지 및 적절한 대응
- **대화 이력 조회**: 사용자별 전체 대화 내역 조회

## 기술 스택

- **FastAPI**: 고성능 비동기 웹 프레임워크
- **OpenAI GPT-4**: 대화 생성 및 심리상담
- **PostgreSQL + pgvector**: 벡터 임베딩 저장 및 유사도 검색
- **SQLAlchemy**: 비동기 ORM
- **Pydantic**: 데이터 검증

## 프로젝트 구조

```
counseling-api/
├── app/
│   ├── main.py                 # FastAPI 애플리케이션 진입점
│   ├── database.py             # 데이터베이스 설정 및 모델
│   ├── models.py               # Pydantic 모델
│   ├── routers/
│   │   └── chat.py            # 채팅 엔드포인트
│   ├── services/
│   │   ├── openai_service.py  # OpenAI API 통합
│   │   └── memory_service.py  # 메모리 및 벡터 검색
│   └── prompts/
│       └── counselor_prompt.py # 상담사 시스템 프롬프트
├── static/
│   ├── index.html              # 웹 채팅 인터페이스
│   ├── css/
│   │   └── style.css          # 스타일시트
│   └── js/
│       └── app.js             # 채팅 로직
├── requirements.txt
├── docker-compose.yml
├── Dockerfile
├── .env.example
└── README.md
```

## 설치 및 실행

### 1. 환경 설정

```bash
# 저장소 클론
cd counseling-api

# 환경 변수 파일 생성
cp .env.example .env

# .env 파일을 열어 OpenAI API 키 설정
# OPENAI_API_KEY=your_api_key_here
```

### 2. Docker Compose로 실행 (권장)

```bash
# Docker Compose로 PostgreSQL과 API 실행
docker-compose up -d

# 로그 확인
docker-compose logs -f api
```

API는 `http://localhost:8000`에서 실행됩니다.

**🎉 웹 인터페이스 접속:**
- 메인 페이지: `http://localhost:8000`
- 브라우저에서 바로 AI 상담사와 대화할 수 있습니다!

### 3. 로컬 개발 환경

```bash
# 가상환경 생성
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 의존성 설치
pip install -r requirements.txt

# PostgreSQL with pgvector 실행 (Docker)
docker-compose up -d postgres

# API 서버 실행
python -m app.main
```

## 웹 인터페이스 사용법

### 빠른 시작

1. **서버 실행 후 브라우저 접속**
   ```
   http://localhost:8000
   ```

2. **사용자 정보 입력**
   - 사용자 ID: 고유한 식별자 (예: user123)
   - 세션 ID: 대화 세션 식별자 (예: session456)
   - 같은 세션 ID를 사용하면 대화가 이어집니다

3. **대화 시작**
   - 메시지 입력창에 마음 편하게 이야기를 작성하세요
   - "전송" 버튼 클릭 또는 `Shift + Enter`로 전송
   - AI 상담사가 공감적으로 응답합니다

### 주요 기능

- **실시간 대화**: AI 상담사와 실시간으로 대화
- **로컬 저장**: 브라우저에 대화 내역 자동 저장
- **대화 초기화**: 새로운 세션으로 대화 시작
- **상태 모니터링**: 메시지 수, 사용된 컨텍스트, API 상태 확인
- **반응형 디자인**: 모바일, 태블릿, 데스크톱 모두 지원

### 웹 인터페이스 특징

- **직관적인 UI**: 카카오톡 스타일의 친숙한 채팅 인터페이스
- **자동 스크롤**: 새 메시지 수신 시 자동으로 하단 스크롤
- **로딩 인디케이터**: AI 응답 대기 중 시각적 피드백
- **에러 처리**: 네트워크 오류 시 친절한 안내 메시지
- **API 문서 링크**: 개발자를 위한 API 문서 바로가기

## API 사용법

### API 문서

서버 실행 후 다음 URL에서 대화형 API 문서를 확인할 수 있습니다:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

### 엔드포인트

#### 1. POST /api/chat - 심리상담 메시지 전송

```bash
curl -X POST "http://localhost:8000/api/chat" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "user123",
    "session_id": "session456",
    "message": "오늘 회사에서 힘든 일이 있었어요."
  }'
```

**응답 예시:**
```json
{
  "user_id": "user123",
  "session_id": "session456",
  "user_message": "오늘 회사에서 힘든 일이 있었어요.",
  "assistant_message": "회사에서 힘든 일을 겪으셨군요. 어떤 일이 있었는지 자세히 말씀해 주실 수 있나요? 그 경험이 당신에게 어떤 감정을 불러일으켰나요?",
  "timestamp": "2024-01-01T12:00:00Z",
  "context_used": 3
}
```

#### 2. GET /api/history/{user_id} - 대화 기록 조회

```bash
# 특정 사용자의 전체 대화 기록
curl "http://localhost:8000/api/history/user123"

# 특정 세션의 대화 기록
curl "http://localhost:8000/api/history/user123?session_id=session456"

# 최근 50개 메시지만 조회
curl "http://localhost:8000/api/history/user123?limit=50"
```

**응답 예시:**
```json
{
  "user_id": "user123",
  "session_id": "session456",
  "messages": [
    {
      "role": "user",
      "content": "오늘 회사에서 힘든 일이 있었어요.",
      "timestamp": "2024-01-01T12:00:00Z"
    },
    {
      "role": "assistant",
      "content": "회사에서 힘든 일을 겪으셨군요...",
      "timestamp": "2024-01-01T12:00:05Z"
    }
  ],
  "total_count": 2
}
```

#### 3. GET /api/health - 헬스 체크

```bash
curl "http://localhost:8000/api/health"
```

### Python 클라이언트 예시

```python
import requests

API_URL = "http://localhost:8000"

def send_message(user_id: str, session_id: str, message: str):
    """심리상담 메시지 전송"""
    response = requests.post(
        f"{API_URL}/api/chat",
        json={
            "user_id": user_id,
            "session_id": session_id,
            "message": message
        }
    )
    return response.json()

def get_history(user_id: str, session_id: str = None):
    """대화 기록 조회"""
    params = {"session_id": session_id} if session_id else {}
    response = requests.get(
        f"{API_URL}/api/history/{user_id}",
        params=params
    )
    return response.json()

# 사용 예시
if __name__ == "__main__":
    user_id = "user123"
    session_id = "session456"

    # 상담 메시지 전송
    result = send_message(
        user_id=user_id,
        session_id=session_id,
        message="최근에 불안감이 자주 느껴져요."
    )
    print("AI 응답:", result["assistant_message"])

    # 대화 기록 조회
    history = get_history(user_id=user_id, session_id=session_id)
    print(f"전체 메시지 수: {history['total_count']}")
```

## 장기 기억 시스템

이 API의 핵심 기능은 벡터 임베딩을 활용한 장기 기억 시스템입니다:

1. **대화 저장**: 모든 메시지는 텍스트와 함께 벡터 임베딩으로 저장됩니다.
2. **컨텍스트 검색**: 새 질문이 들어오면 유사한 과거 대화를 자동으로 검색합니다.
3. **프롬프트 통합**: 검색된 과거 대화를 시스템 프롬프트에 포함하여 일관성 있는 상담을 제공합니다.

```
[새 질문] → [벡터 임베딩] → [유사도 검색] → [과거 대화 5개 검색]
    ↓
[시스템 프롬프트 + 과거 대화 + 최근 10개 메시지 + 새 질문]
    ↓
[GPT-4] → [공감적 상담 응답]
```

## 고급 위기 감지 시스템

이 API는 정교한 패턴 매칭과 심각도 평가를 사용하는 고급 위기 감지 시스템을 포함합니다:

### 심각도 레벨

- **CRITICAL (위급)**: 즉각적인 위험 - 즉시 응급 대응 필요
  - 예: "지금 당장 죽을 거예요", "오늘 자살할 거예요"
  - 응답: 119, 1393 즉시 연락 안내, 안전 조치 안내

- **HIGH (높음)**: 강한 의도 - 전문가 개입 필요
  - 예: "죽고 싶어요", "자살하고 싶어요"
  - 응답: 전문 상담 연락처, 위기 개입 정보

- **MEDIUM (중간)**: 우려되는 생각 - 전문가 상담 권장
  - 예: "죽음에 대해 생각해요", "너무 힘들어서 견딜 수 없어요"
  - 응답: 상담 권유, 지원 정보

- **LOW (낮음)**: 일반적 고통 - 지원 정보 제공
  - 예: "우울해요", "힘들어요"

### 감지 기능

1. **패턴 매칭**: 정규표현식 기반 고급 패턴 인식
2. **구체성 평가**: 수단, 시간, 계획 언급 시 심각도 상승
   - 수단: "약", "칼", "건물"
   - 시간: "오늘", "지금", "내일"
   - 계획: "준비했어요", "계획을 세웠어요"
3. **보호 요인 감지**: 도움 요청, 가족 언급 시 심각도 조정
4. **신뢰도 점수**: 0.0~1.0 범위의 감지 신뢰도

### 위기 유형

- `SUICIDE`: 자살 관련
- `SELF_HARM`: 자해 관련
- `VIOLENCE`: 폭력 관련
- `SEVERE_DISTRESS`: 심각한 고통

### 예시

```python
# 위기 감지 예시
message = "오늘 약을 먹고 자살할 거예요"

# 감지 결과:
# - Severity: CRITICAL
# - Types: [SUICIDE]
# - Confidence: 0.95
# - Specificity: {method: ["약"], time: ["오늘"]}
# - Response: 119 즉시 연락 안내
```

### 로깅

모든 위기 감지 이벤트는 상세히 로깅됩니다:
- 심각도 레벨
- 감지된 위기 유형
- 매칭된 패턴
- 신뢰도 점수
- 구체성 세부 정보

## 환경 변수

| 변수명 | 설명 | 기본값 |
|--------|------|--------|
| `OPENAI_API_KEY` | OpenAI API 키 (필수) | - |
| `DATABASE_URL` | PostgreSQL 연결 URL | `postgresql+asyncpg://postgres:postgres@localhost:5432/counseling_db` |
| `MAX_CONTEXT_MESSAGES` | 프롬프트에 포함할 최근 메시지 수 | `10` |
| `LOG_LEVEL` | 로깅 레벨 | `INFO` |
| `HOST` | API 서버 호스트 | `0.0.0.0` |
| `PORT` | API 서버 포트 | `8000` |

## 주의사항

### 의료 면책 조항

이 API는 교육 및 연구 목적으로 제작되었습니다. 실제 심리상담을 대체할 수 없으며, 다음 사항을 유의하세요:

- 의학적 진단이나 치료를 제공하지 않습니다.
- 위기 상황에서는 즉시 전문가에게 연락하세요.
- 실제 심리적 문제가 있다면 자격을 갖춘 전문가와 상담하세요.

### 보안

- `.env` 파일은 절대 저장소에 커밋하지 마세요.
- 프로덕션 환경에서는 CORS 설정을 적절히 제한하세요.
- OpenAI API 키를 안전하게 관리하세요.

## 개발

### 테스트

이 프로젝트는 pytest를 사용한 포괄적인 테스트 스위트를 포함합니다.

#### 테스트 설치

```bash
# 개발 의존성 설치
pip install -r requirements-dev.txt
```

#### 테스트 실행

```bash
# 전체 테스트 실행
pytest

# 상세 출력과 함께 실행
pytest -v

# 특정 테스트 파일 실행
pytest tests/test_api_endpoints.py

# 특정 테스트 클래스 실행
pytest tests/test_openai_service.py::TestCrisisKeywordDetection

# 특정 마커로 필터링
pytest -m unit           # 유닛 테스트만
pytest -m integration    # 통합 테스트만
pytest -m api            # API 테스트만
pytest -m memory         # 메모리 서비스 테스트만
pytest -m openai         # OpenAI 서비스 테스트만

# 커버리지 리포트 생성
pytest --cov=app --cov-report=html
# 결과는 htmlcov/index.html에서 확인

# 느린 테스트 제외
pytest -m "not slow"
```

#### 테스트 구조

```
tests/
├── __init__.py
├── conftest.py                 # 공통 fixtures
├── test_database.py            # 데이터베이스 모델 테스트
├── test_openai_service.py      # OpenAI 서비스 및 위기 키워드 테스트
├── test_memory_service.py      # 장기기억 시스템 테스트
└── test_api_endpoints.py       # API 엔드포인트 테스트
```

#### 테스트 커버리지

현재 테스트는 다음을 포함합니다:

**유닛 테스트:**
- ✅ 데이터베이스 모델 생성/조회/삭제
- ✅ 위기 키워드 감지 (자살, 자해 등)
- ✅ 임베딩 생성
- ✅ 메시지 저장

**통합 테스트:**
- ✅ 장기기억 시스템 (벡터 검색)
- ✅ 최근 메시지 조회
- ✅ 대화 기록 관리
- ✅ OpenAI API 통합 (모킹)

**API 테스트:**
- ✅ POST /api/chat (정상/위기/오류 케이스)
- ✅ GET /api/history/{user_id}
- ✅ GET /api/health
- ✅ 에러 핸들링

#### CI/CD

```bash
# 테스트 + 코드 품질 검사 (개발 시 권장)
pytest --cov=app --cov-fail-under=70  # 70% 커버리지 요구
black app/ tests/                     # 코드 포맷팅
flake8 app/ tests/                    # 린팅
mypy app/                             # 타입 체크
```

### 데이터베이스 마이그레이션

```bash
# 데이터베이스 초기화
docker-compose down -v
docker-compose up -d
```

## 라이선스

MIT License

## 지원

문제가 발생하거나 기능 제안이 있으시면 이슈를 등록해주세요.
