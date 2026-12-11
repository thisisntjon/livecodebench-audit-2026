# AI Engineering Colophon (LiveCodeBench Audit 2026)

- **Deterministic Verification:** All 47 critical invalidating defects and 16 executable harness reproductions were verified directly by running Python code against LiveCodeBench's actual `testing_util.py` and `prompts/self_repair.py`.
- **AI Assistance:** AI assisted with corpus indexing, candidate triage, and pytest reproduction harnesses.
- **Human Sign-Off:** Every critical defect and upstream `ERRATA.md` false-positive (`abc327_b`) was verified against executable repro scripts.
