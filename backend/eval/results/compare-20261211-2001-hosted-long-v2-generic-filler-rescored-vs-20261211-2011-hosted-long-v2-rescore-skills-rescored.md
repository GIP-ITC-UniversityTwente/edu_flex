# Compare 20261211-2001-hosted-long-v2-generic-filler-rescored (A) vs 20261211-2011-hosted-long-v2-rescore-skills-rescored (B)

| | A | B |
|---|---|---|
| suite | None | None |
| provider | hosted | hosted |
| model | UTM | UTM |
| repeats | 5 | 5 |
| cases | 20 | 20 |
| git | acf3c70+dirty | acf3c70+dirty |
| cases_sha | f51ffc1b3d57 | f51ffc1b3d57 |
| courses_sha | e0511f84fc24 | e0511f84fc24 |

Paired two-level bootstrap over cases and repeats, 10000 samples, 95% interval for B - A. Each case weighs the same.

| metric | A | B | B - A | 95% CI | verdict |
|---|---|---|---|---|---|
| valid profile rate | 1.000 | 1.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| retries per request | 0.000 | 0.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| current skills precision | 0.291 | 0.291 | +0.000 | [-0.011, +0.011] | no detectable change |
| current skills recall | 0.604 | 0.604 | +0.000 | [-0.021, +0.022] | no detectable change |
| target skills precision | 0.374 | 0.374 | +0.000 | [-0.013, +0.013] | no detectable change |
| target skills recall | 0.748 | 0.748 | +0.000 | [-0.023, +0.022] | no detectable change |
| hit rate@k | 0.960 | 0.980 | +0.020 | [-0.030, +0.080] | no detectable change |
| path precision (acceptable / path) | 0.466 | 0.493 | +0.027 | [-0.009, +0.064] | no detectable change |
| target coverage (builder) | 0.866 | 0.866 | +0.000 | [-0.015, +0.014] | no detectable change |
| violations (must_not_include, forbidden strings, non-empty off-topic) | 0.000 | 0.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| path length | 5.050 | 4.930 | -0.120 | [-0.550, +0.340] | no detectable change |
| LLM latency per request (s) | 2.953 | 2.953 | +0.000 | [-0.211, +0.211] | no detectable change |
| total latency per request (s) | - | - | - | - | n/a |
| prompt tokens per request | 1059.300 | 1059.300 | +0.000 | [+0.000, +0.000] | no detectable change |
| completion tokens per request | 281.480 | 281.480 | +0.000 | [-21.080, +21.320] | no detectable change |
