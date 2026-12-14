# LiveCodeBench Audit (2026) (v1.0.3)

Full-corpus executable audit of `livecodebench/code_generation_lite` (`N = 1,055`), verified directly against LiveCodeBench's `testing_util.py` and `prompts/self_repair.py`. Part of the [Open Empirical Errata Ledger](https://simoneresearch.com/errata/livecodebench/).

## Key Findings
- **Critical invalidating defects:** `47 / 1,055` (`4.45%`) locked in Phase 1 (`errata_rows.jsonl`, `livecodebench_errata.parquet`, `croissant.json`)
- **0%-frontier-solve cohort:** `27 / 53` (`50.9%`) Phase 1 critical defects + `1` minor defect (`3510`) + `1` post-freeze wrong-gold erratum (`arc192_b`, verified via exact 7,714-state minimax; see `DISPUTED.md`) leaving `24 / 53` (`45.28%`) clean hard items
- **Harness & date defects:** `444`-item LeetCode self-repair formatting bug; `9` Codeforces `-1 month` contamination-window date errors; `qid 3026` v4 release-slice leak
- **Upstream correction:** `abc327_b` (listed in upstream `ERRATA.md`) verified by execution as valid (false positive) and excluded
- **Benign exclusions:** `29` minor stripped-figure items and `5` minor case-insensitive formatting items excluded (see `BENIGN_EXCLUSIONS.md`)

## Machine-Readable Artifacts & Companion Library
- **Apache Parquet + MLCommons Croissant 1.1:** `livecodebench_errata.parquet` and `croissant.json` (`errata-row.v1`, `qid 3230` fixed to `leetcode/medium/v1`)
- **Drop-in MIT filter & grader toolkit:** [thisisntjon/benchmark-cve v0.2.0](https://github.com/thisisntjon/benchmark-cve/releases/tag/v0.2.0) (`cve_middleware`, `oracle_grader`, `eval_stats`)

## Scope & Limits
Covers the pinned 1,055-problem `code_generation_lite` slice. Author-run verification; no upstream PR merge is claimed. Every row is open to public dispute via `DISPUTED.md`.

## Verify Locally
```bash
git clone https://github.com/thisisntjon/ssr-verify
PYTHONPATH=ssr-verify/src python -m ssr_verify check .
sha256sum -c SHA256SUMS.txt
```

## License & Citation
Data licensed under **CC-BY-4.0** (`LICENSE`), audit code under **MIT** (`LICENSE-CODE.txt`, upstream notice in `LICENSE-LiveCodeBench.txt`). See `CITATION.cff`, `AI_COLOPHON.md`, and [simoneresearch.com/errata/livecodebench/](https://simoneresearch.com/errata/livecodebench/).

## Reproduction source and coverage

The published module command has its retained source and upstream MIT notice in this repository. Read [VERIFICATION.md](VERIFICATION.md) before running it. Its 16 result cases cover 10 distinct problems and intersect 8 of the 47 published target IDs; the command is not full 47-item reproduction. The separate `ssr-benchmark-cve v0.2.0` library is published at [thisisntjon/benchmark-cve](https://github.com/thisisntjon/benchmark-cve/releases/tag/v0.2.0).
