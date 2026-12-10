# Compare 20261210-1400-hosted-baseline-v3 (A) vs 20261210-1441-hosted-step3-structured (B)

| | A | B |
|---|---|---|
| provider | hosted | hosted |
| model | UTM | UTM |
| repeats | 5 | 5 |
| cases | 50 | 50 |
| git | c841fd5+dirty | f085637+dirty |
| cases_sha | 2fb85cabd64c | 2fb85cabd64c |
| courses_sha | f8f652f7d292 | f8f652f7d292 |

Paired two-level bootstrap over cases and repeats, 10000 samples, 95% interval for B - A. Each case weighs the same.

| metric | A | B | B - A | 95% CI | verdict |
|---|---|---|---|---|---|
| valid profile rate | 1.000 | 1.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| retries per request | 0.000 | 0.004 | +0.004 | [+0.000, +0.016] | no detectable change |
| current skills precision | 0.748 | 0.746 | -0.002 | [-0.043, +0.036] | no detectable change |
| current skills recall | 0.859 | 0.884 | +0.025 | [-0.012, +0.065] | no detectable change |
| target skills precision | 0.417 | 0.415 | -0.002 | [-0.036, +0.031] | no detectable change |
| target skills recall | 0.594 | 0.632 | +0.038 | [-0.004, +0.082] | no detectable change |
| hit rate@k | 0.413 | 0.422 | +0.009 | [-0.062, +0.080] | no detectable change |
| path precision (acceptable / path) | 0.153 | 0.154 | +0.001 | [-0.029, +0.029] | no detectable change |
| target coverage (builder) | 0.835 | 0.838 | +0.003 | [-0.031, +0.036] | no detectable change |
| violations (must_not_include, forbidden strings, non-empty off-topic) | 0.004 | 0.004 | +0.000 | [-0.016, +0.016] | no detectable change |
| path length | 3.324 | 3.364 | +0.040 | [-0.192, +0.280] | no detectable change |
| LLM latency per request (s) | 1.579 | 1.576 | -0.003 | [-0.107, +0.065] | no detectable change |
| total latency per request (s) | 6.730 | 6.581 | -0.149 | [-0.343, +0.037] | no detectable change |
| prompt tokens per request | 343.860 | 345.392 | +1.532 | [+0.000, +6.128] | no detectable change |
| completion tokens per request | 143.732 | 144.784 | +1.052 | [-2.844, +5.224] | no detectable change |
