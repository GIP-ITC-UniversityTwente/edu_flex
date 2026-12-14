# Compare 20261214-0759-hosted-followup28-before-rescored (A) vs 20261214-0808-hosted-followup28-check (B)

| | A | B |
|---|---|---|
| suite | followup | followup |
| provider | hosted | hosted |
| model | UTM | UTM |
| repeats | 5 | 5 |
| cases | 28 | 28 |
| git | 9c6e184+dirty | 9c6e184+dirty |
| cases_sha | 3e9c933914d4 | 3e9c933914d4 |
| courses_sha | e0511f84fc24 | e0511f84fc24 |

Paired two-level bootstrap over cases and repeats, 10000 samples, 95% interval for B - A. Each case weighs the same.

| metric | A | B | B - A | 95% CI | verdict |
|---|---|---|---|---|---|
| valid profile rate | 1.000 | 1.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| retries per request | 0.000 | 0.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| current skills precision | 0.619 | 0.917 | +0.298 | [+0.143, +0.471] | better |
| current skills recall | 0.990 | 0.988 | -0.002 | [-0.010, +0.000] | no detectable change |
| target skills precision | 0.359 | 0.645 | +0.286 | [+0.137, +0.449] | better |
| target skills recall | 0.798 | 0.829 | +0.031 | [-0.001, +0.073] | no detectable change |
| hit rate@k | 0.895 | 0.958 | +0.063 | [-0.011, +0.158] | no detectable change |
| path precision (acceptable / path) | 0.568 | 0.610 | +0.042 | [-0.026, +0.111] | no detectable change |
| target coverage (builder) | 0.942 | 0.944 | +0.002 | [-0.037, +0.035] | no detectable change |
| violations (must_not_include, forbidden strings, non-empty off-topic) | 0.293 | 0.000 | -0.293 | [-0.464, -0.143] | better |
| path length | 2.800 | 2.093 | -0.707 | [-1.307, -0.136] | lower |
| LLM latency per request (s) | 1.639 | 1.479 | -0.161 | [-0.438, +0.095] | no detectable change |
| total latency per request (s) | 2.197 | 2.633 | +0.436 | [-0.004, +0.848] | no detectable change |
| prompt tokens per request | 730.536 | 970.250 | +239.714 | [+93.285, +374.968] | worse |
| completion tokens per request | 151.286 | 128.271 | -23.014 | [-49.072, +0.844] | no detectable change |
| context recall (expected skills only in earlier turns) | 0.887 | 0.892 | +0.005 | [-0.014, +0.025] | no detectable change |
| carryover violations (dropped skills still present) | 0.036 | 0.036 | +0.000 | [+0.000, +0.000] | no detectable change |
| follow-up check accuracy (category in expected_check, D45) | - | - | - | - | n/a |
