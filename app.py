"""
성북 KG-RAG 검색 인터페이스 (Streamlit)

실행:
    streamlit run app.py
"""
from __future__ import annotations

import os
import sys
import tempfile

import streamlit as st
import streamlit.components.v1 as components

# 프로젝트 루트를 경로에 추가 (파일이 다른 위치에 있을 때 대비)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from pipeline import run

# ────────────────────────────────────────────
# 노드 타입 분류 (색상 결정용)
# ────────────────────────────────────────────

PERSONS = {
    "김광섭", "김용준", "김우철", "노자영", "박경리", "박태원",
    "신경림", "이순옥", "이육사", "이준숙", "이태준", "정지용",
    "조지훈", "채동선", "채선엽", "한용운", "심훈",
    "박목월", "박두진", "윤극영",
}
PLACES = {
    "성북동", "성북구", "정릉동", "돈암동", "성북동_168번지", "정릉2동",
    "심우장", "수연산방", "공묵재(恭黙齋)", "성북유치원", "미모사_서점",
    "무궁화_화장품_상회_(안국동)",
    "함경북도_경성", "평안북도_의주", "경상남도_통영", "경상북도_안동",
    "충청북도_충주", "충청북도_옥천",
}
WORKS = {
    "성북동_비둘기", "마음", "달밤", "복덕방", "문장강화",
    "소설가_구보씨의_일일", "천변풍경", "농무", "목계장터",
    "정릉동_동방주택에서_길음시장까지", "청포도", "광야", "절정",
    "향수", "유리창", "승무", "봉황수", "노을진_들녘", "정지용_시집",
    "신인문학", "문장",
}


def get_node_color(name: str) -> str:
    if name in PERSONS:
        return "#E74C3C"   # 빨강 – 인물
    if name in PLACES:
        return "#3498DB"   # 파랑 – 장소
    if name in WORKS:
        return "#2ECC71"   # 초록 – 작품/매체
    return "#95A5A6"        # 회색 – 기타


# ────────────────────────────────────────────
# Pyvis KG 시각화
# ────────────────────────────────────────────

def build_pyvis_html(triples: list[dict]) -> str:
    """사용된 트리플로만 Pyvis 그래프 생성 → HTML 문자열 반환."""
    from pyvis.network import Network

    net = Network(
        height="500px",
        width="100%",
        bgcolor="#1a1a2e",
        font_color="white",
        directed=True,
    )
    net.set_options("""
    {
      "nodes": {
        "font": {"size": 14, "color": "#ffffff"},
        "borderWidth": 2,
        "shadow": {"enabled": true}
      },
      "edges": {
        "color": {"color": "#888888"},
        "font": {"size": 11, "color": "#cccccc", "strokeWidth": 0},
        "arrows": {"to": {"enabled": true, "scaleFactor": 0.8}},
        "smooth": {"type": "continuous"}
      },
      "physics": {
        "stabilization": {"iterations": 150},
        "barnesHut": {
          "gravitationalConstant": -8000,
          "springLength": 120
        }
      }
    }
    """)

    added_nodes: set[str] = set()
    for t in triples:
        subj, rel, obj = t["주어"], t["관계"], t["목적어"]
        for node in (subj, obj):
            if node not in added_nodes:
                net.add_node(
                    node,
                    label=node,
                    color=get_node_color(node),
                    title=node,
                    size=20,
                )
                added_nodes.add(node)
        net.add_edge(subj, obj, label=rel, title=rel)

    # 임시 파일로 저장 후 읽기
    with tempfile.NamedTemporaryFile(
        suffix=".html", delete=False, mode="w", encoding="utf-8"
    ) as f:
        tmp_path = f.name
    net.save_graph(tmp_path)
    with open(tmp_path, encoding="utf-8") as f:
        html_content = f.read()
    os.unlink(tmp_path)
    return html_content


# ────────────────────────────────────────────
# Tavily 리치 검색 (카드 표시용 – title / url / content)
# ────────────────────────────────────────────

def search_tavily_rich(query: str, max_results: int = 3) -> list[dict]:
    """제목·URL·내용을 포함한 검색 결과 반환 (pipeline과 별도 호출)."""
    try:
        from tavily import TavilyClient
        from config import TAVILY_API_KEY
        client = TavilyClient(api_key=TAVILY_API_KEY)
        resp = client.search(
            query=query, search_depth="advanced", max_results=max_results
        )
        return resp.get("results", [])
    except Exception:
        return []


