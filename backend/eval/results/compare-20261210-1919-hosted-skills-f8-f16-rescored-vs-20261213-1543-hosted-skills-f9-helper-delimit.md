# Compare 20261210-1919-hosted-skills-f8-f16-rescored (A) vs 20261213-1543-hosted-skills-f9-helper-delimit (B)

| | A | B |
|---|---|---|
| suite | skills | skills |
| provider | hosted | hosted |
| model | UTM | UTM |
| repeats | 5 | 5 |
| cases | 20 | 20 |
| git | d66dded+dirty | d3f4f84+dirty |
| cases_sha | 2839bc12508b | 2839bc12508b |
| courses_sha | None | None |

Paired two-level bootstrap over cases and repeats, 10000 samples, 95% interval for B - A. Each case weighs the same.

| metric | A | B | B - A | 95% CI | verdict |
|---|---|---|---|---|---|
| valid reply rate (dict with a list of string skills) | 1.000 | 1.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| off-schema rate (keys beyond the expected shape) | 0.000 | 0.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| skills precision | 0.729 | 0.738 | +0.010 | [-0.017, +0.037] | no detectable change |
| skills recall | 0.833 | 0.853 | +0.020 | [-0.001, +0.046] | no detectable change |
| prerequisite precision (courses) | 0.617 | 0.653 | +0.037 | [-0.003, +0.107] | no detectable change |
| prerequisite recall (courses) | 0.795 | 0.798 | +0.003 | [-0.033, +0.035] | no detectable change |
| skills per reply | 4.990 | 5.000 | +0.010 | [-0.100, +0.120] | no detectable change |
| retries per request | 0.000 | 0.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| LLM latency per request (s) | 0.518 | 0.518 | +0.000 | [-0.038, +0.087] | no detectable change |
| prompt tokens per request | 458.150 | 534.150 | +76.000 | [+75.200, +76.800] | worse |
| completion tokens per request | 35.190 | 35.100 | -0.090 | [-0.640, +0.480] | no detectable change |
