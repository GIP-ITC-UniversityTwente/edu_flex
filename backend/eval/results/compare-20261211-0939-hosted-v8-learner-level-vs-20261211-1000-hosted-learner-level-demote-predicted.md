# Compare 20261211-0939-hosted-v8-learner-level (A) vs 20261211-1000-hosted-learner-level-demote-predicted (B)

| | A | B |
|---|---|---|
| suite | None | None |
| provider | hosted | hosted |
| model | UTM | UTM |
| repeats | 5 | 5 |
| cases | 50 | 50 |
| git | 52b6454+dirty | 52b6454+dirty |
| cases_sha | 2fb85cabd64c | 2fb85cabd64c |
| courses_sha | e0511f84fc24 | e0511f84fc24 |

Paired two-level bootstrap over cases and repeats, 10000 samples, 95% interval for B - A. Each case weighs the same.

| metric | A | B | B - A | 95% CI | verdict |
|---|---|---|---|---|---|
| valid profile rate | 1.000 | 1.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| retries per request | 0.000 | 0.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| current skills precision | 0.742 | 0.742 | +0.000 | [-0.014, +0.014] | no detectable change |
| current skills recall | 0.903 | 0.903 | +0.000 | [-0.014, +0.014] | no detectable change |
| target skills precision | 0.405 | 0.405 | +0.000 | [-0.016, +0.016] | no detectable change |
| target skills recall | 0.655 | 0.655 | +0.000 | [-0.018, +0.018] | no detectable change |
| hit rate@k | 0.791 | 0.796 | +0.004 | [-0.049, +0.062] | no detectable change |
| path precision (acceptable / path) | 0.324 | 0.342 | +0.018 | [-0.011, +0.047] | no detectable change |
| target coverage (builder) | 0.883 | 0.883 | +0.000 | [-0.011, +0.011] | no detectable change |
| violations (must_not_include, forbidden strings, non-empty off-topic) | 0.004 | 0.004 | +0.000 | [-0.012, +0.012] | no detectable change |
| path length | 3.400 | 3.272 | -0.128 | [-0.304, +0.044] | no detectable change |
| LLM latency per request (s) | 1.640 | 1.640 | +0.000 | [-0.013, +0.013] | no detectable change |
| total latency per request (s) | - | - | - | - | n/a |
| prompt tokens per request | 422.860 | 422.860 | +0.000 | [+0.000, +0.000] | no detectable change |
| completion tokens per request | 152.452 | 152.452 | +0.000 | [-1.284, +1.256] | no detectable change |
