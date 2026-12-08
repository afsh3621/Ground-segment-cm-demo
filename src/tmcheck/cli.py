"""Command line entry point:  tmcheck <limits.toml> <telemetry.csv>   (exit code 2 if any ALARM)."""
from __future__ import annotations

import argparse
import sys

from . import __version__
from .limits import LimitDatabase, check_samples, read_telemetry


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="tmcheck", description="Check telemetry samples against a limit database.")
    ap.add_argument("limits")
    ap.add_argument("telemetry")
    ap.add_argument("--version", action="version", version=f"tmcheck {__version__}")
    a = ap.parse_args(argv)

    db = LimitDatabase.load(a.limits)
    events = check_samples(db, read_telemetry(a.telemetry))
    print(f"tmcheck {__version__} | limit database {db.version} | {len(events)} event(s)")
    for e in events:
        print(f"{e.time}  {e.mnemonic:<10} {e.value:>10.3f}  {e.status}")
    return 2 if any(e.status == "ALARM" for e in events) else 0


if __name__ == "__main__":
    sys.exit(main())
