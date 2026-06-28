"""
평가 스크립트
세 조건을 동일 질문셋으로 비교:
  A. llm_only  (LLM 단독)
  B. rag_only  (LLM + 웹 검색)
  C. hybrid    (LLM + 웹 검색 + KG) ← 우리 시스템

실행:
    python evaluate.py
    python evaluate.py --output results/eval_output.json
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path
from pipeline import run


# ──────────────────────────────────────────
# 평가용 질문셋
# 두 종류로 구분:
#   "kg_advantage"  → KG가 없으면 못 답하는 질문 (KG 효과 극대화)
#   "web_advantage" → 최신/맥락 정보가 필요한 질문 (웹 검색 필요)
# ──────────────────────────────────────────

EVAL_QUESTIONS = [
    # ── KG가 빛나는 질문 ──
    {
        "id": "kg_01",
        "type": "kg_advantage",
        "query": "심훈이 성북동에 살 때 교류한 문인은 누구인가?",
        "expected_keywords": ["이태준", "한용운"],
    },
    {
        "id": "kg_02",
        "type": "kg_advantage",
        "query": "수연산방을 지은 사람과 심우장을 지은 사람은 어떤 공통점이 있는가?",
        "expected_keywords": ["이태준", "심훈", "성북동", "1933"],
    },
    {
        "id": "kg_03",
        "type": "kg_advantage",
        "query": "구인회 소속 문인 중 성북동에 거주한 인물은?",
        "expected_keywords": ["이태준", "정지용"],
    },
    {
        "id": "kg_04",
        "type": "kg_advantage",
        "query": "심우장의 건축 방향과 그 의미는?",
        "expected_keywords": ["조선총독부", "항일"],
    },
    {
        "id": "kg_05",
        "type": "kg_advantage",
        "query": "이태준의 소설 달밤의 배경은 어디인가?",
        "expected_keywords": ["성북동"],
    },

    # ── 웹 검색이 보완하는 질문 ──
    {
        "id": "web_01",
        "type": "web_advantage",
        "query": "심훈 문학이 현대에 갖는 의미는 무엇인가?",
        "expected_keywords": ["계몽", "민족"],
    },
    {
        "id": "web_02",
        "type": "web_advantage",
        "query": "수연산방은 현재 어떻게 운영되고 있는가?",
        "expected_keywords": ["찻집", "전통"],
    },
    {
        "id": "web_03",
        "type": "web_advantage",
        "query": "성북동 문학 기행 코스를 추천해달라.",
        "expected_keywords": ["심우장", "수연산방"],
    },
]

MODES = ["llm_only", "rag_only", "hybrid"]


def keyword_score(answer: str, keywords: list[str]) -> float:
    """
    정답 키워드 중 몇 개가 답변에 포함됐는지 비율로 계산.
    간단하고 해석하기 쉬운 지표 (논문 Table용).
    """
    if not keywords:
        return 0.0
    hits = sum(1 for kw in keywords if kw in answer)
    return round(hits / len(keywords), 2)


def evaluate(output_path: str | None = None, web_engine: str = "tavily"):
    results = []

    for q_item in EVAL_QUESTIONS:
        q_id   = q_item["id"]
        q_type = q_item["type"]
        query  = q_item["query"]
        kwds   = q_item["expected_keywords"]

        row = {
            "id":    q_id,
            "type":  q_type,
            "query": query,
            "scores": {},
            "answers": {},
        }

        for mode in MODES:
            print(f"\n[평가] {q_id} / {mode}")
            try:
                out = run(query, mode=mode, web_engine=web_engine)
                answer = out["answer"]
                score  = keyword_score(answer, kwds)
            except Exception as e:
                print(f"  오류: {e}")
                answer = f"ERROR: {e}"
                score  = 0.0

            row["scores"][mode]  = score
            row["answers"][mode] = answer
            time.sleep(1)  # API 속도 제한 방지

        results.append(row)
        _print_row(row)

    # 요약 출력
    _print_summary(results)

    # 결과 저장
    if output_path:
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        print(f"\n결과 저장: {output_path}")

    return results


def _print_row(row: dict):
    print(f"\n{'─'*50}")
    print(f"[{row['id']}] {row['query']}")
    for mode in MODES:
        score = row["scores"].get(mode, "-")
        print(f"  {mode:10s}: {score}")


def _print_summary(results: list[dict]):
    print(f"\n{'='*60}")
    print("[ 최종 요약 ] 평균 키워드 적중률")
    print(f"{'':20s} {'llm_only':>10} {'rag_only':>10} {'hybrid':>10}")
    print(f"{'─'*50}")

    for q_type in ("kg_advantage", "web_advantage", "all"):
        subset = [r for r in results if q_type == "all" or r["type"] == q_type]
        if not subset:
            continue
        avg = {m: round(sum(r["scores"].get(m, 0) for r in subset) / len(subset), 2)
               for m in MODES}
        label = {
            "kg_advantage":  "KG 유리 질문",
            "web_advantage": "웹 유리 질문",
            "all":           "전체",
        }[q_type]
        print(f"{label:20s} {avg['llm_only']:>10} {avg['rag_only']:>10} {avg['hybrid']:>10}")

    print(f"{'='*60}")


def main():
    parser = argparse.ArgumentParser(description="KG-RAG 비교 평가")
    parser.add_argument("--output", type=str, default="results/eval_output.json")
    parser.add_argument("--engine", choices=["tavily", "searxng"], default="tavily")
    args = parser.parse_args()
    evaluate(output_path=args.output, web_engine=args.engine)


if __name__ == "__main__":
    main()
