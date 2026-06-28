"""
로컬 LLM 모듈 (Ollama 연동)
- EXAONE-3.5 (한국어 특화, 1순위)
- Qwen2.5 (범용 다국어, 2순위)
"""
from __future__ import annotations

import requests
from config import OLLAMA_BASE_URL, OLLAMA_MODEL


def build_prompt(
    query: str,
    kg_text: str,
    web_text: str,
    mode: str = "hybrid",  # "llm_only" | "rag_only" | "hybrid"
) -> str:
    """
    실험 모드에 따라 다른 프롬프트를 생성.
    - llm_only : 아무 정보 없이 LLM 단독 (조건 A)
    - rag_only : 웹 검색만 추가 (조건 B)
    - hybrid   : 웹 검색 + KG 모두 사용 (조건 C, 우리 시스템)
    """
    base_instruction = (
        "당신은 한국 근현대 문학과 성북동 문화유산 전문가입니다.\n"
        "질문에 성실하게 답하세요.\n"
    )

    if mode == "llm_only":
        return (
            f"{base_instruction}\n"
            f"[질문]\n{query}\n\n[답변]"
        )
    elif mode == "rag_only":
        return (
            f"{base_instruction}"
            f"아래 참고 문서를 활용해 답하세요. 답변 마지막에 출처(웹문서)를 명시하세요.\n\n"
            f"[참고 문서 - 웹 검색]\n{web_text}\n\n"
            f"[질문]\n{query}\n\n[답변]"
        )
    else:  # hybrid
        return (
            f"{base_instruction}"
            f"아래 정보를 활용해 답하세요. 답변 마지막에 출처(KG / 웹문서)를 명시하세요.\n\n"
            f"[사실 정보 - 지식 그래프 (반드시 준수)]\n"
            f"{kg_text}\n\n"
            f"[참고 문서 - 웹 검색 (맥락 보완용)]\n"
            f"{web_text}\n\n"
            f"[질문]\n{query}\n\n[답변]"
        )


def run_llm(prompt: str, temperature: float = 0.3) -> str:
    """
    Ollama API로 로컬 LLM 실행.

    Args:
        prompt: 완성된 프롬프트 문자열
        temperature: 생성 다양성 (낮을수록 일관성 높음)

    Returns:
        모델 생성 텍스트
    """
    try:
        response = requests.post(
            f"{OLLAMA_BASE_URL}/api/generate",
            json={
                "model": OLLAMA_MODEL,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": temperature,
                    "num_predict": 512,
                },
            },
            timeout=120,
        )
        response.raise_for_status()
        result = response.json().get("response", "").strip()
        print(f"[LLM] 생성 완료 ({len(result)}자)")
        return result

    except requests.exceptions.ConnectionError:
        raise ConnectionError(
            "Ollama 서버에 연결할 수 없습니다.\n"
            "먼저 터미널에서 'ollama serve'를 실행하세요."
        )
    except Exception as e:
        raise RuntimeError(f"LLM 오류: {e}")


def check_ollama() -> bool:
    """Ollama 서버와 모델이 준비됐는지 확인."""
    try:
        resp = requests.get(f"{OLLAMA_BASE_URL}/api/tags", timeout=5)
        models = [m["name"] for m in resp.json().get("models", [])]
        if not any(OLLAMA_MODEL.split(":")[0] in m for m in models):
            print(f"[LLM] 경고: '{OLLAMA_MODEL}' 모델이 없습니다.")
            print(f"      다음 명령어로 설치하세요: ollama pull {OLLAMA_MODEL}")
            return False
        print(f"[LLM] Ollama 준비 완료 (모델: {OLLAMA_MODEL})")
        return True
    except Exception:
        print("[LLM] Ollama 서버가 실행 중이지 않습니다. 'ollama serve'를 실행하세요.")
        return False


if __name__ == "__main__":
    check_ollama()
