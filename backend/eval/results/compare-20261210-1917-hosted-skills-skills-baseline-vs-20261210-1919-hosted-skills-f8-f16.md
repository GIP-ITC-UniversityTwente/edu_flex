# Compare 20261210-1917-hosted-skills-skills-baseline (A) vs 20261210-1919-hosted-skills-f8-f16 (B)

| | A | B |
|---|---|---|
| suite | skills | skills |
| provider | hosted | hosted |
| model | UTM | UTM |
| repeats | 5 | 5 |
| cases | 20 | 20 |
| git | d66dded+dirty | d66dded+dirty |
| cases_sha | 54e27edd01f8 | 54e27edd01f8 |
| courses_sha | None | None |

Paired two-level bootstrap over cases and repeats, 2000 samples, 95% interval for B - A. Each case weighs the same.

| metric | A | B | B - A | 95% CI | verdict |
|---|---|---|---|---|---|
| valid reply rate (dict with a list of string skills) | 1.000 | 1.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| off-schema rate (keys beyond the expected shape) | 0.500 | 0.000 | -0.500 | [-0.750, -0.300] | better |
| skills precision | 0.702 | 0.729 | +0.027 | [-0.008, +0.064] | no detectable change |
| skills recall | 0.820 | 0.833 | +0.012 | [-0.027, +0.055] | no detectable change |
| prerequisite precision (courses) | 0.600 | 0.530 | -0.070 | [-0.153, -0.007] | worse |
| prerequisite recall (courses) | 0.807 | 0.773 | -0.033 | [-0.080, +0.000] | no detectable change |
| skills per reply | 5.050 | 4.990 | -0.060 | [-0.240, +0.100] | no detectable change |
| retries per request | 0.000 | 0.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| LLM latency per request (s) | 0.604 | 0.518 | -0.086 | [-0.121, -0.052] | better |
| prompt tokens per request | 548.900 | 458.150 | -90.750 | [-136.250, -54.150] | better |
| completion tokens per request | 41.530 | 35.190 | -6.340 | [-9.541, -3.110] | better |
