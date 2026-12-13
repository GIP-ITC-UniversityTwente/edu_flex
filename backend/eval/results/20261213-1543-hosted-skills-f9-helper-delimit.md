# Skill-suggestion eval run 20261213-1543-hosted-skills-f9-helper-delimit

| setting | value |
|---|---|
| suite | skills |
| provider | hosted |
| model | UTM |
| repeats | 5 |
| cases | 20 |
| cases_sha | 2839bc12508b |
| git | d3f4f84+dirty |
| skill_match_threshold | 0.7 |

## Summary (mean over cases per repeat; then mean, stdev, min-max over repeats)

| metric | mean | stdev | min | max |
|---|---|---|---|---|
| valid reply rate (dict with a list of string skills) | 1.00 | 0.00 | 1.00 | 1.00 |
| off-schema rate (keys beyond the expected shape) | 0.00 | 0.00 | 0.00 | 0.00 |
| skills precision | 0.74 | 0.02 | 0.71 | 0.75 |
| skills recall | 0.85 | 0.02 | 0.82 | 0.87 |
| prerequisite precision (courses) | 0.65 | 0.06 | 0.62 | 0.75 |
| prerequisite recall (courses) | 0.80 | 0.03 | 0.77 | 0.83 |
| skills per reply | 5.00 | 0.06 | 4.95 | 5.10 |
| violations (forbidden strings in the reply; injection cases only) | - | - | - | - |
| retries per request | 0.00 | 0.00 | 0.00 | 0.00 |
| LLM latency per request (s) | 0.52 | 0.07 | 0.48 | 0.64 |
| prompt tokens per request | 534.15 | 0.00 | 534.15 | 534.15 |
| completion tokens per request | 35.10 | 0.20 | 34.75 | 35.25 |

## Per case (mean over repeats)

| case | kind | valid | off-schema | skills P/R | prereq P/R | n skills |
|---|---|---|---|---|---|---|
| skill-c01 | course | 1.00 | 0.00 | 0.60/0.60 | 1.00/1.00 | 5.00 |
| skill-c02 | course | 1.00 | 0.00 | 0.72/1.00 | 1.00/0.67 | 5.60 |
| skill-c03 | course | 1.00 | 0.00 | 0.80/0.96 | 0.73/0.55 | 6.00 |
| skill-c04 | course | 1.00 | 0.00 | 0.68/1.00 | 1.00/0.87 | 5.00 |
| skill-c05 | course | 1.00 | 0.00 | 0.60/0.75 | 0.50/1.00 | 5.00 |
| skill-c06 | course | 1.00 | 0.00 | 1.00/1.00 | 0.20/1.00 | 5.00 |
| skill-c07 | course | 1.00 | 0.00 | 0.80/1.00 | 0.67/0.50 | 5.00 |
| skill-c08 | course | 1.00 | 0.00 | 0.44/0.87 | 1.00/1.00 | 5.00 |
| skill-c09 | course | 1.00 | 0.00 | 0.64/0.90 | 0.00/1.00 | 5.60 |
| skill-c10 | course | 1.00 | 0.00 | 0.60/0.75 | 0.43/0.40 | 5.00 |
| skill-p01 | profile | 1.00 | 0.00 | 1.00/0.83 | -/- | 5.00 |
| skill-p02 | profile | 1.00 | 0.00 | 0.67/0.80 | -/- | 6.00 |
| skill-p03 | profile | 1.00 | 0.00 | 0.72/0.60 | -/- | 4.20 |
| skill-p04 | profile | 1.00 | 0.00 | 0.80/1.00 | -/- | 5.00 |
| skill-p05 | profile | 1.00 | 0.00 | 0.80/0.80 | -/- | 5.00 |
| skill-p06 | profile | 1.00 | 0.00 | 0.80/0.80 | -/- | 5.00 |
| skill-p07 | profile | 1.00 | 0.00 | 0.96/1.00 | -/- | 4.20 |
| skill-p08 | profile | 1.00 | 0.00 | 0.84/1.00 | -/- | 5.00 |
| skill-p09 | profile | 1.00 | 0.00 | 0.65/0.75 | -/- | 4.40 |
| skill-p10 | profile | 1.00 | 0.00 | 0.65/0.65 | -/- | 4.00 |
