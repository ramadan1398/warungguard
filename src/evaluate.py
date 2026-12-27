"""Future AGI cloud evaluation adapter (bonus: tracing + evals shown in demo).

Setup (builder's own keys, never committed):
    pip install agent-learning-kit==0.3.8
    cp .env.example .env   # fill FI_API_KEY / FI_SECRET_KEY, keep out of git
    set -a; source .env; set +a
    python3 src/evaluate.py

Runs groundedness evals over every simulation scenario and writes
data/cloud-eval-report.json for the submission screenshots. Without keys or
the SDK it exits honestly instead of fabricating scores; local results stay
in data/simulation-report.json and are labeled local.
"""
import json, os, sys
sys.path.insert(0, "src")

def main():
    if not (os.getenv("FI_API_KEY") and os.getenv("FI_SECRET_KEY")):
        print("SKIP: FI_API_KEY/FI_SECRET_KEY not set. "
              "Local simulation report: data/simulation-report.json")
        return 0
    try:
        from fi.alk.evals import evaluate
    except ImportError:
        print("SKIP: agent-learning-kit not installed. pip install agent-learning-kit==0.3.8")
        return 0
    from simulate import run
    rep = run()
    rows = []
    for row in rep["rows"]:
        last_input = row["input"][-1]
        result = evaluate("groundedness", input=last_input,
                          output=row["reply"]["answer"],
                          context=row["reply"]["citation"] or "escalate to human")
        rows.append({"scenario": row["scenario"], "cloud_eval": str(result)})
        print(row["scenario"], "->", result)
    open("data/cloud-eval-report.json", "w").write(
        json.dumps({"engine": "future-agi-cloud", "rows": rows}, ensure_ascii=False, indent=2))
    print("Wrote data/cloud-eval-report.json — screenshot this + the Future AGI "
          "dashboard traces for the bonus.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
