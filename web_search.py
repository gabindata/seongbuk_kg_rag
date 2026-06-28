"""
외부 검색 모듈 (RAG 역할)
- 기본: Tavily API (AI 최적화, 무료 1000건/월)
- 대안: SearXNG (완전 무료, 로컬 서버 필요)
"""
from __future__ import annotations

import os
import requests
from config import TAVILY_API_KEY


# ──────────────────────────────────────────
# Tavily 검색
# ──────────────────────────────────────────

def search_tavily(query: str, max_results: int = 3) -> list[str]:
    """
    Tavily API로 웹 검색 수행.
    TAVILY_API_KEY 필요 (.env 파일에 설정).

    Returns:
        검색 결과 텍스트 목록
    """
    if not TAVILY_API_KEY:
        raise ValueError("TAVILY_API_KEY가 설정되지 않았습니다. .env 파일을 확인하세요.")

    try:
        from tavily import TavilyClient
        client = TavilyClient(api_key=TAVILY_API_KEY)
        response = client.search(
            query=query,
            search_depth="advanced",
            max_results=max_results,
        )
        results = [r["content"] for r in response.get("results", [])]
        print(f"[WebSearch/Tavily] '{query}' → {len(results)}개 결과")
        return results

    except ImportError:
        raise ImportError("tavily-python 패키지를 설치하세요: pip install tavily-python")
    except Exception as e:
        print(f"[WebSearch/Tavily] 오류: {e}")
        return []


# ──────────────────────────────────────────
# SearXNG 검색 (Tavily 대안, 완전 무료)
# ──────────────────────────────────────────

def search_searxng(
    query: str,
    max_results: int = 3,
    base_url: str = "http://localhost:8080",
) -> list[str]:
    """
    로컬 SearXNG 서버로 검색.
    사전에 SearXNG 도커 실행 필요:
        docker run -d -p 8080:8080 searxng/searxng

    Returns:
        검색 결과 내용 목록
    """
    try:
        resp = requests.get(
            f"{base_url}/search",
            params={"q": query, "format": "json"},
            timeout=10,
        )
        resp.raise_for_status()
        data = resp.json()
        results = [
            r.get("content", r.get("title", ""))
            for r in data.get("results", [])[:max_results]
        ]
        print(f"[WebSearch/SearXNG] '{query}' → {len(results)}개 결과")
        return results
    except Exception as e:
        print(f"[WebSearch/SearXNG] 오류: {e}")
        return []


# ──────────────────────────────────────────
# 통합 인터페이스
# ──────────────────────────────────────────

def search_web(
    query: str,
    max_results: int = 3,
    engine: str = "tavily",  # "tavily" | "searxng"
) -> list[str]:
    """
    웹 검색 통합 함수.

    Args:
        query: 검색 질의
        max_results: 최대 결과 수
        engine: 사용할 검색 엔진

    Returns:
        검색 결과 텍스트 목록
    """
    if engine == "searxng":
        return search_searxng(query, max_results)
    return search_tavily(query, max_results)


def web_results_to_text(results: list[str]) -> str:
    """
    검색 결과 목록을 프롬프트용 텍스트로 변환.
    """
    if not results:
        return "(웹 검색 결과 없음)"
    lines = [f"[웹문서 {i+1}]\n{r}" for i, r in enumerate(results)]
    return "\n\n".join(lines)


if __name__ == "__main__":
    results = search_web("심훈 성북동 심우장 문학", max_results=2)
    print(web_results_to_text(results))
