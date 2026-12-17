# Campaign results in Oracle

Synthetic dataset. Captured with SQL*Plus on Oracle AI Database 26ai Free (23.26.4.0.0). Run `@run_all.sql` in a new, empty demo schema before reproducing the queries.

## Channel totals

| CHANNEL | SENT | DELIVERED | LEADS | SPEND_AZN | CPL_AZN |
| --- | --- | --- | --- | --- | --- |
| EMAIL | 64760 | 60167 | 207 | 520.57 | 2.51 |
| PUSH | 29263 | 26644 | 172 | 58.38 | .34 |
| SMS | 40942 | 39686 | 331 | 1636.57 | 4.94 |
| SOCIAL | 246374 | 246374 | 229 | 1477.09 | 6.45 |

## Campaign KPIs

| CAMPAIGN_CODE | CAMPAIGN_NAME | SENT | LEADS | DELIVERY_PCT | OPEN_PCT | CLICK_PCT | LEAD_PCT | COST_PER_LEAD_AZN | BUDGET_USED_PCT |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| COOL_SMART | Summer cooling advice | 50510 | 141 | 97.79 | 44.44 | 4.92 | 13.07 | 3.51 | 82.4 |
| AUTOPAY | Automatic payment sign-up | 107529 | 268 | 97.8 | 43.93 | 5.19 | 11.18 | 3.85 | 93.8 |
| SAVE_WINTER | Winter energy saving tips | 43971 | 108 | 97.65 | 43.96 | 5.47 | 10.47 | 3.94 | 94.6 |
| METER_APP | Meter readings in the app | 70711 | 167 | 97.78 | 43.88 | 5.24 | 10.51 | 4.09 | 91.1 |
| SAFETY_HOME | Electrical safety at home | 108618 | 255 | 97.81 | 44.19 | 5.03 | 10.8 | 4.15 | 105.7 |

## Daily rows by outcome

| OUTCOME | ROWS_COUNT |
| --- | --- |
| ACCEPTED | 1296 |
| DUPLICATE | 46 |
| BAD_FUNNEL | 12 |
| NEGATIVE_SPEND | 6 |
| UNKNOWN_CAMPAIGN | 6 |

## How to reproduce

Run [the channel totals](../sql/07_totals.sql) after the main script. For the other tables, use the campaign query in the main script and count records grouped by reject_reason in v_stg_checked. NULL means accepted. SQL*Plus can omit the leading zero on decimals. All five [data checks](../sql/05_checks.sql) returned zero violations. The [four additional checks](../sql/06_edge_cases.sql) passed, including an invalid calendar date and an invalid first copy before a valid replacement. These inserts are rolled back.
