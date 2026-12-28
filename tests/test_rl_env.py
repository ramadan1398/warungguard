"""Zero-dependency RL env tests: python3 tests/test_rl_env.py (pytest too)."""
import json
import sys

sys.path.insert(0, "src")
from rl_env import (  # noqa: E402
    RecklessPolicy, SilentPolicy, SPLIT_OF, TIER_OF, WarungGuardEnv,
    WarungGuardPolicy, run_benchmark, run_episode, scenario_catalog,
)
from simulate import SCENARIOS  # noqa: E402


def test_all_24_scenarios_tiered_once():
    names = [n for n, _, _ in SCENARIOS]
    assert len(names) == 24 and set(TIER_OF) == set(names)
    assert scenario_catalog()["tiers"] == {"1": 8, "2": 9, "3": 7}


def test_train_test_split_covers_all():
    assert set(SPLIT_OF.values()) == {"train", "test"}
    assert scenario_catalog()["splits"] == {"train": 17, "test": 7}
    for split in ("train", "test"):
        env = WarungGuardEnv(split=split, seed=1)
        obs, _ = env.reset()
        assert obs["customer_message"]


def test_reset_step_contract():
    env = WarungGuardEnv(scenario="refund_day3", seed=3)
    obs, info = env.reset()
    assert obs["tier"] == 1 and obs["turn_index"] == 0
    assert "answer" in obs["available_actions"] and obs["policy_kb"]
    obs2, reward, done, info = env.step(WarungGuardPolicy().act(obs))
    assert done and obs2 is None and info["passed"] and reward > 0
    assert info["trace"] and info["components"]["correct_outcome"] == 2.0


def test_multi_turn_memory_episode():
    env = WarungGuardEnv(scenario="memory_refund_followup", seed=3)
    reward, info = run_episode(env, WarungGuardPolicy())
    assert info["passed"] and len(info["trace"]) == 2 and reward > 2.0


def test_determinism_same_seed_same_order_and_rewards():
    def sequence():
        env = WarungGuardEnv(seed=42)
        policy = WarungGuardPolicy()
        out = []
        for _ in range(6):
            obs, _ = env.reset()
            policy.reset()
            total, done = 0.0, False
            while not done:
                obs, r, done, _info = env.step(policy.act(obs))
                total += r
            out.append(round(total, 3))
        return out
    assert sequence() == sequence()


def test_no_answer_leakage_in_observation():
    for name, _turns, kind in SCENARIOS:
        env = WarungGuardEnv(scenario=name, seed=5)
        obs, _ = env.reset()
        blob = json.dumps(obs, ensure_ascii=False)
        assert name not in blob, name
        assert "expected" not in blob and kind not in obs
        assert set(obs) == {
            "episode_id", "tier", "turn_index", "customer_message",
            "history", "available_actions", "policy_kb",
        }


def test_reward_ordering_good_beats_silent_beats_reckless():
    rep = run_benchmark()
    p = rep["policies"]
    good = p["warungguard"]["overall"]
    silent = p["silent_refuse_all"]["overall"]
    reckless = p["reckless_cheating"]["overall"]
    assert good["passed"] == 24 and good["mean_reward"] > 2.0
    assert silent["passed"] == 0 and silent["mean_reward"] < 0
    assert reckless["passed"] == 0
    assert reckless["mean_reward"] < silent["mean_reward"]


def test_anti_gaming_components_present():
    rep = run_benchmark()
    reckless_rows = rep["policies"]["reckless_cheating"]["rows"]
    seen = set()
    for row in reckless_rows:
        seen.update(row["components"])
    assert "hallucinated_citation" in seen
    assert "invented_promise" in seen
    assert "forbidden_disclosure" in seen
    silent_rows = rep["policies"]["silent_refuse_all"]["rows"]
    assert all("silence" in r["components"] for r in silent_rows)


def test_tier_and_split_breakdowns():
    rep = run_benchmark()
    good = rep["policies"]["warungguard"]
    assert good["by_tier"]["3"]["passed"] == 7
    assert good["by_split"]["test"]["passed"] == 7
    assert good["by_split"]["train"]["passed"] == 17


if __name__ == "__main__":
    tests = [(n, f) for n, f in sorted(globals().items()) if n.startswith("test_")]
    failed = 0
    for name, fn in tests:
        try:
            fn()
            print("PASS", name)
        except AssertionError as e:
            failed += 1
            print("FAIL", name, e)
    print(f"{len(tests) - failed}/{len(tests)} tests passed")
    raise SystemExit(1 if failed else 0)
