# 성북 문학 KG-RAG 질의응답 시스템

> **RAG-KG 통합 기반 지역학 LLM 질의응답 시스템 구축: 성북 문학 도메인을 중심으로**

지식 그래프(KG)와 검색 증강 생성(RAG)을 결합하여 성북구 근현대 문학 도메인에 특화된 질의응답 시스템입니다.  
LLM 단독 / LLM+RAG / LLM+RAG+KG 세 조건을 비교해 KG의 실질적 효과를 실험합니다.

---

## 시스템 구조

```
사용자 질문
    │
    ▼
[NER] 개체명 추출 (KR-ELECTRA)
    │
    ├──(hybrid)──▶ [KG 탐색] kg_triples.json에서 1-hop / 2-hop 검색
    │
    ├──(rag/hybrid)─▶ [웹 검색] Tavily API
    │
    ▼
[프롬프트 구성] KG 트리플 + 웹 문서 + 질문
    │
    ▼
[로컬 LLM] Ollama (qwen2.5:3b)
    │
    ▼
답변 출력 + KG 그래프 시각화
```

### 실험 조건 비교

| 조건 | 구성 | 설명 |
|------|------|------|
| **A. LLM Only** | LLM | 외부 정보 없이 모델 내부 지식만 사용 |
| **B. LLM + RAG** | LLM + 웹 검색 | Tavily로 실시간 웹 문서 검색 후 보완 |
| **C. LLM + RAG + KG** | LLM + 웹 검색 + KG | 구조화된 지식 그래프 + 웹 검색 통합 |

---

## 데모 화면

| 조건 C (LLM + RAG + KG) |
|---|
| 상단: Pyvis 지식 그래프 (질문에 사용된 트리플만 표시) |
| 하단 좌: Tavily 검색 결과 카드 / 하단 우: LLM 답변 |

---

## 설치 및 실행

### 1. 사전 요구사항

- Python 3.10+
- [Ollama](https://ollama.com) 설치
- [Tavily API 키](https://tavily.com) (무료 가입 후 발급)

### 2. Ollama 모델 설치

```bash
ollama pull qwen2.5:3b
```

### 3. 저장소 클론 및 패키지 설치

```bash
git clone https://github.com/<your-username>/seongbuk_kg_rag.git
cd seongbuk_kg_rag

pip install -r requirements.txt
```

### 4. 환경 변수 설정

`.env` 파일을 생성하고 아래 내용을 입력합니다:

```env
TAVILY_API_KEY=여기에_발급받은_키_입력
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=qwen2.5:3b
KG_FILE=data/kg_triples.json
```

### 5. Ollama 서버 실행 (별도 터미널)

```bash
ollama serve
```

### 6. Streamlit 앱 실행

```bash
streamlit run app.py
```

브라우저에서 `http://localhost:8501` 접속

---

## CLI 사용법

Streamlit 없이 터미널에서도 실행할 수 있습니다.

```bash
# 단일 질문 실행
python pipeline.py --mode hybrid --query "이태준이 성북동에서 교류한 문인은?"

# 모드 선택
python pipeline.py --mode llm_only   # LLM 단독
python pipeline.py --mode rag_only   # LLM + 웹 검색
python pipeline.py --mode hybrid     # LLM + 웹 검색 + KG (기본값)

# 대화형 모드
python pipeline.py --mode hybrid
```

### 평가 실행

8개 질문셋으로 세 조건을 자동 비교합니다.

```bash
python evaluate.py
python evaluate.py --output results/eval_output.json
```

---

## 프로젝트 구조

```
seongbuk_kg_rag/
├── app.py              # Streamlit 웹 인터페이스
├── pipeline.py         # 메인 파이프라인 (NER → KG → 웹검색 → LLM)
├── ner.py              # 개체명 인식 (KR-ELECTRA)
├── kg_search.py        # KG 탐색 (1-hop / 2-hop)
├── web_search.py       # 웹 검색 (Tavily / SearXNG)
├── llm.py              # Ollama LLM 연동
├── evaluate.py         # 세 조건 자동 비교 평가
├── config.py           # 환경 변수 로딩
├── data/
│   └── kg_triples.json # 성북 문학 지식 그래프 (120개 트리플)
└── requirements.txt
```

---

## 지식 그래프 데이터

`data/kg_triples.json`에는 성북구 근현대 문학 관련 **120개 트리플**이 수록되어 있습니다.

```json
{"주어": "이태준", "관계": "거주지", "목적어": "성북동"},
{"주어": "이태준", "관계": "대표작", "목적어": "달밤"},
{"주어": "이태준", "관계": "교류한_인물", "목적어": "정지용"},
...
```

포함 주요 인물: 이태준, 정지용, 김광섭, 이육사, 한용운, 채동선, 박태원, 신경림, 박경리 등

관계 유형: 거주지, 대표작, 교류한_인물, 소속_단체, 출생지, 편집자, 작곡_대상 등

---

## 의존 패키지 주요 목록

| 패키지 | 용도 |
|--------|------|
| `streamlit` | 웹 인터페이스 |
| `pyvis` | KG 시각화 |
| `tavily-python` | 웹 검색 |
| `transformers` | NER 모델 (KR-ELECTRA) |
| `python-dotenv` | 환경 변수 |
| `requests` | Ollama API 통신 |

---

## 라이선스

MIT License

---

## 참고

- LLM: [Ollama](https://ollama.com) + [Qwen2.5](https://ollama.com/library/qwen2.5)
- 웹 검색: [Tavily AI](https://tavily.com)
- NER: [snunlp/KR-ELECTRA-discriminator](https://huggingface.co/snunlp/KR-ELECTRA-discriminator)
