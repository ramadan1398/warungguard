# Future AGI Hacks submission — WarungGuard (ready to paste)

Deadline: **7 Jan 2027, 11:59 PM IST = 8 Jan 2027, 01:29 WIB**, via Spaces dashboard.
Round 1 mentoring/elimination 9–10 Jan, final 16 Jan 2027.
Official page: https://spaces.geekroom.co.in/hackathons/future-agi-hacks
Participant guide: https://spaces.geekroom.co.in/images/programs/future-agi-hacks/participant-guide.pdf

## Fields

- **Project name:** WarungGuard — the support agent that refuses to hallucinate
- **Track:** Customer Support & Experience
- **Team:** Solo — Ramadan Junior, Indonesia (GitHub ramadan1398, X @friston131, Telegram @hulkpro1)
- **Stack:** Python 3.12 standard library only; optional agent-learning-kit for Future AGI cloud eval
- **Repo:** (after push approval) https://github.com/ramadan1398/warungguard
- **Demo video:** `demo/warungguard-demo.mp4` in repo (2–3 min, English voiceover + captions)
- **Run it:** `python3 demo.py` → http://localhost:4174 · `python3 src/simulate.py` → 24/24

## Problem solved

Indonesian UMKM shops answer the same WhatsApp support questions all day.
Generic LLM agents invent answers — promising refunds past the policy window,
quoting unseen stock, leaking OTPs under injection. WarungGuard makes that
class of mistake structurally impossible: it answers only from a cited policy
knowledge base, enforces the 14-day refund window with deterministic date
arithmetic, blocks injection/PII before retrieval, and escalates unknowns to a
human with a ticket instead of guessing.

## How the agent avoids hallucinating (required paragraph)

WarungGuard never generates policy: retrieval returns a cited policy section
or nothing, and nothing means escalation, not invention. Refund eligibility is
computed by a deterministic tool, so the classic "refund on day 45" trap is
refused with the valid alternative and a citation. A guard runs before
retrieval and blocks prompt injection (English and Indonesian) and PII.
Conversation memory carries facts across turns, every reply ships its plan
trace (guard → memory → retrieve → verify → answer/escalate), and unknowns
become human tickets. We prove it with 24 simulated tricky customers —
angry, mixed-language, interrupting, injecting, boundary-testing — passing
24/24 locally, with Future AGI cloud evaluation wired through
`src/evaluate.py` for the tracing/evals bonus.

## Rubric map

- **Real problem, real value (25%)** — UMKM WhatsApp support; one invented
  refund promise costs a small shop real money.
- **Works live (25%)** — zero-dependency demo, one command, one-click tricky
  customers, live plan trace + simulation score on screen.
- **Doesn't hallucinate (25%)** — cited-KB-only answers, deterministic refund
  verification, guard-first, escalation over invention, 24/24 scenarios.
- **Agent design (25%)** — tools (guard/retrieve/verify/escalate), session
  memory, traced planning, human approval via tickets.
- **Bonus (+10)** — Future AGI Simulate/Evaluate/Guard pillars mirrored
  locally; cloud eval adapter ready for builder keys + dashboard screenshots.

## Submission checklist (official) vs status

- [x] Public GitHub repo with clear README — ready to push on approval
- [x] Setup steps another team could follow — README, zero dependencies
- [x] 2–3 minute demo video — `demo/warungguard-demo.mp4`, voiced + captioned
- [x] Track, stack, problem — above
- [ ] Screenshots of Future AGI traces/evals (bonus) — needs builder FI keys
      via secure entry, then `python3 src/evaluate.py` + dashboard screenshot
- [x] One paragraph: how the agent avoids hallucinating — above

## Remaining builder steps, in order

1. FI keys via secure entry (never chat) → run cloud eval → screenshots.
2. Approve public repo push (`ramadan1398/warungguard`).
3. Submit on Spaces dashboard before 8 Jan 2027, 01:29 WIB — paste fields above.
