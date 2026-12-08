"""Configuration status accounting: writes a Markdown status report and CSV tables to reports/.
The CSV files are the data source for the Power BI dashboard (see powerbi/README.md)."""
from __future__ import annotations

import argparse
import csv
from datetime import date
from pathlib import Path

from cmlib import ROOT, actual_version, baselines, change_requests, current_baseline, register

OUT = ROOT / "reports"   # overridden by --out


def _days(a: str, b: str) -> str:
    return str((date.fromisoformat(b) - date.fromisoformat(a)).days) if a and b else ""


def write_csv(name: str, header: list[str], rows: list[list]) -> None:
    with open(OUT / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def main() -> None:
    global OUT
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", default=str(ROOT / "reports"), help="output folder (powerbi/data for the dashboard)")
    OUT = Path(ap.parse_args().out)
    OUT.mkdir(parents=True, exist_ok=True)
    reg = register()
    bl = current_baseline()
    items = reg["item"]
    crs = change_requests()

    ci_rows = [[i["id"], i["name"], i["type"], i["parent"], bl["items"].get(i["id"], ""), actual_version(i)] for i in items]
    write_csv("config_items.csv", ["ci_id", "name", "type", "parent", "baseline_version", "actual_version"], ci_rows)

    cr_rows = [[c["id"], c["title"], c["status"], c["decision"], c["raised"], c["decided"], c["closed"],
                _days(c["raised"], c["closed"]), c["implemented_in"], ";".join(c["affected_items"])] for c in crs]
    write_csv("change_requests.csv", ["cr_id", "title", "status", "decision", "raised", "decided", "closed",
                                      "cycle_days", "implemented_in", "affected_items"], cr_rows)

    bl_rows = [[b["baseline"]["id"], b["baseline"]["tag"], b["baseline"]["date"], b["baseline"]["status"],
                len(b["baseline"]["change_requests"])] for b in baselines()]
    write_csv("baselines.csv", ["baseline_id", "tag", "date", "status", "change_requests"], bl_rows)

    lines = [f"# Configuration Status Report – {reg['product']['name']} ({reg['product']['id']})", "",
             f"Current baseline: **{bl['baseline']['id']}** (tag `{bl['baseline']['tag']}`, {bl['baseline']['date']})", "",
             "## Configuration items", "", "| CI | Name | Type | Baseline | Actual |", "|---|---|---|---|---|"]
    lines += [f"| {r[0]} | {r[1]} | {r[2]} | {r[4]} | {r[5]} |" for r in ci_rows]
    lines += ["", "## Change requests", "", "| CR | Title | Status | Cycle (days) | Implemented in |",
              "|---|---|---|---|---|"]
    lines += [f"| {r[0]} | {r[1]} | {r[2]} | {r[7] or '-'} | {r[8] or '-'} |" for r in cr_rows]
    open_crs = sum(1 for c in crs if c["status"] != "Closed")
    lines += ["", f"Open change requests: {open_crs} of {len(crs)}", ""]
    (OUT / "cm_status.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
