# Benign Exclusions (LiveCodeBench Audit 2026)

- `29` minor stripped-figure prompt items and `5` minor case-insensitive formatting items are excluded from the critical overlay (`overlay_livecodebench.jsonl`).
- `abc327_b` (listed in upstream `ERRATA.md`) was verified as a **false positive** (`A^A = B` strictly monotonic for `A >= 1`) and excluded from critical defects.
- `219` LeetCode `-1 day` Pacific-Time timezone shifts are logged separately from the `9` Codeforces `-1 month` contamination-window errors and the `3026` v4 release-slice leak.
