# Ground Segment CM Demo

A small, complete practice project for **software configuration management** of a ground-segment tool:
configuration items, change requests, baselines, configuration audits and status accounting, with a
**GitLab CI** pipeline (mirrored in GitHub Actions) that tests the software, audits the configuration,
builds an **RPM package** and releases it, and CSV status data for a **Power BI** dashboard.

I built it to get hands-on with GitLab CI, RPM packaging and Power BI alongside the release, baseline and
CI/CD work I do as a verification engineer.

## What is in it

| Path | Purpose |
|---|---|
| `src/tmcheck/` | The software CI: a telemetry limit checker (nominal / warning / alarm / unknown) |
| `data/limits.toml` | The data CI: a versioned parameter limit database |
| `packaging/tmcheck.spec` | The RPM spec (noarch Python package, installs `/usr/bin/tmcheck`) |
| `cm/config_items.toml` | CI register (product breakdown) |
| `cm/baselines/` | Baselines BL-1.0 (superseded) and BL-1.1 (current) |
| `cm/change_requests/` | CR-001 and CR-002 (closed, in BL-1.1), CR-003 (open) |
| `scripts/cm_audit.py` | Configuration audit, blocks the pipeline on any mismatch |
| `scripts/cm_status.py` | Status accounting: Markdown report + CSV for Power BI |
| `docs/CM_PLAN.md` | The CM plan these files follow |
| `.gitlab-ci.yml` / `.github/workflows/ci.yml` | test → audit → RPM → release |
| `powerbi/` | Dashboard guide and its data (`powerbi/data/`) |

## Run it locally

```bash
pip install pytest
pytest                                        # unit tests
python scripts/cm_audit.py                    # configuration audit
python scripts/cm_status.py                   # writes reports/ (--out powerbi/data for the dashboard)
PYTHONPATH=src python -m tmcheck.cli data/limits.toml data/telemetry_sample.csv
```

## The change workflow, by example

CR-001 added a parameter to the limit database (CI-002 1.0 → 2.0) and CR-002 changed the software
(CI-001 1.0.0 → 1.1.0). Both were approved, implemented, recorded in baseline BL-1.1 and released as tag
`v1.1.0`. CR-003 is still open. Try it: bump the version in `data/limits.toml` without updating the baseline
and the audit fails.

## Licence

MIT
