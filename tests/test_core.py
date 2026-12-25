from orbitqa.core import report_hash, canonical_report, verdict
def test_hash_is_32_bytes(): assert len(report_hash(b"x"))==32
def test_canonical_ignores_key_order():
    assert canonical_report({"b":1,"a":2})==canonical_report({"a":2,"b":1})
def test_verdict():
    assert verdict({"cases":[{"result":"pass"}]})=="PASS"
    assert verdict({"cases":[{"result":"fail"}]})=="FAIL"
    assert verdict({"cases":[]})=="NO_CASES"
