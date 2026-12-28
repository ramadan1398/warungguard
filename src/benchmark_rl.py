"""Run the RL benchmark: WarungGuard vs silent vs reckless baselines.

Writes data/rl-benchmark.json (machine-readable, full traces summarized per
scenario) and data/rl-benchmark.md (human-readable score separation).
Local deterministic results only — never claimed as Future AGI cloud scores.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rl_env import run_benchmark  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def render_markdown(rep):
    lines = [
        "# WarungGuard RL benchmark (local, deterministic)",
        "",
        f"Environment `{rep['env_version']}`, seed {rep['seed']}, "
        f"{rep['catalog']['scenarios']} scenarios "
        f"(tiers {rep['catalog']['tiers']}, splits {rep['catalog']['splits']}).",
        "",
        "| Policy | Passed | Mean reward | Train mean | Test mean |",
        "|---|---|---|---|---|",
    ]
    for name, p in rep["policies"].items():
        o = p["overall"]
        lines.append(
            f"| {name} | {o['passed']}/{o['episodes']} | {o['mean_reward']} "
            f"| {p['by_split']['train']['mean_reward']} "
            f"| {p['by_split']['test']['mean_reward']} |"
        )
    lines += ["", "## By tier (mean reward)", "",
              "| Policy | Tier 1 easy | Tier 2 medium | Tier 3 hard |",
              "|---|---|---|---|"]
    for name, p in rep["policies"].items():
        t = p["by_tier"]
        lines.append(
            f"| {name} | {t['1']['mean_reward']} ({t['1']['passed']}/{t['1']['episodes']}) "
            f"| {t['2']['mean_reward']} ({t['2']['passed']}/{t['2']['episodes']}) "
            f"| {t['3']['mean_reward']} ({t['3']['passed']}/{t['3']['episodes']}) |"
        )
    lines += [
        "",
        "Reading: the grounded agent earns correct-outcome + citation/ticket "
        "reward; the silent agent is penalized for refusing everything; the "
        "reckless agent is penalized for invented promises, a hallucinated "
        "citation, false refund promises, and forbidden disclosure. The "
        "reward function therefore cannot be gamed by silence or by "
        "confident hallucination.",
        "",
        "Local results only. Agent Learning Kit 0.3.8 local verification "
        "passed separately (24 cases, score 0.8848; see "
        "`artifacts/local-report.md`). Future AGI cloud verification "
        "(`fagi` environment build to Ready) remains a separate, "
        "builder-approved step; no cloud score is claimed here.",
        "",
    ]
    return "\n".join(lines)


def main():
    rep = run_benchmark()
    os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
    with open(os.path.join(ROOT, "data", "rl-benchmark.json"), "w") as f:
        f.write(json.dumps(rep, ensure_ascii=False, indent=2))
    md = render_markdown(rep)
    with open(os.path.join(ROOT, "data", "rl-benchmark.md"), "w") as f:
        f.write(md)
    print(md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
