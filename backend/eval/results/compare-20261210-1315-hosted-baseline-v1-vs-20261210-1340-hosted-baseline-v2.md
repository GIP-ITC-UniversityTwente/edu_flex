# Compare 20261210-1315-hosted-baseline-v1 (A) vs 20261210-1340-hosted-baseline-v2 (B)

| | A | B |
|---|---|---|
| provider | hosted | hosted |
| model | UTM | UTM |
| repeats | 3 | 5 |
| cases | 10 | 10 |
| git | 3d07814+dirty | 3d07814+dirty |
| cases_sha | dfd76c6c62fd | dfd76c6c62fd |
| courses_sha | f8f652f7d292 | f8f652f7d292 |

Paired two-level bootstrap over cases and repeats, 10000 samples, 95% interval for B - A. Each case weighs the same.

| metric | A | B | B - A | 95% CI | verdict |
|---|---|---|---|---|---|
| valid profile rate | 1.000 | 1.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| retries per request | 0.000 | 0.020 | +0.020 | [+0.000, +0.080] | no detectable change |
| current skills precision | 0.873 | 0.915 | +0.042 | [-0.038, +0.136] | no detectable change |
| current skills recall | 0.925 | 0.915 | -0.010 | [-0.068, +0.050] | no detectable change |
| target skills precision | 0.435 | 0.482 | +0.047 | [-0.017, +0.118] | no detectable change |
| target skills recall | 0.649 | 0.693 | +0.044 | [-0.007, +0.107] | no detectable change |
| hit rate@k | 0.259 | 0.378 | +0.119 | [+0.000, +0.311] | no detectable change |
| path precision (acceptable / path) | 0.108 | 0.133 | +0.025 | [-0.009, +0.065] | no detectable change |
| target coverage (builder) | 0.839 | 0.881 | +0.042 | [-0.021, +0.117] | no detectable change |
| violations (must_not_include, forbidden strings, non-empty off-topic) | 0.000 | 0.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| path length | 3.867 | 3.520 | -0.347 | [-0.967, +0.207] | no detectable change |
| LLM latency per request (s) | 1.529 | 1.931 | +0.401 | [-0.066, +1.654] | no detectable change |
| total latency per request (s) | 13.145 | 7.658 | -5.487 | [-6.952, -3.486] | better |
| prompt tokens per request | 344.500 | 344.500 | +0.000 | [+0.000, +0.000] | no detectable change |
| completion tokens per request | 143.533 | 142.060 | -1.473 | [-9.154, +6.581] | no detectable change |
