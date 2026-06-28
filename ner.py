"""
NER 모듈
- HuggingFace 모델로 개체명 추출
- DOMAIN_ENTITIES 사전으로 보완 (모델이 놓치는 고유명사 처리)
"""
from __future__ import annotations

from transformers import pipeline as hf_pipeline
from config import NER_MODEL, DOMAIN_ENTITIES


# 모델은 첫 호출 시 한 번만 로드
_ner = None

def _load_ner():
    global _ner
    if _ner is None:
        print(f"[NER] 모델 로딩: {NER_MODEL}")
        _ner = hf_pipeline(
            "token-classification",
            model=NER_MODEL,
            aggregation_strategy="simple",
        )
    return _ner


def extract_entities(query: str, score_threshold: float = 0.75) -> list[str]:
    """
    질문에서 개체명을 추출해 중복 없는 리스트로 반환.

    Args:
        query: 사용자 입력 문장
        score_threshold: NER 신뢰도 기준 (기본 0.75)

    Returns:
        ["심훈", "성북동", ...] 형태의 개체명 목록
    """
    ner = _load_ner()
    raw = ner(query)

    # 신뢰도 필터링
    entities: list[str] = [
        r["word"].strip()
        for r in raw
        if r.get("score", 0) >= score_threshold and r["word"].strip()
    ]

    # 도메인 사전 보완: 모델이 놓친 단어 추가
    for word in DOMAIN_ENTITIES:
        if word in query and word not in entities:
            entities.append(word)

    # 중복 제거, 순서 유지
    seen: set[str] = set()
    unique: list[str] = []
    for e in entities:
        if e not in seen:
            seen.add(e)
            unique.append(e)

    print(f"[NER] 추출된 개체: {unique}")
    return unique


if __name__ == "__main__":
    test_queries = [
        "심훈이 성북동에 살 때 교류한 문인은?",
        "수연산방과 심우장의 건립연도는?",
        "이태준의 달밤 배경은 어디인가?",
    ]
    for q in test_queries:
        print(f"\n질문: {q}")
        print(f"개체: {extract_entities(q)}")
