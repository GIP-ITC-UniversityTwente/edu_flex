# Compare 20261212-2230-hosted-v13-subject-rule (A) vs 20261212-2306-hosted-subject-rule-keep (B)

| | A | B |
|---|---|---|
| suite | None | None |
| provider | hosted | hosted |
| model | UTM | UTM |
| repeats | 5 | 5 |
| cases | 50 | 50 |
| git | 1d44c8c+dirty | 1d44c8c+dirty |
| cases_sha | 2fb85cabd64c | 2fb85cabd64c |
| courses_sha | e0511f84fc24 | e0511f84fc24 |

Paired two-level bootstrap over cases and repeats, 10000 samples, 95% interval for B - A. Each case weighs the same.

| metric | A | B | B - A | 95% CI | verdict |
|---|---|---|---|---|---|
| valid profile rate | 1.000 | 1.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| retries per request | 0.000 | 0.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| current skills precision | 0.822 | 0.822 | +0.000 | [-0.016, +0.016] | no detectable change |
| current skills recall | 0.884 | 0.884 | +0.000 | [-0.018, +0.018] | no detectable change |
| target skills precision | 0.563 | 0.563 | +0.000 | [-0.019, +0.019] | no detectable change |
| target skills recall | 0.638 | 0.638 | +0.000 | [-0.018, +0.019] | no detectable change |
| hit rate@k | 0.822 | 0.862 | +0.040 | [-0.004, +0.102] | no detectable change |
| path precision (acceptable / path) | 0.462 | 0.469 | +0.007 | [-0.021, +0.038] | no detectable change |
| target coverage (builder) | 0.886 | 0.886 | +0.000 | [-0.008, +0.008] | no detectable change |
| violations (must_not_include, forbidden strings, non-empty off-topic) | 0.000 | 0.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| path length | 2.488 | 2.620 | +0.132 | [+0.004, +0.276] | higher |
| LLM latency per request (s) | 1.528 | 1.528 | +0.000 | [-0.012, +0.012] | no detectable change |
| total latency per request (s) | - | - | - | - | n/a |
| prompt tokens per request | 569.860 | 569.860 | +0.000 | [+0.000, +0.000] | no detectable change |
| completion tokens per request | 140.316 | 140.316 | +0.000 | [-1.084, +1.084] | no detectable change |
