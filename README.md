# LiveCodeBench Audit (2026) — Candidate v1.0.1

Full-corpus executable audit of `livecodebench/code_generation_lite` (`N = 1,055`), verified directly against LiveCodeBench's `testing_util.py` and `prompts/self_repair.py`. Part of the [Open Empirical Errata Ledger](https://simoneresearch.com/errata/livecodebench/).

## Key Findings
- **Critical invalidating defects:** `47 / 1,055` (`4.45%`)
- **0%-frontier-solve cohort:** `27 / 53` (`50.9%`) critical invalidating defects
- **Harness & date defects:** `444`-item LeetCode self-repair formatting bug; `9` Codeforces `-1 month` contamination-window date errors
- **Upstream correction:** `abc327_b` (listed in upstream `ERRATA.md`) verified by execution as valid (false positive) and excluded
- **Benign exclusions:** `29` minor stripped-figure items and `5` minor case-insensitive formatting items excluded (see `BENIGN_EXCLUSIONS.md`)

## Scope & Limits
Covers the pinned 1,055-problem `code_generation_lite` slice. Author-run verification; no upstream PR merge is claimed. Every row is open to public dispute via `DISPUTED.md`.

## Verify Locally
```bash
git clone https://github.com/thisisntjon/ssr-verify
PYTHONPATH=ssr-verify/src python -m ssr_verify check .
sha256sum -c SHA256SUMS.txt
```

## License & Citation
Licensed under **CC-BY-4.0**. See `CITATION.cff`, `AI_COLOPHON.md`, and [simoneresearch.com/errata/livecodebench/](https://simoneresearch.com/errata/livecodebench/).

## Reproduction source and coverage

The published module command now has its retained source and upstream MIT notice in this repository. Read [VERIFICATION.md](VERIFICATION.md) before running it. Its 16 result cases cover 10 distinct problems and intersect only 8 of the 47 published target IDs; the command is not full 47-item reproduction. The public rows and overlay are unchanged. The separate ssr-benchmark-cve v0.2.0 library is a different package and release destination.

## Reproduction source and coverage

The published module command now has its retained source and upstream MIT notice in this repository. Read [VERIFICATION.md](VERIFICATION.md) before running it. Its 16 result cases cover 10 distinct problems and intersect only 8 of the 47 published target IDs; the command is not full 47-item reproduction. The public rows and overlay are unchanged. The separate ssr-benchmark-cve v0.2.0 library is a different package and release destination.
