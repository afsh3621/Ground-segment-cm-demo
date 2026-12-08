"""Configuration audit, run in every pipeline.

Checks that the current baseline describes what is really in the repository ("as built" = "as recorded"):
  1. every configuration item in the register exists on disk;
  2. every CI version recorded in the current baseline equals the version inside the item;
  3. every change request in the baseline is closed and implemented in that baseline's tag;
  4. change requests only refer to registered CIs;
  5. on a release tag, the tag equals the current baseline's tag.
Exit code 1 if any check fails.
"""
from __future__ import annotations

import os
import sys

from cmlib import ROOT, actual_version, change_requests, current_baseline, register


def audit() -> list[str]:
    problems = []
    items = {i["id"]: i for i in register()["item"]}
    bl = current_baseline()
    tag = bl["baseline"]["tag"]

    for ci in items.values():
        for p in ci["paths"]:
            if not (ROOT / p).exists():
                problems.append(f"{ci['id']}: path {p} does not exist")

    for ci_id, recorded in bl["items"].items():
        if ci_id not in items:
            problems.append(f"{bl['baseline']['id']}: {ci_id} is not in the CI register")
            continue
        real = actual_version(items[ci_id])
        if real != recorded:
            problems.append(f"{ci_id}: baseline {bl['baseline']['id']} records {recorded}, item says {real}")
    for ci_id in items:
        if ci_id not in bl["items"]:
            problems.append(f"{ci_id}: missing from baseline {bl['baseline']['id']}")

    crs = {c["id"]: c for c in change_requests()}
    for cr_id in bl["baseline"]["change_requests"]:
        cr = crs.get(cr_id)
        if cr is None:
            problems.append(f"{cr_id}: listed in baseline but no record found")
        elif cr["status"] != "Closed" or cr["implemented_in"] != tag:
            problems.append(f"{cr_id}: must be Closed and implemented in {tag} (is {cr['status']}, {cr['implemented_in'] or '-'})")
    for cr in crs.values():
        for ci_id in cr["affected_items"]:
            if ci_id not in items:
                problems.append(f"{cr['id']}: affects unknown item {ci_id}")

    release_tag = os.environ.get("CI_COMMIT_TAG") or (
        os.environ.get("GITHUB_REF_NAME") if os.environ.get("GITHUB_REF_TYPE") == "tag" else None)
    if release_tag and release_tag != tag:
        problems.append(f"release tag {release_tag} does not match current baseline tag {tag}")
    return problems


if __name__ == "__main__":
    found = audit()
    bl = current_baseline()["baseline"]
    print(f"Configuration audit of baseline {bl['id']} ({bl['tag']}): "
          f"{'PASSED' if not found else f'FAILED with {len(found)} finding(s)'}")
    for p in found:
        print("  -", p)
    sys.exit(1 if found else 0)
