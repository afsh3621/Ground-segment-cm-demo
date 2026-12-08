# Power BI dashboard – configuration status

The data is in `powerbi/data/` (written by `python scripts/cm_status.py --out powerbi/data`; the pipeline also
attaches the same files to every release):

| File | One row per | Useful for |
|---|---|---|
| `config_items.csv` | configuration item | CIs per type, baseline vs. actual version |
| `change_requests.csv` | change request | open vs. closed CRs, CR cycle time (`cycle_days`) |
| `baselines.csv` | baseline | release history, CRs per baseline |

## 1. Load the data

1. Power BI Desktop → **Get data → Text/CSV** → `powerbi/data/change_requests.csv` → **Load**.
2. Repeat for `config_items.csv` and `baselines.csv`.
3. Check the column types in **Table view**: `raised`, `decided`, `closed`, `date` = *Date*; `cycle_days`,
   `change_requests` = *Whole number*.

## 2. Measures (Modeling → New measure, on the `change_requests` table)

```DAX
Open CRs = CALCULATE ( COUNTROWS ( change_requests ), change_requests[status] <> "Closed" )
Closed CRs = CALCULATE ( COUNTROWS ( change_requests ), change_requests[status] = "Closed" )
Mean CR cycle time (days) = AVERAGE ( change_requests[cycle_days] )
Version mismatches = CALCULATE ( COUNTROWS ( config_items ),
                       FILTER ( config_items, config_items[baseline_version] <> config_items[actual_version] ) )
```

## 3. Visuals (one page, title "Configuration Status – GS-TMMON")

| Visual | Fields |
|---|---|
| Card | `Open CRs` |
| Card | `Closed CRs` |
| Card | `Mean CR cycle time (days)` |
| Card | `Version mismatches` (should be 0 – the same rule as the configuration audit) |
| Donut chart | Legend `change_requests[status]`, Values count of `cr_id` |
| Clustered bar chart | Y-axis `config_items[type]`, X-axis count of `ci_id` |
| Table | `config_items`: `ci_id`, `name`, `type`, `baseline_version`, `actual_version` |
| Column chart | X-axis `baselines[baseline_id]`, Y-axis `baselines[change_requests]` |
| Table | `change_requests`: `cr_id`, `title`, `status`, `cycle_days`, `implemented_in` |

## 4. Save and publish in the repo

- **File → Save as** `powerbi/cm_dashboard.pbix`.
- **File → Export → Export to PDF**, or a screenshot, as `powerbi/cm_dashboard.png`.
- Commit both. After a new change request or baseline, run the status script again and press **Refresh**.
