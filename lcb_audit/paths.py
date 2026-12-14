"""Cross-OS portable path resolver for livecodebench-audit-2026 scripts."""
from __future__ import annotations

import os
from pathlib import Path


def audit_root() -> Path:
    """Return the workspace root, honoring optional LCB_AUDIT_ROOT override."""
    override = os.environ.get("LCB_AUDIT_ROOT", "").strip()
    if override:
        return Path(override).expanduser().resolve()
    return Path(__file__).resolve().parent.parent


ROOT = audit_root()
DATA_DIR = ROOT / "data"
WORK_CACHE_DIR = ROOT / "work_cache"
DATASETS_DIR = WORK_CACHE_DIR / "datasets"
CGL_DIR = DATASETS_DIR / "code_generation_lite"
SUBMISSIONS_DIR = WORK_CACHE_DIR / "lcb_submissions"
GH_LEADERBOARD_DIR = WORK_CACHE_DIR / "livecodebench.github.io"
PLATFORM_CONTESTS_DIR = WORK_CACHE_DIR / "platform_contests"
