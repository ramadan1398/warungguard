# 🛡️ WarungGuard — the support agent that refuses to hallucinate

**Future AGI Hacks** (Geek Room × Future AGI) · Track: **Customer Support & Experience** ·
Solo builder, Indonesia · Submit by **7 Jan 2027, 11:59 PM IST** (8 Jan 01:29 WIB)

> AI agents hallucinate. WarungGuard cites policy, enforces refund windows
> deterministically, blocks injection/PII, and escalates unknowns to a human —
> proven by 24 simulated tricky customers, 24/24 passed.

## The problem (real problem, real value — 25%)

Indonesian UMKM (small shops) answer the same support questions all day on
WhatsApp: refunds, warranty, shipping, payment, opening hours. A generic LLM
agent invents answers — promising a refund on day 45 when policy says 14 days,
quoting stock it cannot see, leaking OTPs under injection. One invented refund
promise costs a small shop real money and trust. WarungGuard is built so that
class of mistake is structurally impossible, not just unlikely.

## How it doesn't hallucinate (25%)

1. **Answers only from a policy knowledge base**, and every grounded answer
   carries its citation (`[Policy §1 Refund]`). No policy match → no answer.
2. **Deterministic verification**: refund eligibility is date arithmetic in a
   tool (`refund_window_check`), never generated text. Day 14 passes, day 15
   is refused with the valid alternative (factory-defect exchange ≤30 days).
3. **Guard before generation**: prompt-injection (EN + Indonesian) and PII
   (card numbers, OTP requests) are blocked before retrieval even runs.
4. **Escalation instead of invention**: unknown stock/price/discount/branch
   questions become a human ticket (`WG-XXXXXXXX`), never a guessed answer.
5. **Plan trace on every reply**: `guard → memory → retrieve → verify →
   answer/escalate`, so a human can audit exactly why the agent said it.

## Agent design (25%)

- **Tools**: `guard_input`, `policy_lookup` (cited retrieval),
  `refund_window_check` (deterministic), `escalation_ticket` (human handoff).
- **Memory**: a `Session` remembers facts stated earlier ("saya beli 45 hari
  lalu") and applies them on follow-up turns ("bisa refund tidak?" → refused,
  with the plan showing `memory:recall`).
- **Planning**: fixed guard→retrieve→verify→answer/escalate pipeline, traced.
- **Human approval where it matters**: unknowns, injection and PII always
  route to a human with a ticket id; the agent never approves its own guess.

## Works live (25%)

Zero dependencies, Python 3.12 standard library only.

```bash
python3 demo.py            # live demo at http://localhost:4174
python3 src/simulate.py    # 24/24 tricky-customer scenarios
python3 tests/test_agent.py  # 12/12 tests
python3 src/agent.py "refund 45 hari"
```

The demo page has one-click tricky customers (angry day-45 refund, unknown
stock, injection, shipping) and shows the answer, citation, guard verdict,
ticket and plan trace live, plus the simulation score.

## Future AGI pillars (bonus: tracing + evals)

- **Simulate** — `src/simulate.py`: 24 persona scenarios (angry refund day-45,
  boundary day-14/15, mixed language, interrupt, injection EN/ID, PII,
  multi-turn memory, unknowns) → `data/simulation-report.json`, **24/24 pass**.
- **Evaluate** — local groundedness/citation/escalation checks per scenario;
  cloud eval via `src/evaluate.py` (agent-learning-kit) once the builder's
  `FI_API_KEY`/`FI_SECRET_KEY` are set in `.env` (see `.env.example`).
  Local results are labeled local; no cloud scores are claimed without keys.
- **Guard** — injection + PII guard in `src/agent.py`, before any answer.
- **Observe** — plan trace + ticket ids on every reply, ready to mirror into
  Future AGI tracing.

## Stack

Python 3.12, standard library only (http.server demo). Optional:
`agent-learning-kit==0.3.8` for Future AGI cloud evaluation. An LLM can be
plugged in behind the same guard + citation verifier without changing the
safety contract.

## Honest limits

The policy KB is a 5-policy demo set for one shop; production needs the real
store's policies and, optionally, an LLM behind the same guard. Cloud Future
AGI evaluation screenshots are added once the builder's keys are wired in —
the adapter (`src/evaluate.py`) is ready and refuses to fake scores.

## License

MIT — see `LICENSE`.
