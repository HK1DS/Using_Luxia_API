"""
Luxia Cloud GPT-4o-mini 호출 예제.

사용법:
  1. .env.example을 .env로 복사하고 LUXIA_API_KEY를 채움
  2. pip install requests python-dotenv
  3. python example_call.py
"""

import os
import requests

# ──────────────────────────────────────────────
# .env 로딩 (python-dotenv 있으면 사용, 없으면 수동)
# ──────────────────────────────────────────────
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    # python-dotenv 없으면 수동 파싱
    env_path = os.path.join(os.path.dirname(__file__), ".env")
    if os.path.exists(env_path):
        with open(env_path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip("\"'"))

# ──────────────────────────────────────────────
# 설정
# ──────────────────────────────────────────────
API_KEY = os.environ.get("LUXIA_API_KEY", "")
BASE_URL = "https://bridge.luxiacloud.com/llm/openai/chat/completions/gpt-4o-mini"

if not API_KEY:
    raise ValueError("LUXIA_API_KEY가 설정되지 않았습니다. .env 파일을 확인하세요.")


# ──────────────────────────────────────────────
# 핵심 함수
# ──────────────────────────────────────────────
def chat(
    system_prompt: str,
    user_prompt: str,
    temperature: float = 0.2,
    top_p: float = 0.95,
    max_tokens: int = 2048,
) -> str:
    """
    Luxia Cloud를 통해 GPT-4o-mini를 호출합니다.

    Parameters
    ----------
    system_prompt : str
        시스템 메시지 (역할/지시사항 설정)
    user_prompt : str
        유저 메시지 (실제 질문/요청)
    temperature : float
        생성 다양성 (0.0 = 결정적, 1.0 = 창의적)
    top_p : float
        nucleus sampling threshold
    max_tokens : int
        최대 출력 토큰 수

    Returns
    -------
    str
        모델 응답 텍스트
    """
    url = f"{BASE_URL}/create"
    headers = {
        "apikey": API_KEY,           # ← Bearer가 아닌 apikey 헤더!
        "Content-Type": "application/json",
    }
    payload = {
        "model": "llm",              # ← 고정값. 실제 모델은 URL로 결정됨.
        "temperature": temperature,
        "top_p": top_p,
        "max_tokens": max_tokens,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    }

    response = requests.post(url, json=payload, headers=headers, timeout=120)
    response.raise_for_status()
    data = response.json()
    return data["choices"][0]["message"]["content"]


# ──────────────────────────────────────────────
# 재시도 래퍼 (Rate Limit 대응)
# ──────────────────────────────────────────────
import time

def chat_with_retry(
    system_prompt: str,
    user_prompt: str,
    max_retries: int = 5,
    initial_delay: float = 5.0,
    **kwargs,
) -> str:
    """chat()에 exponential backoff 재시도를 추가한 버전."""
    delay = initial_delay
    for attempt in range(max_retries):
        try:
            return chat(system_prompt, user_prompt, **kwargs)
        except requests.exceptions.HTTPError as e:
            status = e.response.status_code if e.response is not None else 0
            if status == 429:
                print(f"[429 Rate Limit] {delay}초 대기 후 재시도 ({attempt+1}/{max_retries})")
                time.sleep(delay)
                delay = min(delay * 2, 60)
            else:
                raise
    # 마지막 시도
    return chat(system_prompt, user_prompt, **kwargs)


# ──────────────────────────────────────────────
# 실행 예시
# ──────────────────────────────────────────────
if __name__ == "__main__":
    print("=== Luxia Cloud GPT-4o-mini 테스트 ===\n")

    answer = chat(
        system_prompt="You are a helpful assistant that answers in Korean.",
        user_prompt="추천 시스템에서 Knowledge Graph를 사용하는 이유를 3줄로 설명해줘.",
    )
    print(f"응답:\n{answer}")
