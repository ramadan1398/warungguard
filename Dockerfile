# WarungGuard RL environment — prepared for the Future AGI cloud gate
# (fagi sim env create --repo .). Not built/run locally in this change;
# building and the cloud environment creation are builder-approved steps.
FROM python:3.12-slim
WORKDIR /app
COPY src/ src/
COPY data/ data/
COPY tests/ tests/
COPY manifests/ manifests/
COPY artifacts/ artifacts/
COPY requirements-alk.txt ./
COPY demo.py README.md SUBMISSION.md ./
# Zero runtime dependencies for the agent, RL env, and benchmark (stdlib-only).
# Agent Learning Kit 0.3.8 is pinned in requirements-alk.txt and verified
# locally outside the image; the cloud build may install it if required.
# Default: reproduce the local benchmark. The HTTP demo entrypoint is
# available with: python3 demo.py  (port 4174)
CMD ["python3", "src/benchmark_rl.py"]
