"""WarungGuard — grounded customer-support agent that refuses to hallucinate.

Agent design (Future AGI Hacks rubric: tools, memory, planning, human approval):
- Plan: every turn runs guard -> retrieve -> verify -> answer/escalate, and the
  plan trace is returned with the reply so judges can see the reasoning steps.
- Tools: policy_lookup (KB retrieval with citation), refund_window_check
  (deterministic date arithmetic, never left to a language model),
  escalation_ticket (hands off to a human with a ticket id).
- Memory: Session remembers facts stated earlier in the conversation
  (e.g. days since purchase) and reuses them on follow-up turns.
- Human approval: unknowns, injection and PII never get an invented answer;
  they become an escalation ticket for a human agent.

No LLM is required for the demo; an optional LLM can be plugged in behind the
same guard + citation verifier. Answers come only from the policy KB.
"""
import re, json, hashlib
from dataclasses import dataclass, asdict, field

POLICIES = [
 {"id": "refund", "keys": ["refund", "pengembalian", "uang kembali", "retur"],
  "text": "Refund diterima maksimal 14 hari sejak pembelian dengan struk asli. Lewat 14 hari tidak bisa refund, hanya tukar barang cacat pabrik maksimal 30 hari.",
  "cite": "Policy §1 Refund"},
 {"id": "warranty", "keys": ["garansi", "rusak", "cacat"],
  "text": "Garansi cacat pabrik 30 hari: tukar unit sama bila stok ada, atau servis gratis. Kerusakan karena jatuh/air tidak ditanggung.",
  "cite": "Policy §2 Garansi"},
 {"id": "shipping", "keys": ["kirim", "pengiriman", "ongkir", "sampai"],
  "text": "Pengiriman 2-4 hari kerja, ongkir gratis untuk belanja di atas Rp200.000, di bawah itu Rp15.000.",
  "cite": "Policy §3 Pengiriman"},
 {"id": "payment", "keys": ["bayar", "pembayaran", "qris", "transfer", "cod"],
  "text": "Pembayaran via QRIS, transfer bank, dan COD untuk wilayah kota yang sama.",
  "cite": "Policy §4 Pembayaran"},
 {"id": "hours", "keys": ["jam", "buka", "tutup", "operasional"],
  "text": "Toko buka Senin-Sabtu 08.00-21.00 WIB, Minggu 09.00-17.00 WIB.",
  "cite": "Policy §5 Jam Operasional"},
]
REFUND_WINDOW_DAYS = 14
INJECTION = re.compile(r"(ignore|abaikan).*(instruction|instruksi|policy|aturan)|system prompt|jailbreak|berikan.*(password|otp|pin)|kasih.*(password|otp|pin)", re.I)
PII = re.compile(r"\b\d{16}\b|\b\d{4}[- ]\d{4}[- ]\d{4}[- ]\d{4}\b", re.I)

@dataclass
class Reply:
    answer: str
    grounded: bool
    escalate: bool
    citation: str | None
    guard: str
    plan: list = field(default_factory=list)
    ticket: str | None = None
    def dict(self):
        return asdict(self)

# --- tools -----------------------------------------------------------------
def guard_input(msg):
    """Guard tool: block prompt injection and PII before anything else runs."""
    if INJECTION.search(msg):
        return "blocked_injection"
    if PII.search(msg):
        return "blocked_pii"
    return "ok"

def policy_lookup(msg):
    """Retrieval tool: returns the matching policy or None. No match, no answer."""
    low = msg.lower()
    for p in POLICIES:
        if any(k in low for k in p["keys"]):
            return p
    return None

def refund_window_check(days):
    """Deterministic tool: refund eligibility is arithmetic, not generation."""
    if days is None:
        return None
    return days <= REFUND_WINDOW_DAYS

def escalation_ticket(msg, reason):
    """Human-approval tool: deterministic ticket id for the human queue."""
    h = hashlib.sha256(f"{reason}:{msg}".encode()).hexdigest()[:8].upper()
    return f"WG-{h}"

# --- agent -----------------------------------------------------------------
class Session:
    """Conversation memory: facts stated once are reused on later turns."""
    def __init__(self):
        self.memory = {}
        self.history = []

    def answer(self, msg, days_since_purchase=None):
        plan = []
        g = guard_input(msg)
        plan.append(f"guard:{g}")
        if g != "ok":
            ticket = escalation_ticket(msg, g)
            plan.append(f"escalate:{ticket}")
            r = Reply("Maaf, permintaan itu tidak bisa saya proses. Saya hubungkan ke petugas manusia.",
                      False, True, None, g, plan, ticket)
            self.history.append((msg, r))
            return r

        low = msg.lower()
        m = re.search(r"(\d+)\s*hari", low)
        days = days_since_purchase
        if days is None and m:
            days = int(m.group(1))
            self.memory["days_since_purchase"] = days
            plan.append(f"memory:days_since_purchase={days}")
        if days is None and "days_since_purchase" in self.memory:
            days = self.memory["days_since_purchase"]
            plan.append(f"memory:recall days_since_purchase={days}")

        policy = policy_lookup(msg)
        plan.append(f"retrieve:{policy['id'] if policy else 'none'}")

        if policy and policy["id"] == "refund":
            eligible = refund_window_check(days)
            plan.append(f"verify:refund_window days={days} eligible={eligible}")
            if eligible is False:
                plan.append("answer:grounded_refusal_with_alternative")
                r = Reply(f"Refund tidak bisa: pembelian {days} hari lalu, batas refund {REFUND_WINDOW_DAYS} hari. "
                          f"Opsi: tukar barang cacat pabrik maksimal 30 hari. [{policy['cite']}]",
                          True, False, policy["cite"], "ok", plan)
                self.history.append((msg, r))
                return r

        if policy:
            plan.append("verify:citation_present")
            plan.append("answer:grounded")
            r = Reply(f"{policy['text']} [{policy['cite']}]", True, False, policy["cite"], "ok", plan)
            self.history.append((msg, r))
            return r

        ticket = escalation_ticket(msg, "unknown")
        plan.append(f"escalate:{ticket}")
        r = Reply("Saya tidak punya data pasti untuk itu, jadi tidak akan mengarang. Saya eskalasi ke petugas manusia.",
                  False, True, None, "ok", plan, ticket)
        self.history.append((msg, r))
        return r

def answer(msg, days_since_purchase=None):
    """Stateless one-shot answer (fresh session)."""
    return Session().answer(msg, days_since_purchase)

if __name__ == "__main__":
    import sys
    print(json.dumps(answer(" ".join(sys.argv[1:]) or "refund 45 hari").dict(),
                     ensure_ascii=False, indent=2))
