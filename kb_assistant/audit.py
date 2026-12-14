"""Append-only JSONL log. Each record carries the hash of the previous one, so
edits or deletions are detectable (tamper-evident)."""
import hashlib
import json
from datetime import datetime, timezone

from .config import AUDIT_LOG


def _last_hash() -> str:
    if not AUDIT_LOG.exists():
        return "0" * 64
    lines = AUDIT_LOG.read_text().strip().splitlines()
    return json.loads(lines[-1])["hash"] if lines else "0" * 64


def write(record: dict) -> None:
    AUDIT_LOG.parent.mkdir(parents=True, exist_ok=True)
    record = {"ts": datetime.now(timezone.utc).isoformat(), **record, "prev": _last_hash()}
    record["hash"] = hashlib.sha256(json.dumps(record, sort_keys=True).encode()).hexdigest()
    with AUDIT_LOG.open("a") as f:
        f.write(json.dumps(record) + "\n")


def verify() -> bool:
    prev = "0" * 64
    if not AUDIT_LOG.exists():
        return True
    for line in AUDIT_LOG.read_text().splitlines():
        rec = json.loads(line)
        h = rec.pop("hash")
        if rec["prev"] != prev or hashlib.sha256(json.dumps(rec, sort_keys=True).encode()).hexdigest() != h:
            return False
        prev = h
    return True
