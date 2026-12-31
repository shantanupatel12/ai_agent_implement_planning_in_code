import re
from .contract import Evidence

def valid(e: Evidence | None, step_id: str, release_id: str, now: float, policy: dict) -> bool:
    if not e or not e.passed or e.source != "verifier":
        return False
    if e.step_id != step_id or e.release_id != release_id:
        return False
    return 0 <= now - e.produced_at <= policy["max_evidence_age_s"]

def redact(text: str) -> str:
    return re.sub(r"[\w.+-]+@[\w-]+\.\w+|sk-[\w-]{8,}|password=\S+", "<redacted>", text)
