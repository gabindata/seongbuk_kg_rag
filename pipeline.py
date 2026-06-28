"""
메인 파이프라인
사용자 질문 → NER → KG 탐색 + 웹 검색 → LLM → 답변

실험 조건:
    A. llm_only : LLM 단독 (외부 정보 없음)
    B. rag_only : LLM + 웹 검색
    C. hybrid   : LLM + 웹 검색 + KG  ← 우리 시스템

실행 방법:
    python pipeline.py --mode llm_only
    python pipeline.py --mode rag_only
    python pipeline.py --mode hybrid   (기본값)
"""
from __future__ import annotations

import argparse
from ner import extract_entities
from kg_search import search_kg, triples_to_text
from web_search import search_web, web_results_to_text
from llm import build_prompt, run_llm, check_ollama


def run(query: str, mode: str = "hybrid", web_engine: str = "tavily") -> dict:
    """
    전체 파이프라인 실행.

    Args:
        query: 사용자 질문
        mode: "llm_only" | "rag_only" | "hybrid"
        web_engine: "tavily" | "searxng"

    Returns:
        {
            "query": str,
            "entities": list,
            "kg_triples": list,
            "web_results": list,
            "answer": str,
            "mode": str,
        }
    """
    print(f"\n{'='*60}")
    print(f"질문: {query}")
    print(f"모드: {mode}")
    print(f"{'='*60}")

    # ── 1. 개체명 추출 (NER) ──
    entities = extract_entities(query)

    # ── 2. KG 탐색 (hybrid만 사용) ──
    kg_triples = []
    kg_text = "(KG 사용 안 함)"
    if mode == "hybrid":
        kg_triples = search_kg(entities, hop=1)
        kg_text = triples_to_text(kg_triples)

    # ── 3. 웹 검색 (rag_only, hybrid에서 사용) ──
    web_results = []
    web_text = "(웹 검색 사용 안 함)"
    if mode in ("rag_only", "hybrid"):
        web_results = search_web(query, max_results=3, engine=web_engine)
        web_text = web_results_to_text(web_results)

    # ── 4. 프롬프트 구성 및 LLM 실행 ──
    prompt = build_prompt(query, kg_text, web_text, mode=mode)
    answer = run_llm(prompt)

    print(f"\n[답변]\n{answer}\n")

    return {
        "query": query,
        "entities": entities,
        "kg_triples": kg_triples,
        "web_results": web_results,
        "answer": answer,
        "mode": mode,
    }


def main():
    parser = argparse.ArgumentParser(description="성북 KG-RAG 파이프라인")
    parser.add_argument(
        "--mode",
        choices=["llm_only", "rag_only", "hybrid"],
        default="hybrid",
        help="실행 모드 (기본: hybrid)",
    )
    parser.add_argument(
        "--engine",
        choices=["tavily", "searxng"],
        default="tavily",
        help="웹 검색 엔진 (기본: tavily)",
    )
    parser.add_argument("--query", type=str, default=None, help="질문 직접 입력")
    args = parser.parse_args()

    # Ollama 상태 확인
    if not check_ollama():
        print("\nOllama 설정을 먼저 완료하세요. SETUP.md를 참고하세요.")
        return

    if args.query:
        run(args.query, mode=args.mode, web_engine=args.engine)
    else:
        # 대화형 모드
        print(f"\n성북 KG-RAG 시스템 (모드: {args.mode})")
        print("종료하려면 'q' 또는 'quit' 입력\n")
        while True:
            try:
                query = input("질문: ").strip()
                if query.lower() in ("q", "quit", ""):
                    break
                run(query, mode=args.mode, web_engine=args.engine)
            except KeyboardInterrupt:
                break


if __name__ == "__main__":
    main()
