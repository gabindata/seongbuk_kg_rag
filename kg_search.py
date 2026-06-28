"""
KG 탐색 모듈
- kg_triples.json에서 개체명 기반 트리플 검색
- 1-hop(직접 연결) + 2-hop(간접 연결) 탐색 지원
"""
from __future__ import annotations

import json
from pathlib import Path
from config import KG_FILE


# 트리플 캐시 (파일 중복 로드 방지)
_kg_data: list[dict] | None = None


def _load_kg() -> list[dict]:
    global _kg_data
    if _kg_data is None:
        path = Path(KG_FILE)
        if not path.exists():
            raise FileNotFoundError(f"KG 파일을 찾을 수 없습니다: {KG_FILE}")
        with open(path, encoding="utf-8") as f:
            _kg_data = json.load(f)
        print(f"[KG] 트리플 {len(_kg_data)}개 로드 완료")
    return _kg_data


def search_1hop(entities: list[str]) -> list[dict]:
    """
    주어진 개체가 '주어'로 등장하는 모든 트리플 반환 (1-hop).
    """
    kg = _load_kg()
    results = [t for t in kg if t["주어"] in entities]
    return results


def search_2hop(entities: list[str]) -> list[dict]:
    """
    1-hop 결과의 '목적어'를 다시 주어로 삼아 추가 탐색 (2-hop).
    관계 체인을 통한 간접 연결 찾기에 사용.
    """
    kg = _load_kg()
    hop1 = search_1hop(entities)

    # 1-hop 목적어를 새로운 탐색 씨앗으로
    intermediate_entities = {t["목적어"] for t in hop1}
    hop2 = [
        t for t in kg
        if t["주어"] in intermediate_entities and t not in hop1
    ]
    return hop1 + hop2


def search_kg(entities: list[str], hop: int = 1) -> list[dict]:
    """
    통합 KG 탐색 함수.

    Args:
        entities: NER에서 추출한 개체명 목록
        hop: 1이면 1-hop, 2이면 2-hop 탐색

    Returns:
        매칭된 트리플 목록 [{"주어": ..., "관계": ..., "목적어": ...}, ...]
    """
    if not entities:
        return []

    results = search_2hop(entities) if hop >= 2 else search_1hop(entities)

    # 목적어로도 역방향 검색 (질문에서 목적어가 언급된 경우)
    kg = _load_kg()
    reverse = [
        t for t in kg
        if t["목적어"] in entities and t not in results
    ]
    results += reverse

    print(f"[KG] 탐색 결과: {len(results)}개 트리플")
    return results


def triples_to_text(triples: list[dict]) -> str:
    """
    트리플 목록을 프롬프트용 텍스트로 변환.
    예: "심훈의 거주지: 성북동"
    """
    if not triples:
        return "(관련 KG 정보 없음)"
    lines = [f"• {t['주어']}의 {t['관계']}: {t['목적어']}" for t in triples]
    return "\n".join(lines)


if __name__ == "__main__":
    test_entities = ["심훈", "수연산방"]
    results = search_kg(test_entities, hop=1)
    print(triples_to_text(results))
