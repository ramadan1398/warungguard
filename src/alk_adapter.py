"""Agent Learning Kit gate reporting — verified local evidence, no faking.

Verified locally with agent-learning-kit 0.3.8 in `.venv-alk`:
  1. `agent-learn init` scaffolded the run preset in a scratch directory;
     running it in this repo correctly refused to overwrite README/manifest.
  2. The scaffold schema was merged into `manifests/run.json` with all 24
     WarungGuard episodes and a Python callable (`src/alk_agent.py`).
  3. `agent-learn run manifests/run.json --markdown artifacts/local-report.md
     --output artifacts/run.json` passed offline with no API keys:
     24 cases, evaluation score 0.8848 against a 0.7 threshold.

This module only reports local gates. It never logs in, builds a cloud
environment, pushes, or fabricates a Future AGI cloud result.
"""
import importlib.util
import json
import os
import shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _manifest_is_alk_native():
    path = os.path.join(ROOT, "manifests", "run.json")
    try:
        with open(path, encoding="utf-8") as handle:
            manifest = json.load(handle)
    except (OSError, json.JSONDecodeError):
        return False
    return (
        manifest.get("version") == "agent-learning.run.v1"
        and len(manifest.get("scenario", {}).get("dataset", [])) == 24
        and manifest.get("agent", {}).get("type") == "python"
    )


def _local_report_passed():
    path = os.path.join(ROOT, "artifacts", "run.json")
    try:
        with open(path, encoding="utf-8") as handle:
            report = json.load(handle)
    except (OSError, json.JSONDecodeError):
        return False
    summary = report.get("summary", {})
    return (
        report.get("status") == "passed"
        and summary.get("case_count") == 24
        and summary.get("evaluation_passed") is True
    )


def gate_status():
    venv_cli = os.path.join(ROOT, ".venv-alk", "bin", "agent-learn")
    return {
        "local_rl_env": os.path.exists(os.path.join(ROOT, "src", "rl_env.py")),
        "local_benchmark_report": os.path.exists(
            os.path.join(ROOT, "data", "rl-benchmark.json")
        ),
        "dockerfile_present": os.path.exists(os.path.join(ROOT, "Dockerfile")),
        "alk_native_manifest_present": _manifest_is_alk_native(),
        "agent_learning_kit_installed_in_venv": os.path.exists(venv_cli),
        "agent_learning_kit_importable_in_current_python": (
            importlib.util.find_spec("fi") is not None
        ),
        "agent_learn_cli_available": os.path.exists(venv_cli)
        or shutil.which("agent-learn") is not None,
        "alk_local_report_passed": _local_report_passed(),
        "fagi_cli_on_path": shutil.which("fagi") is not None,
        "fi_keys_in_env": bool(
            os.getenv("FI_API_KEY") and os.getenv("FI_SECRET_KEY")
        ),
    }


NEXT_STEPS = [
    "Builder approves GitHub push of the RL/ALK update",
    "Builder logs in: fagi auth login",
    "fagi sim env create --repo . --dry-run --json",
    "fagi sim env create --repo . --yes --wait --json  (until Ready)",
    "Trigger cloud runs and screenshot evidence for judges",
    "Builder approves Spaces submission edit before 8 Jan 2027, 01:29 WIB",
]


def main():
    status = gate_status()
    print(json.dumps({"gates": status, "next_steps": NEXT_STEPS}, indent=2))
    if status["alk_local_report_passed"]:
        print(
            "ALK LOCAL PASS: agent-learning-kit 0.3.8 run passed 24 cases "
            "offline. Cloud Ready remains a separate builder-approved gate."
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
