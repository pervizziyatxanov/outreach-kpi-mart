CREATE OR REPLACE VIEW v_campaign_kpi AS
SELECT c.campaign_code,
       c.campaign_name,
       SUM(d.sent)                                                      AS sent,
       SUM(d.leads)                                                     AS leads,
       ROUND(100 * SUM(d.delivered) / NULLIF(SUM(d.sent), 0), 2)        AS delivery_pct,
       ROUND(100 * SUM(d.opened)    / NULLIF(SUM(d.delivered), 0), 2)   AS open_pct,
       ROUND(100 * SUM(d.clicked)   / NULLIF(SUM(d.opened), 0), 2)      AS click_pct,
       ROUND(100 * SUM(d.leads)     / NULLIF(SUM(d.clicked), 0), 2)     AS lead_pct,
       ROUND(SUM(d.spend_azn) / NULLIF(SUM(d.leads), 0), 2)             AS cost_per_lead_azn,
       ROUND(100 * SUM(d.spend_azn) / MAX(c.budget_azn), 1)             AS budget_used_pct
  FROM campaign c
  JOIN v_channel_daily d ON d.campaign_code = c.campaign_code
 GROUP BY c.campaign_code, c.campaign_name;

CREATE OR REPLACE VIEW v_channel_month AS
WITH m AS (
  SELECT TRUNC(report_date, 'MM') AS month_start,
         channel,
         SUM(leads)     AS leads,
         SUM(spend_azn) AS spend_azn
    FROM v_channel_daily
   GROUP BY TRUNC(report_date, 'MM'), channel
)
SELECT month_start,
       channel,
       leads,
       spend_azn,
       leads - LAG(leads) OVER (PARTITION BY channel ORDER BY month_start)           AS leads_change,
       SUM(spend_azn) OVER (PARTITION BY channel ORDER BY month_start)               AS spend_to_date_azn,
       RANK() OVER (PARTITION BY month_start ORDER BY spend_azn / NULLIF(leads, 0))  AS cpl_rank
  FROM m;
