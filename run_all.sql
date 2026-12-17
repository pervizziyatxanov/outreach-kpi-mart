WHENEVER SQLERROR EXIT SQL.SQLCODE ROLLBACK
WHENEVER OSERROR EXIT FAILURE ROLLBACK
SET FEEDBACK 6
ALTER SESSION SET NLS_DATE_FORMAT='YYYY-MM-DD HH24:MI:SS';
ALTER SESSION SET NLS_NUMERIC_CHARACTERS='.,';
SET DEFINE OFF
-- Start in a clean schema. An optional reset is in sql/00_drop.sql.
@@sql/01_tables.sql
@@sql/02_load.sql
@@sql/03_clean.sql
@@sql/04_kpi.sql

PROMPT Campaign KPIs
SELECT * FROM v_campaign_kpi ORDER BY cost_per_lead_azn;

PROMPT Rejected rows by reason
SELECT reject_reason, COUNT(*) AS row_count FROM v_rejected GROUP BY reject_reason ORDER BY 2 DESC;

PROMPT Checks (expect no rows)
@@sql/05_checks.sql
