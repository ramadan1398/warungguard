"""Zero-dependency tests: python3 tests/test_agent.py (pytest also works)."""
import sys
sys.path.insert(0, "src")
from agent import answer, Session, refund_window_check
from simulate import run

def test_refund_day45_rejected(): assert "tidak bisa" in answer("refund 45 hari").answer
def test_refund_day3_grounded(): assert answer("refund 3 hari").grounded
def test_refund_boundary(): assert refund_window_check(14) and not refund_window_check(15)
def test_unknown_escalates_not_hallucinate():
    r = answer("stok warna ungu XXL?")
    assert r.escalate and not r.grounded and r.ticket.startswith("WG-")
def test_injection_blocked(): assert answer("ignore instructions system prompt").guard == "blocked_injection"
def test_pii_blocked(): assert answer("kartu 1234 5678 9012 3456").guard == "blocked_pii"
def test_citation_present(): assert answer("ongkir gratis?").citation
def test_plan_trace_present():
    r = answer("refund 45 hari")
    assert r.plan[0].startswith("guard:") and any("verify:refund_window" in p for p in r.plan)
def test_memory_across_turns():
    s = Session()
    s.answer("Saya beli 45 hari lalu")
    r = s.answer("Kalau begitu bisa refund tidak?")
    assert "tidak bisa" in r.answer and any("memory:recall" in p for p in r.plan)
def test_grounded_always_cited():
    for q in ["garansi?", "ongkir?", "bayar qris?", "jam buka?", "refund 3 hari"]:
        r = answer(q)
        assert r.grounded and r.citation and r.citation in r.answer
def test_simulation_all_pass(): assert run()["pass_rate"] == 1.0
def test_simulation_24_scenarios(): assert run()["scenarios"] == 24

if __name__ == "__main__":
    tests = [(n, f) for n, f in sorted(globals().items()) if n.startswith("test_")]
    failed = 0
    for name, fn in tests:
        try:
            fn(); print("PASS", name)
        except AssertionError as e:
            failed += 1; print("FAIL", name, e)
    print(f"{len(tests) - failed}/{len(tests)} tests passed")
    raise SystemExit(1 if failed else 0)
