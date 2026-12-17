# How did five outreach campaigns use their budgets?

https://github.com/user-attachments/assets/2f4d60dc-9d01-4534-836f-9f1bd80d4f30

**Synthetic data** · January–June 2026 · Five campaigns, four channels and 1,366 exported rows. [Source generator](make_data.py)

Spending stayed within the combined 3,900 AZN budget, yet **Electrical safety at home exceeded its own budget by 57.28 AZN**. The first question for the campaign manager is whether that overrun was approved. Portfolio totals alone would hide it.

![Matplotlib chart comparing spend and lead shares, alongside campaign budget utilization](docs/overview.png)

SMS generated the most leads (331). Push delivered 172 at just 0.34 AZN each, accounting for 1.6% of spend and 18.3% of leads. The simulation uses different unit costs and response rates by channel. Before moving money, measure how many leads become paying customers and check the size of the audience eligible for push.

## Trace the numbers

Each accepted row represents one date, channel and campaign. Normalize channel aliases and parse the two exact date formats before checking the campaign, channel, required metrics, spend and funnel order. Keep the lowest valid load ID per key. An invalid first copy cannot displace a later valid record.

| Check | Result |
|---|---:|
| Accepted rows | 1,296 |
| Duplicate copies | 46 |
| Broken funnel order | 12 |
| Negative spend | 6 |
| Unknown campaign | 6 |
| Total input | 1,366 |

The [reject log](docs/rejects.csv) links every failure to a load ID. See [channel results](docs/by_channel.csv), [campaign budgets](docs/by_campaign_code.csv) and the [reconciliation targets](docs/expected_totals.md). The Python exports use proportions. Oracle's percentage columns multiply them by 100.

## Oracle SQL

[Captured Oracle output](docs/sample_output.md) includes channel costs, campaign KPIs and rejected rows. Oracle 26ai Free and the Python audit agreed on all 70 rejected IDs and reasons. The 1,296 accepted rows produced 939 leads at a total cost of 3,692.61 AZN.

Use a dedicated empty schema on **Oracle 12.2 or newer**. The fixed date masks use `DEFAULT NULL ON CONVERSION ERROR`. Run this script from the project folder in SQL*Plus or SQL Developer's script mode.

```sql
@run_all.sql
@sql/06_edge_cases.sql
@sql/07_totals.sql
```

The script creates the staging and campaign tables, loads the sample, builds the views and runs checks. It does not automatically drop objects. The optional [manual reset](sql/00_drop.sql) **deletes matching objects** and belongs only in an isolated test schema.

- [Cleaning](sql/03_clean.sql) exposes `v_stg_checked`, `v_channel_daily` and `v_rejected`.
- [KPI views](sql/04_kpi.sql) calculate campaign ratios and monthly changes, running spend and channel ranks.
- [Checks](sql/05_checks.sql) cover accepted rows and reconciliation.

## Power BI

Extract the project, open [Outreach.pbip](powerbi/Outreach.pbip) in a current Power BI Desktop version and refresh. The model carries the CSV snapshot, 21 DAX measures and four report pages. The [build and review guide](powerbi/build.md) includes visual checks. The figure above is a Python preview. Desktop rendering and refresh still need verification.

## Run the offline analysis

With Python 3.10+ in the project folder, run

```sh
python -m pip install -r requirements.txt
python dashboard.py
python -m unittest discover -s tests -v
```

`dashboard.py` writes three CSVs and the PNG. [The Python checks](tests/test_pipeline.py) test invalid dates, duplicate priority, funnel errors, zero denominators and totals. [Power BI source checks](tests/test_powerbi.py) verify visual field references and the embedded CSV. No database connection is needed for these checks.
