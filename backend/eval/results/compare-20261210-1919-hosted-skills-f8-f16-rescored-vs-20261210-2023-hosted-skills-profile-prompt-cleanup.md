# Compare 20261210-1919-hosted-skills-f8-f16-rescored (A) vs 20261210-2023-hosted-skills-profile-prompt-cleanup (B)

| | A | B |
|---|---|---|
| suite | skills | skills |
| provider | hosted | hosted |
| model | UTM | UTM |
| repeats | 5 | 5 |
| cases | 20 | 20 |
| git | d66dded+dirty | 033ba55+dirty |
| cases_sha | 2839bc12508b | 2839bc12508b |
| courses_sha | None | None |

Paired two-level bootstrap over cases and repeats, 2000 samples, 95% interval for B - A. Each case weighs the same.

| metric | A | B | B - A | 95% CI | verdict |
|---|---|---|---|---|---|
| valid reply rate (dict with a list of string skills) | 1.000 | 1.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| off-schema rate (keys beyond the expected shape) | 0.000 | 0.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| skills precision | 0.729 | 0.730 | +0.002 | [-0.027, +0.029] | no detectable change |
| skills recall | 0.833 | 0.840 | +0.007 | [-0.019, +0.033] | no detectable change |
| prerequisite precision (courses) | 0.617 | 0.650 | +0.033 | [+0.000, +0.087] | no detectable change |
| prerequisite recall (courses) | 0.795 | 0.822 | +0.027 | [-0.008, +0.073] | no detectable change |
| skills per reply | 4.990 | 5.030 | +0.040 | [-0.060, +0.140] | no detectable change |
| retries per request | 0.000 | 0.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| LLM latency per request (s) | 0.518 | 0.565 | +0.047 | [+0.023, +0.082] | worse |
| prompt tokens per request | 458.150 | 457.150 | -1.000 | [-1.500, -0.600] | better |
| completion tokens per request | 35.190 | 35.690 | +0.500 | [-0.250, +1.591] | no detectable change |
