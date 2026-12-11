# Benign Exclusions (LiveCodeBench Audit 2026)

- `29` minor stripped-figure prompt items and `5` minor case-insensitive formatting items are excluded from the critical overlay (`overlay_livecodebench.jsonl`).
- `abc327_b` (listed in upstream `ERRATA.md`) was verified as a **false positive** (problem is valid) and excluded from critical defects.
- `219` LeetCode `-1 day` timezone-offset dates are logged separately from the `9` Codeforces `-1 month` contamination errors.
