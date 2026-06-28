"""
전역 설정 - .env 파일에서 읽어옴
"""
import os
from dotenv import load_dotenv

load_dotenv()

# Tavily
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY", "")

# Ollama
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL    = os.getenv("OLLAMA_MODEL", "exaone3.5:7.8b")

# KG
KG_FILE = os.getenv("KG_FILE", "data/kg_triples.json")

# NER 모델 (HuggingFace 허브에서 자동 다운로드)
NER_MODEL = "snunlp/KR-ELECTRA-discriminator"   # 또는 "klue/bert-base"

# 도메인 고유명사 사전 (KR-NER이 놓치는 경우 보완)
DOMAIN_ENTITIES = [
    "심훈", "이태준", "한용운", "정지용", "김광섭", "이상", "박태원",
    "성북동", "심우장", "수연산방", "상록수", "간도", "만해",
    "성북천", "북악산", "북한산",
]
