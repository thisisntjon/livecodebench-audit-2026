# Disputed Row Ledger (LiveCodeBench Full & Stratified Defect Audit 2026)

Every external or internal challenge to a classification in this release is logged below with resolution status (`under_review`, `confirmed`, or `reclassified_benign`).

| Date | Erratum ID | Target ID | Challenger | Status | Resolution Note |
|---|---|---|---|---|---|
| 2026-12-10 | - | `abc327_b` | SSR Audit vs upstream `ERRATA.md` | reclassified_benign | `f(A) = A^A` is strictly increasing on positive integers; answer is unique (`100%` Top-8 pass); excluded from quarantine. |
| 2026-12-12 | `SSR-2026-LCB-POSTFREEZE-arc192_b` | `arc192_b` | HF Discussion `#15` & GH `#172` (verified locally by SSR) | confirmed | Exact zero-approximation minimax over `7,714` states proves `private_test_cases[17]` (`N=10`, 5 odd) has winner `Fennec` while LiveCodeBench expects `Snuke` (`42/43` other tests match). Reclassified out of `clean_qids` (`24/53 = 45.28%` clean hard); tracked outside frozen 47-item Phase 1 denominator. |