# ────────────────────────────────────────────
# 웹 카드 컴포넌트
# ────────────────────────────────────────────

def render_web_cards(cards: list[dict]):
    if not cards:
        st.info("웹 검색 결과가 없습니다.")
        return
    for i, card in enumerate(cards):
        title = card.get("title", f"결과 {i + 1}")
        content = card.get("content", "")
        url = card.get("url", "")
        with st.expander(f"📄 {title}", expanded=(i == 0)):
            st.write(content[:600] + ("…" if len(content) > 600 else ""))
            if url:
                st.markdown(f"[🔗 원문 보기]({url})")


# ────────────────────────────────────────────
# Streamlit 앱
# ────────────────────────────────────────────

st.set_page_config(
    page_title="성북 KG-RAG 검색",
    page_icon="📚",
    layout="wide",
)

st.title("📚 성북 문학 KG-RAG 질의응답 시스템")
st.caption("LLM Only · LLM+RAG · LLM+RAG+KG 세 조건 비교 실험 인터페이스")

# ── 사이드바 ──
with st.sidebar:
    st.header("⚙️ 실험 모드")
    MODE_MAP = {
        "① LLM Only": "llm_only",
        "② LLM + RAG (웹 검색)": "rag_only",
        "③ LLM + RAG + KG": "hybrid",
    }
    selected_label = st.radio("모드 선택", list(MODE_MAP.keys()), index=0)
    mode = MODE_MAP[selected_label]

    st.divider()
    st.markdown(
        "- **① LLM Only** – 외부 정보 없음\n"
        "- **② LLM + RAG** – Tavily 웹 검색 보완\n"
        "- **③ LLM + RAG + KG** – 웹 검색 + 성북 지식 그래프\n"
    )
    st.divider()
    st.markdown("**노드 색상 범례**")
    st.markdown(
        "🔴 인물 &nbsp;&nbsp; 🔵 장소 &nbsp;&nbsp; 🟢 작품/매체 &nbsp;&nbsp; ⚫ 기타"
    )

# ── 모드 변경 시 이전 결과 초기화 ──
if st.session_state.get("_last_mode") != mode:
    st.session_state["_last_mode"] = mode
    st.session_state.pop("_result", None)
    st.session_state.pop("_web_cards", None)

# ── 질문 입력 ──
query = st.text_input(
    "🔍 질문",
    placeholder="예: 이태준이 성북동에서 교류한 문인은 누구인가?",
)

search_btn = st.button("검색", type="primary", use_container_width=True)

if search_btn:
    if not query.strip():
        st.warning("질문을 입력해주세요.")
    else:
        # 단계별 스피너
        if mode == "hybrid":
            with st.spinner("🔎 KG 탐색 중..."):
                pass  # run() 내부에서 처리 – 시각적 단계 표시용

        if mode in ("rag_only", "hybrid"):
            with st.spinner("🌐 웹 검색 중..."):
                web_cards = search_tavily_rich(query)
            st.session_state["_web_cards"] = web_cards
        else:
            st.session_state["_web_cards"] = []

        with st.spinner("🤖 답변 생성 중..."):
            result = run(query, mode=mode)
        st.session_state["_result"] = result

# ── 결과 렌더링 ──
if "_result" in st.session_state:
    result: dict = st.session_state["_result"]
    answer: str = result["answer"]
    kg_triples: list[dict] = result.get("kg_triples", [])
    web_cards: list[dict] = st.session_state.get("_web_cards", [])

    st.divider()

    # ── ③ LLM + RAG + KG ──
    if mode == "hybrid":
        st.subheader("🕸️ 검색에 사용된 지식 그래프")
        if kg_triples:
            pyvis_html = build_pyvis_html(kg_triples)
            components.html(pyvis_html, height=520, scrolling=False)
        else:
            st.info("이 질문에 매칭된 KG 트리플이 없습니다.")

        col_web, col_ans = st.columns(2)
        with col_web:
            st.subheader("🌐 Tavily 검색 결과")
            render_web_cards(web_cards)
        with col_ans:
            st.subheader("🤖 LLM 답변")
            st.write(answer)

    # ── ② LLM + RAG ──
    elif mode == "rag_only":
        col_web, col_ans = st.columns(2)
        with col_web:
            st.subheader("🌐 Tavily 검색 결과")
            render_web_cards(web_cards)
        with col_ans:
            st.subheader("🤖 LLM 답변")
            st.write(answer)

    # ── ① LLM Only ──
    else:
        st.subheader("🤖 LLM 답변")
        st.write(answer)
