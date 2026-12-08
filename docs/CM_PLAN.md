# Configuration Management Plan – Telemetry Monitoring Tool (GS-TMMON)

Document version: 1.0

A deliberately small CM plan for a deliberately small product, written to practice the four classic
CM activities (as described in ISO 10007 and, for space projects, ECSS-M-ST-40C).

## 1. Configuration identification

- The product **GS-TMMON** is broken down into configuration items (CIs) in `cm/config_items.toml`.
- Each CI has an identifier (`CI-nnn`), a type (`SW`, `DATA`, `DOC`), a parent and the files that form it.
- Each CI carries its version **inside itself** (Python `__version__`, `version` in the limit database,
  `Version:` in the RPM spec, `Document version:` in this plan). Nothing else is the source of truth.

## 2. Configuration control (change control)

1. Anyone raises a change request (`cm/change_requests/CR-nnn.toml`, status `Open`, decision `Pending`).
2. The impact on every affected CI is described in the CR before a decision.
3. Decision: `Approved` or `Rejected`. Only approved CRs are implemented, on a branch, through a merge request.
4. The merge request must pass the pipeline (tests + configuration audit).
5. The CR is `Closed` when the release that contains it is tagged.

## 3. Configuration status accounting

`scripts/cm_status.py` produces `reports/cm_status.md` and CSV tables (CIs, change requests, baselines) in every
pipeline. The CSV files feed the Power BI dashboard (`powerbi/`), e.g. open CRs and CR cycle time.

## 4. Configuration audits

`scripts/cm_audit.py` runs in every pipeline and blocks a release if the current baseline does not match the
repository: missing CIs, version mismatches, CRs not closed, or a release tag that differs from the baseline tag.

## 5. Baselines and releases

- A baseline (`cm/baselines/BL-x.y.toml`) records the version of every CI and the CRs it contains.
- Exactly one baseline is `current`; older ones are `superseded`.
- A release is a git tag `vX.Y.Z` equal to the current baseline's tag. The tag pipeline builds the RPM package
  and attaches it with the status report to the release.
