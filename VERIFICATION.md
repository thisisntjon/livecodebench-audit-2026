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
