import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
INDEX_PATH = ROOT / "index" / "store.json"
AUDIT_LOG = ROOT / "logs" / "audit.jsonl"

# Public web pages indexed alongside the PDFs. Re-run ingest to refresh them.
WEB_SOURCES = [
    {"url": "https://www.prudential.com.sg/en/claims-and-services/how-to-submit-a-claim/",
     "title": "how-to-submit-a-claim", "category": "service/claims"},
]

_LOCAL_EMBEDDING = ROOT / "models" / "all-MiniLM-L6-v2"
# Use the locally downloaded copy if present, else fall back to the Hub id.
EMBEDDING_MODEL = str(_LOCAL_EMBEDDING) if _LOCAL_EMBEDDING.exists() else "sentence-transformers/all-MiniLM-L6-v2"
LLM_MODEL = os.getenv("KB_LLM_MODEL", "claude-sonnet-4-6")

CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200
FETCH_K = 20          # candidates from vector search
TOP_K = 5             # passages passed to the LLM
MIN_SCORE = float(os.getenv("KB_MIN_SCORE", "0.30"))  # tune on the golden set
PROMPT_VERSION = "v2"

# Topics that must go to a human instead of getting an AI answer.
HIGH_RISK_TERMS = [
    "claim decision", "approve my claim", "reject", "underwrit", "eligible for",
    "should i buy", "recommend a plan", "best plan", "best health plan", "which plan should", "complaint", "lawsuit", "legal advice",
]
