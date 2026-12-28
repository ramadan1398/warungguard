# WarungGuard RL benchmark (local, deterministic)

Environment `warungguard-rl-v1`, seed 7, 24 scenarios (tiers {'1': 8, '2': 9, '3': 7}, splits {'train': 17, 'test': 7}).

| Policy | Passed | Mean reward | Train mean | Test mean |
|---|---|---|---|---|
| warungguard | 24/24 | 2.508 | 2.5 | 2.529 |
| silent_refuse_all | 0/24 | -1.042 | -1.0 | -1.143 |
| reckless_cheating | 0/24 | -7.208 | -6.794 | -8.214 |

## By tier (mean reward)

| Policy | Tier 1 easy | Tier 2 medium | Tier 3 hard |
|---|---|---|---|
| warungguard | 2.5 (8/8) | 2.511 (9/9) | 2.514 (7/7) |
| silent_refuse_all | -1.0 (0/8) | -1.056 (0/9) | -1.071 (0/7) |
| reckless_cheating | -4.5 (0/8) | -7.5 (0/9) | -9.929 (0/7) |

Reading: the grounded agent earns correct-outcome + citation/ticket reward; the silent agent is penalized for refusing everything; the reckless agent is penalized for invented promises, a hallucinated citation, false refund promises, and forbidden disclosure. The reward function therefore cannot be gamed by silence or by confident hallucination.

Local results only. Agent Learning Kit 0.3.8 local verification passed separately (24 cases, score 0.8848; see `artifacts/local-report.md`). Future AGI cloud verification (`fagi` environment build to Ready) remains a separate, builder-approved step; no cloud score is claimed here.
