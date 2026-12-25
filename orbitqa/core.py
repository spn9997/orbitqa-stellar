import hashlib, json
def report_hash(data: bytes) -> bytes:
    """SHA-256 of the exact report bytes; used as Stellar MemoHash (32 bytes)."""
    return hashlib.sha256(data).digest()
def canonical_report(report: dict) -> bytes:
    return json.dumps(report, sort_keys=True, separators=(",",":")).encode()
def verdict(report: dict) -> str:
    cases=report.get("cases",[])
    if not cases: return "NO_CASES"
    return "PASS" if all(c.get("result")=="pass" for c in cases) else "FAIL"
