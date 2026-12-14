# LiveCodeBench audit reproduction source candidate

This companion preserves the actual native `lcb_audit` code and makes its published
module command importable. It is separate from `ssr-benchmark-cve v0.2.0`.
The original script produces 16 result cases for 10 distinct problems, covering
only 8/47 frozen published target IDs. See COVERAGE.json. The 47 repeated
command references are not 47 independent reproductions.

Python 3.11+; stdlib only. Run from this directory:

```sh
LCB_AUDIT_ROOT=/path/to/authorized/audit-root LCB_REPRO_OUTPUT=/path/to/new-output python -m lcb_audit.verify_all_repros
```

The owner-supplied root must contain `work_cache/datasets/code_generation_lite/`
with test.jsonl through test6.jsonl from the original pinned audit snapshot.
Input bytes, acquisition revision, and permission must be pinned before replay.
This packet does not redistribute those datasets or assert their license. The
native loader decodes archived Python pickle payloads: use trusted pinned inputs
only. No inputs are downloaded by this command. Output is separate from inputs.
Without inputs the command stops without producing a result. The current delivery
does not rerun the original scientific audit or count saved outcomes as fresh proof.

Native local archive was about 4.5 GB across six files. Full input hashes and
complete 47-row executable coverage remain NOT_VERIFIED, so this is source prep,
not a qualified public full-audit reproduction package.

The grader is a Windows port of upstream testing_util.py at commit 28fef95.
Upstream copied portions retain LICENSE-LiveCodeBench.txt (MIT, LiveCodeBench 2024).
Author code retains LICENSE (MIT); errata rows retain CC-BY-4.0 attribution to
Jonathan Simone / Simone Systems Research, derived from public audit commit
64c008278a0b240130cef49a5fd8195d97b04bfa.

The published data license is reproduced in LICENSE-DATA.txt. Data source: https://github.com/thisisntjon/livecodebench-audit-2026/tree/64c008278a0b240130cef49a5fd8195d97b04bfa. Creative Commons license: https://creativecommons.org/licenses/by/4.0/.

## Dataset-Free Mechanism & Mathematical Theorem Verification (36/47)

A separate, zero-dependency, dataset-free verification module (`lcb_audit/verify_dataset_free_repros.py`) runs offline without redistributing any protected upstream dataset text:

```sh
python -m lcb_audit.verify_dataset_free_repros --out /path/to/separate/dataset-free-repros.json
```

- Covers **36/47** published Critical claims (**+31 newly covered** from the 39 rows absent in `verify_all_repros.py`: 9 `float_no_tolerance`, 20 `multiple_valid_answers`, 2 mathematical-impossibility `wrong_gold_output` proofs [`abc397_d`, `arc189_a`], plus 5 harness/math claims from the original 8).
- Explicitly separates **11/47** claims as `REQUIRES_OWNER_SNAPSHOT` (`1883_B`, `arc188_b`, `3308`, `3363`, `abc333_b`, `arc184_c`, `abc337_e`, `abc350_c`, plus original `3230`, `3344`, `abc355_e`). Partial sub-mechanism checks on `1883_B` and `abc350_c` are excluded from the 36/47 count.
- **Boundary preserved:** Dataset-free mechanism/theorem checks do NOT verify upstream dataset file bytes; full 47-row upstream snapshot replay remains `NOT_VERIFIED` without owner-supplied `code_generation_lite` inputs.
