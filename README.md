# Luxia Cloud API — GPT-4o-mini 호출 가이드

Luxia Cloud는 OpenAI GPT-4o-mini를 브리지 형태로 제공하는 써드파티 플랫폼입니다.
이 문서는 에이전트가 매번 docs를 참조하지 않아도 되도록, 호출 방법을 정리한 레퍼런스입니다.

---

## 1. 기본 정보

| 항목 | 값 |
|------|-----|
| Base URL | `https://bridge.luxiacloud.com/llm/openai/chat/completions/gpt-4o-mini` |
| 실제 요청 URL | `{Base URL}/create` |
| 인증 방식 | 헤더 `apikey: <YOUR_API_KEY>` (Bearer 아님!) |
| 모델 파라미터 | `"model": "llm"` (고정값, 실제 모델은 URL 경로로 결정됨) |
| 응답 포맷 | OpenAI 호환 (`choices[0].message.content`) |

---

## 2. 요청 형식

### HTTP Request

```
POST https://bridge.luxiacloud.com/llm/openai/chat/completions/gpt-4o-mini/create
```

### Headers

```
apikey: <YOUR_LUXIA_API_KEY>
Content-Type: application/json
```

> ⚠️ **주의**: OpenAI처럼 `Authorization: Bearer ...`가 아니라, **`apikey` 헤더**를 사용합니다.

### Request Body

```json
{
  "model": "llm",
  "temperature": 0.2,
  "top_p": 0.95,
  "max_tokens": 2048,
  "messages": [
    {"role": "system", "content": "You are a helpful assistant."},
    {"role": "user", "content": "Hello, world!"}
  ]
}
```

### Response Body (성공 시)

```json
{
  "choices": [
    {
      "message": {
        "role": "assistant",
        "content": "Hello! How can I help you today?"
      }
    }
  ]
}
```

---

## 3. Python 예제 코드

```python
import os
import requests

API_KEY = os.environ.get("LUXIA_API_KEY", "your-api-key-here")
BASE_URL = "https://bridge.luxiacloud.com/llm/openai/chat/completions/gpt-4o-mini"

def chat(system_prompt: str, user_prompt: str) -> str:
    """Luxia Cloud를 통해 GPT-4o-mini에 메시지를 보내고 응답을 받습니다."""
    url = f"{BASE_URL}/create"
    headers = {
        "apikey": API_KEY,
        "Content-Type": "application/json",
    }
    payload = {
        "model": "llm",
        "temperature": 0.2,
        "top_p": 0.95,
        "max_tokens": 2048,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    }

    response = requests.post(url, json=payload, headers=headers, timeout=120)
    response.raise_for_status()
    data = response.json()
    return data["choices"][0]["message"]["content"]


if __name__ == "__main__":
    answer = chat(
        system_prompt="You are a helpful assistant.",
        user_prompt="파이썬에서 리스트 컴프리헨션이 뭔지 한 줄로 설명해줘.",
    )
    print(answer)
```

---

## 4. 주의사항 & 팁

### 인증
- API 키는 Luxia Cloud 대시보드에서 발급.
- `.env` 파일에 `LUXIA_API_KEY=xxx`로 저장하고, 코드에서 `os.environ`으로 읽는 것을 권장.

### 모델 필드
- `"model": "llm"`은 **고정값**. 실제 어떤 모델(gpt-4o-mini)을 쓸지는 URL 경로(`/gpt-4o-mini`)로 결정됩니다.
- 다른 모델을 쓰고 싶으면 Base URL의 마지막 경로를 변경 (예: `/gpt-4o`, `/gpt-4-turbo` 등 — Luxia가 지원하는 경우).

### Rate Limit
- 429 응답이 오면 exponential backoff로 재시도.
- 동시 요청은 8~12 워커 정도가 안전 (경험적).

### 비용
- gpt-4o-mini 실단가: 입력 $0.15 / 출력 $0.60 per 1M tokens.
- 호출당 약 $0.0002~0.0003 (일반적인 프롬프트 기준).

### OpenAI SDK 호환?
- **직접 호환되지 않음.** 헤더가 `apikey`이고 URL 구조가 다르기 때문에, `openai` 파이썬 패키지를 그대로 쓸 수 없습니다. `requests`로 직접 호출하세요.

---

## 5. 에러 핸들링

| 상태 코드 | 의미 | 대응 |
|-----------|------|------|
| 200 | 성공 | — |
| 400 | 잘못된 요청 (파라미터 오류) | payload 확인 |
| 401 | 인증 실패 | API 키 확인 |
| 429 | Rate limit 초과 | 5초 후 재시도, 배수 증가 |
| 500+ | 서버 에러 | 잠시 후 재시도 |

---

## 6. config.yaml 예시 (이 프로젝트에서 사용하는 형식)

```yaml
llm:
  base_url: https://bridge.luxiacloud.com/llm/openai/chat/completions/gpt-4o-mini
  api_key: "${LUXIA_API_KEY}"
  model: "llm"
  provider: luxia
  temperature: 0.2
  top_p: 0.95
  max_tokens: 2048
```

`api_key`에 `${ENV_VAR}` 문법을 쓰면 코드가 자동으로 환경변수에서 읽습니다.
