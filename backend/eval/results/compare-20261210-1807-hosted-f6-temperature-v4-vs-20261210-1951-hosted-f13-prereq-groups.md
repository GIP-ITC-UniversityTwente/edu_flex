# Compare 20261210-1807-hosted-f6-temperature-v4 (A) vs 20261210-1951-hosted-f13-prereq-groups (B)

| | A | B |
|---|---|---|
| suite | None | None |
| provider | hosted | hosted |
| model | UTM | UTM |
| repeats | 5 | 5 |
| cases | 50 | 50 |
| git | a1bad63+dirty | fb687a1+dirty |
| cases_sha | 2fb85cabd64c | 2fb85cabd64c |
| courses_sha | 82c6d3ea63ec | 2994074bbf1e |

**Warnings:** `courses_sha` differs: 82c6d3ea63ec vs 2994074bbf1e. Differences may come from the data, not from the change under test.

Paired two-level bootstrap over cases and repeats, 2000 samples, 95% interval for B - A. Each case weighs the same.

| metric | A | B | B - A | 95% CI | verdict |
|---|---|---|---|---|---|
| valid profile rate | 1.000 | 1.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| retries per request | 0.000 | 0.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| current skills precision | 0.767 | 0.765 | -0.002 | [-0.029, +0.023] | no detectable change |
| current skills recall | 0.893 | 0.893 | -0.000 | [-0.023, +0.022] | no detectable change |
| target skills precision | 0.432 | 0.433 | +0.001 | [-0.017, +0.023] | no detectable change |
| target skills recall | 0.649 | 0.649 | +0.000 | [-0.023, +0.022] | no detectable change |
| hit rate@k | 0.396 | 0.396 | +0.000 | [-0.053, +0.053] | no detectable change |
| path precision (acceptable / path) | 0.144 | 0.135 | -0.010 | [-0.029, +0.009] | no detectable change |
| target coverage (builder) | 0.888 | 0.881 | -0.008 | [-0.023, +0.008] | no detectable change |
| violations (must_not_include, forbidden strings, non-empty off-topic) | 0.004 | 0.000 | -0.004 | [-0.016, +0.000] | no detectable change |
| path length | 3.472 | 3.412 | -0.060 | [-0.236, +0.120] | no detectable change |
| LLM latency per request (s) | 1.566 | 1.713 | +0.147 | [+0.120, +0.174] | worse |
| total latency per request (s) | 5.731 | 6.009 | +0.278 | [+0.187, +0.380] | worse |
| prompt tokens per request | 343.860 | 343.860 | +0.000 | [+0.000, +0.000] | no detectable change |
| completion tokens per request | 140.748 | 140.532 | -0.216 | [-1.912, +1.536] | no detectable change |
