# Outreach report

**Synthetic data** from January through June 2026.

## Open the project

1. Extract the entire ZIP to a short local path. Open [Outreach.pbip](Outreach.pbip) with an up-to-date Power BI Desktop version supporting PBIP and enhanced PBIR. Enable the relevant preview features under Options if necessary, then restart Desktop.
2. Refresh the model. The report's semantic model includes a compressed snapshot of the CSV. It needs no Oracle connection or machine-specific folder. If offered, approve only the known local data queries after reviewing the source.
3. Use the checks below. Save a PBIX copy and capture screenshots from Desktop after validating the results.

The project includes four editable report pages. Its report files passed JSON schema checks, and the Microsoft Tabular Object Model loaded the model definition. These checks cannot establish whether Desktop successfully executes the queries or how the report renders.

To update the snapshot, edit the CSV, [Power Query](queries.pq) or [DAX source](measures.dax) and run `python build_model.py` from the project root with Desktop closed. The command overwrites `Outreach.SemanticModel/model.bim`. Preserve any manual model edits first. Python and Oracle checks target the original dataset.

## Optional manual file-based build

Use these steps in a blank report only if a direct link to the CSV is preferable to the embedded snapshot.

1. In Power Query, create a text parameter named `DataFolder` with the path to the extracted `data` directory. Include the final backslash, e.g. `C:\Projects\outreach-kpi-mart\data\`.
2. Create four blank queries in the order given in [queries.pq](queries.pq). Name each query after its comment and paste that section's `let … in …` block into Advanced Editor. Disable load for `CheckedLoads`.
3. Apply changes. Keep `RejectedLoads` disconnected so that campaign filters cannot hide unknown campaign codes on the audit page.
4. Create the following calculated table. Mark `Date` as its date column.

```dax
Calendar =
ADDCOLUMNS (
    CALENDAR ( DATE ( 2026, 1, 1 ), DATE ( 2026, 12, 31 ) ),
    "Month", FORMAT ( [Date], "yyyy-MM" )
)
```

5. Define single-direction, one-to-many relationships from `Calendar[Date]` to `ChannelDaily[report_date]` and from `Campaign[campaign_code]` to `ChannelDaily[campaign_code]`. Disable any other automatically detected relationships.
6. In `ChannelDaily`, add each line in [measures.dax](measures.dax) as its own measure. Use percentage formats for rates, shares, Budget Used and Leads MoM. Use two decimals for AZN amounts.

## Report pages

| Page | Visuals | Cross-check on the shipped data |
|---|---|---|
| Channel mix | Cards for Sent, Leads, Spend, Cost per Lead. Clustered bars for Spend Share and Lead Share by channel. | Push accounts for 1.6% of spend and 18.3% of leads. |
| Campaigns | Campaign name, Budget, Spend, Budget Used and Remaining Budget. Highlight negative remaining amounts. | Electrical safety at home is 57.28 AZN above its 1,000 AZN budget. |
| Monthly movement | Matrix by channel and Calendar month showing Leads, Leads Change, Leads MoM and Spend Running. | SMS moves from 43 to 57 leads in February. The absolute change is 14. |
| Data quality | Count of load IDs by rejection reason from RejectedLoads. | 46 duplicates, 12 broken funnels, six negative costs, six unknown campaigns. |

Budget compares selected spend against the full authorized budget for the selected campaigns. Keep the Campaigns page free of channel and date filters when reviewing whole-campaign overruns. Share measures remove only the channel filter. The time measures use contiguous calendar months. Oracle's `LAG` compares adjacent observed rows, so missing months could lead to a different result. Each channel is present in all six months in this export.
