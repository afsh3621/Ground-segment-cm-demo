"""Shared helpers for the CM scripts: read the CI register, baselines and change requests, and read each
CI's real version from the item itself."""
from __future__ import annotations

import re
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CM = ROOT / "cm"


def _toml(path: Path) -> dict:
    with open(path, "rb") as f:
        return tomllib.load(f)


def register() -> dict:
    return _toml(CM / "config_items.toml")


def baselines() -> list[dict]:
    return sorted((_toml(p) for p in (CM / "baselines").glob("BL-*.toml")), key=lambda b: b["baseline"]["date"])


def current_baseline() -> dict:
    current = [b for b in baselines() if b["baseline"]["status"] == "current"]
    if len(current) != 1:
        raise SystemExit(f"expected exactly one current baseline, found {len(current)}")
    return current[0]


def change_requests() -> list[dict]:
    return [_toml(p) for p in sorted((CM / "change_requests").glob("CR-*.toml"))]


def actual_version(item: dict) -> str:
    """Read the version from the configuration item itself."""
    src = ROOT / item["version_source"]
    text = src.read_text(encoding="utf-8")
    patterns = {
        ".py": r'__version__\s*=\s*"([^"]+)"',
        ".toml": r'^\s*version\s*=\s*"([^"]+)"',
        ".spec": r"^Version:\s*(\S+)",
        ".md": r"^Document version:\s*(\S+)",
    }
    m = re.search(patterns[src.suffix], text, re.M)
    if not m:
        raise ValueError(f"{item['id']}: no version found in {item['version_source']}")
    return m.group(1)
