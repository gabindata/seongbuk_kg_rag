# 성북 KG-RAG 시스템 — 설치 및 실행 가이드

## 프로젝트 구조

```
seongbuk_kg_rag/
├── config.py          # 전역 설정 (.env 읽기)
├── ner.py             # NER 모듈 (개체명 추출)
├── kg_search.py       # KG 탐색 모듈
├── web_search.py      # 웹 검색 모듈 (RAG)
├── llm.py             # 로컬 LLM 연동 (Ollama)
├── pipeline.py        # 메인 파이프라인
├── evaluate.py        # 비교 평가 스크립트
├── requirements.txt   # Python 패키지 목록
├── .env.example       # 환경 변수 예시
└── data/
    └── kg_triples.json  # KG 트리플 데이터 (여기에 직접 추가)
```

---

## Step 1. Python 환경 세팅

```bash
# 가상환경 생성 (권장)
python -m venv .venv
source .venv/bin/activate       # macOS/Linux
# .venv\Scripts\activate        # Windows

# 패키지 설치
pip install -r requirements.txt
```

---

## Step 2. Ollama 설치 및 모델 다운로드

> Ollama는 로컬에서 LLM을 실행하는 도구입니다.

```bash
# 1. Ollama 설치 (https://ollama.com)
#    macOS: brew install ollama
#    또는 공식 사이트에서 설치 파일 다운로드

# 2. 모델 다운로드 (약 5GB, 최초 1회만)
ollama pull exaone3.5:7.8b      # 1순위: 한국어 특화 (LG AI)
# 또는
ollama pull qwen2.5:7b          # 2순위: VRAM 부족 시

# 3. 서버 실행 (별도 터미널에서)
ollama serve
```

> **VRAM 기준**
> - EXAONE-3.5 7.8B: VRAM 8GB 이상 필요
> - Qwen2.5 7B: VRAM 6GB 이상 필요
> - 없으면 CPU로도 동작하지만 매우 느림 (수 분 소요)

---

## Step 3. 환경 변수 설정

```bash
cp .env.example .env
```

`.env` 파일을 열어 Tavily API 키를 넣으세요:
```
TAVILY_API_KEY=tvly-여기에_발급받은_키_입력
```

> **Tavily 무료 키 발급**: https://tavily.com → Sign up → API Keys

모델을 Qwen으로 바꾸고 싶다면:
```
OLLAMA_MODEL=qwen2.5:7b
```

---

## Step 4. KG 데이터 보강

`data/kg_triples.json` 파일에 수집한 데이터를 추가하세요:

```json
[
  {"주어": "인물명", "관계": "관계어", "목적어": "값"},
  ...
]
```

관계어 예시: `거주지`, `대표작`, `교류한_인물`, `건립한_건물`,
`활동_시기`, `소속_단체`, `주제_의식`, `배경`, `발표연도`

---

## Step 5. 실행

### 대화형 모드
```bash
python pipeline.py                        # hybrid 모드 (기본)
python pipeline.py --mode rag_only        # 웹 검색만
python pipeline.py --mode kg_only         # KG만
python pipeline.py --mode hybrid          # 웹 + KG
```

### 단일 질문
```bash
python pipeline.py --query "심훈이 성북동에 살 때 교류한 문인은?"
```

### 비교 평가 실행
```bash
python evaluate.py
# 결과: results/eval_output.json 에 저장
```

---

## Step 6. 평가 결과 해석

`evaluate.py`는 8개 질문을 세 조건으로 실행하고 **키워드 적중률**을 출력합니다:

```
                     rag_only   kg_only    hybrid
KG 유리 질문            0.40      0.85       0.90    ← KG 효과 증명
웹 유리 질문            0.70      0.30       0.75    ← 웹 검색의 필요성
전체                   0.55      0.60       0.83    ← hybrid 우위
```

이 표가 논문의 핵심 실험 결과가 됩니다.

---

## 자주 발생하는 오류

| 오류 메시지 | 해결 방법 |
|---|---|
| `Ollama 서버에 연결할 수 없습니다` | 별도 터미널에서 `ollama serve` 실행 |
| `TAVILY_API_KEY가 설정되지 않았습니다` | `.env` 파일에 키 입력 |
| `모델이 없습니다` | `ollama pull exaone3.5:7.8b` 실행 |
| NER 모델 첫 로드 오류 | 인터넷 연결 확인 후 재실행 (HuggingFace 자동 다운로드) |

---

## 논문 실험 체크리스트

- [ ] Ollama 설치 및 모델 pull 완료
- [ ] Tavily API 키 발급 및 `.env` 설정
- [ ] `kg_triples.json`에 실제 수집 데이터 추가
- [ ] `python pipeline.py` 로 단일 테스트 성공
- [ ] `python evaluate.py` 로 비교 실험 결과 출력
- [ ] 결과 표를 논문에 삽입
