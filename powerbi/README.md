# Power BI dashboard – configuration status

The pipeline writes three CSV tables to `reports/` (run `python scripts/cm_status.py` locally to get them too):

| File | One row per | Useful for |
|---|---|---|
| `config_items.csv` | configuration item | CIs per type, baseline vs. actual version |
| `change_requests.csv` | change request | open vs. closed CRs, CR cycle time (`cycle_days`) |
| `baselines.csv` | baseline | release history, CRs per baseline |

## Build the dashboard (Power BI Desktop, free, Windows)

1. **Get data → Text/CSV** and load all three files from `reports/`.
2. In **Model view**, nothing needs to be related for the first version.
3. Visuals on one page:
   - **Card**: count of `cr_id` filtered to `status` ≠ Closed → "Open change requests".
   - **Card**: average of `cycle_days` → "Mean CR cycle time (days)".
   - **Clustered bar**: `type` vs. count of `ci_id` → "Configuration items by type".
   - **Table**: `ci_id`, `name`, `baseline_version`, `actual_version` with conditional formatting when they differ.
   - **Line or column chart**: `baselines.csv` `date` vs. `change_requests` → "CRs per baseline".
4. Save as `powerbi/cm_dashboard.pbix`, export a screenshot to `powerbi/cm_dashboard.png` and commit both.

After a new change request or baseline, run the status script again and press **Refresh** in Power BI.
