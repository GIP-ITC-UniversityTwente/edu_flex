# Compare 20261212-2223-hosted-fit-untaught-batched (A) vs 20261212-2227-hosted-fit-v13-subject-rule (B)

| | A | B |
|---|---|---|
| suite | None | None |
| provider | hosted | hosted |
| model | UTM | UTM |
| repeats | 5 | 5 |
| cases | 14 | 14 |
| git | be70f93+dirty | 1d44c8c+dirty |
| cases_sha | cc0b10cca86a | cc0b10cca86a |
| courses_sha | e0511f84fc24 | e0511f84fc24 |

Paired two-level bootstrap over cases and repeats, 10000 samples, 95% interval for B - A. Each case weighs the same.

| metric | A | B | B - A | 95% CI | verdict |
|---|---|---|---|---|---|
| valid profile rate | 1.000 | 1.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| retries per request | 0.000 | 0.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| current skills precision | 0.394 | 0.503 | +0.109 | [+0.030, +0.194] | better |
| current skills recall | 0.700 | 0.671 | -0.029 | [-0.150, +0.079] | no detectable change |
| target skills precision | 0.330 | 0.461 | +0.131 | [+0.060, +0.210] | better |
| target skills recall | 0.767 | 0.864 | +0.098 | [+0.026, +0.183] | better |
| hit rate@k | 0.833 | 0.867 | +0.033 | [-0.067, +0.167] | no detectable change |
| path precision (acceptable / path) | 0.333 | 0.422 | +0.089 | [-0.059, +0.280] | no detectable change |
| target coverage (builder) | 0.400 | 0.404 | +0.004 | [-0.011, +0.021] | no detectable change |
| violations (must_not_include, forbidden strings, non-empty off-topic) | 0.000 | 0.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| path length | 1.643 | 1.243 | -0.400 | [-0.814, -0.057] | lower |
| LLM latency per request (s) | 1.807 | 1.671 | -0.136 | [-0.196, -0.081] | better |
| total latency per request (s) | - | - | - | - | n/a |
| prompt tokens per request | 471.571 | 562.571 | +91.000 | [+91.000, +91.000] | worse |
| completion tokens per request | 168.043 | 154.000 | -14.043 | [-20.243, -8.329] | better |
