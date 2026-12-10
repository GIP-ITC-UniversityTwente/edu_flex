# Skill-suggestion eval run 20261210-1919-hosted-skills-f8-f16-rescored

| setting | value |
|---|---|
| suite | skills |
| provider | hosted |
| model | UTM |
| repeats | 5 |
| cases | 20 |
| cases_sha | 2839bc12508b |
| git | d66dded+dirty |
| skill_match_threshold | 0.7 |
| rescored_from | 20261210-1919-hosted-skills-f8-f16 |

## Summary (mean over cases per repeat; then mean, stdev, min-max over repeats)

| metric | mean | stdev | min | max |
|---|---|---|---|---|
| valid reply rate (dict with a list of string skills) | 1.00 | 0.00 | 1.00 | 1.00 |
| off-schema rate (keys beyond the expected shape) | 0.00 | 0.00 | 0.00 | 0.00 |
| skills precision | 0.73 | 0.01 | 0.71 | 0.74 |
| skills recall | 0.83 | 0.01 | 0.82 | 0.85 |
| prerequisite precision (courses) | 0.62 | 0.02 | 0.58 | 0.65 |
| prerequisite recall (courses) | 0.80 | 0.03 | 0.77 | 0.83 |
| skills per reply | 4.99 | 0.05 | 4.95 | 5.05 |
| retries per request | 0.00 | 0.00 | 0.00 | 0.00 |
| LLM latency per request (s) | 0.52 | 0.02 | 0.50 | 0.56 |
| prompt tokens per request | 458.15 | 0.00 | 458.15 | 458.15 |
| completion tokens per request | 35.19 | 0.46 | 34.60 | 35.70 |

## Per case (mean over repeats)

| case | kind | valid | off-schema | skills P/R | prereq P/R | n skills |
|---|---|---|---|---|---|---|
| skill-c01 | course | 1.00 | 0.00 | 0.60/0.60 | 1.00/1.00 | 5.00 |
| skill-c02 | course | 1.00 | 0.00 | 0.71/0.95 | 1.00/0.67 | 5.40 |
| skill-c03 | course | 1.00 | 0.00 | 0.70/0.84 | 0.67/0.50 | 6.00 |
| skill-c04 | course | 1.00 | 0.00 | 0.72/1.00 | 1.00/0.93 | 5.00 |
| skill-c05 | course | 1.00 | 0.00 | 0.60/0.75 | 0.50/1.00 | 5.00 |
| skill-c06 | course | 1.00 | 0.00 | 1.00/1.00 | 0.00/1.00 | 5.00 |
| skill-c07 | course | 1.00 | 0.00 | 0.80/1.00 | 0.60/0.45 | 5.00 |
| skill-c08 | course | 1.00 | 0.00 | 0.52/0.87 | 1.00/1.00 | 5.00 |
| skill-c09 | course | 1.00 | 0.00 | 0.60/0.75 | 0.00/1.00 | 5.00 |
| skill-c10 | course | 1.00 | 0.00 | 0.58/0.75 | 0.40/0.40 | 5.20 |
| skill-p01 | profile | 1.00 | 0.00 | 1.00/0.83 | -/- | 5.00 |
| skill-p02 | profile | 1.00 | 0.00 | 0.67/0.80 | -/- | 6.00 |
| skill-p03 | profile | 1.00 | 0.00 | 0.75/0.60 | -/- | 4.00 |
| skill-p04 | profile | 1.00 | 0.00 | 0.80/1.00 | -/- | 5.00 |
| skill-p05 | profile | 1.00 | 0.00 | 0.76/0.76 | -/- | 5.00 |
| skill-p06 | profile | 1.00 | 0.00 | 0.80/0.80 | -/- | 5.00 |
| skill-p07 | profile | 1.00 | 0.00 | 0.84/1.00 | -/- | 4.80 |
| skill-p08 | profile | 1.00 | 0.00 | 0.84/1.00 | -/- | 5.00 |
| skill-p09 | profile | 1.00 | 0.00 | 0.69/0.75 | -/- | 4.40 |
| skill-p10 | profile | 1.00 | 0.00 | 0.60/0.60 | -/- | 4.00 |
