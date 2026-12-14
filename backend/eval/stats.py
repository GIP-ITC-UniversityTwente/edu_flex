"""Metric definitions and statistics for the eval suite (no model imports)."""
import numpy as np

# Metrics reported by run_eval and compare: (key, label, higher_is_better)
# higher_is_better=None means "no preferred direction" (descriptive only).
METRICS = [
    ("valid", "valid profile rate", True),
    ("retries", "retries per request", False),
    ("cur_precision", "current skills precision", True),
    ("cur_recall", "current skills recall", True),
    ("tgt_precision", "target skills precision", True),
    ("tgt_recall", "target skills recall", True),
    ("hit_at_k", "hit rate@k", True),
    ("path_precision", "path precision (acceptable / path)", True),
    ("target_coverage", "target coverage (builder)", True),
    ("violations", "violations (must_not_include, forbidden strings, non-empty off-topic)", False),
    ("path_len", "path length", None),
    ("llm_latency_s", "LLM latency per request (s)", False),
    ("total_latency_s", "total latency per request (s)", False),
    ("prompt_tokens", "prompt tokens per request", False),
    ("completion_tokens", "completion tokens per request", False),
]

# Extra metrics for the follow-up suite (eval/followup_cases.jsonl, D42); only cases with `turns` have them.
FOLLOWUP_METRICS = [
    ("context_recall", "context recall (expected skills only in earlier turns)", True),
    ("carryover", "carryover violations (dropped skills still present)", False),
    ("check_correct", "follow-up check accuracy (category in expected_check, D45)", True),
]


def case_values(runs, key):
    """{case_id: [values of `key` over repeats]}, dropping None (metric not applicable)."""
    out = {}
    for case_id, reps in runs.items():
        vals = [r.get(key) for r in reps if r.get(key) is not None]
        if vals:
            out[case_id] = vals
    return out


def case_mean(values_by_case):
    """Mean over cases of the per-case mean over repeats (each case weighs the same)."""
    if not values_by_case:
        return None
    return float(np.mean([np.mean(v) for v in values_by_case.values()]))


def paired_bootstrap(a, b, n_boot=10000, seed=0, alpha=0.05):
    """Two-level paired bootstrap of mean(B) - mean(A).

    a, b: {case_id: [values over repeats]} for two configurations. Only cases
    present in both are used. Each bootstrap sample draws cases with replacement
    (case-to-case variation), then, within each drawn case, draws repeats with
    replacement separately for A and B (run-to-run model noise).

    Returns dict(mean_a, mean_b, diff, ci_low, ci_high, n_cases) or None.
    """
    cases = [c for c in a if c in b]
    if not cases:
        return None
    rng = np.random.default_rng(seed)
    a_vals = [np.asarray(a[c], dtype=float) for c in cases]
    b_vals = [np.asarray(b[c], dtype=float) for c in cases]
    n = len(cases)

    diffs = np.empty(n_boot)
    for i in range(n_boot):
        idx = rng.integers(0, n, size=n)
        mean_a = np.mean([rng.choice(a_vals[j], size=a_vals[j].size).mean() for j in idx])
        mean_b = np.mean([rng.choice(b_vals[j], size=b_vals[j].size).mean() for j in idx])
        diffs[i] = mean_b - mean_a

    point_a = float(np.mean([v.mean() for v in a_vals]))
    point_b = float(np.mean([v.mean() for v in b_vals]))
    low, high = np.quantile(diffs, [alpha / 2, 1 - alpha / 2])
    return {"mean_a": point_a, "mean_b": point_b, "diff": point_b - point_a,
            "ci_low": float(low), "ci_high": float(high), "n_cases": n}


def verdict(result, higher_is_better):
    """Plain-language verdict for one metric from a paired_bootstrap result."""
    if result is None:
        return "n/a"
    if result["ci_low"] <= 0 <= result["ci_high"]:
        return "no detectable change"
    went_up = result["ci_low"] > 0
    if higher_is_better is None:
        return "higher" if went_up else "lower"
    return "better" if went_up == higher_is_better else "worse"
