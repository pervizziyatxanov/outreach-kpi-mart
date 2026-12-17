CREATE OR REPLACE VIEW v_stg_checked AS
WITH typed AS (
  SELECT s.load_id,
         CASE
           WHEN s.report_date LIKE '__.__.____' THEN TO_DATE(s.report_date DEFAULT NULL ON CONVERSION ERROR, 'FXDD.MM.YYYY')
           ELSE TO_DATE(s.report_date DEFAULT NULL ON CONVERSION ERROR, 'FXYYYY-MM-DD')
         END AS report_date,
         CASE UPPER(TRIM(s.channel))
           WHEN 'E-MAIL'     THEN 'EMAIL'
           WHEN 'SOCIAL ADS' THEN 'SOCIAL'
           WHEN 'APP PUSH'   THEN 'PUSH'
           ELSE UPPER(TRIM(s.channel))
         END AS channel,
         s.campaign_code, s.sent, s.delivered, s.opened, s.clicked, s.leads, s.spend_azn
    FROM stg_channel_daily s
),
validated AS (
  SELECT t.*,
         CASE
           WHEN report_date IS NULL THEN 'BAD_DATE'
           WHEN c.campaign_code IS NULL THEN 'UNKNOWN_CAMPAIGN'
           WHEN channel IS NULL OR channel NOT IN ('SMS','EMAIL','SOCIAL','PUSH') THEN 'BAD_CHANNEL'
           WHEN sent + delivered + opened + clicked + leads + spend_azn IS NULL THEN 'MISSING_VALUE'
           WHEN spend_azn < 0 THEN 'NEGATIVE_SPEND'
           WHEN leads < 0 OR clicked < leads OR opened < clicked
             OR delivered < opened OR sent < delivered THEN 'BAD_FUNNEL'
         END AS issue
    FROM typed t LEFT JOIN campaign c ON c.campaign_code = t.campaign_code
),
numbered AS (
  SELECT v.*, ROW_NUMBER() OVER (
    PARTITION BY report_date, channel, campaign_code
    ORDER BY CASE WHEN issue IS NULL THEN 0 ELSE 1 END, load_id
  ) AS copy_no FROM validated v
)
SELECT load_id, report_date, channel, campaign_code, sent, delivered, opened, clicked, leads, spend_azn,
       CASE WHEN issue IS NOT NULL THEN issue WHEN copy_no > 1 THEN 'DUPLICATE' END AS reject_reason
  FROM numbered;

CREATE OR REPLACE VIEW v_channel_daily AS
SELECT load_id, report_date, channel, campaign_code, sent, delivered, opened, clicked, leads, spend_azn
  FROM v_stg_checked
 WHERE reject_reason IS NULL;

CREATE OR REPLACE VIEW v_rejected AS
SELECT load_id, report_date, channel, campaign_code, reject_reason
  FROM v_stg_checked
 WHERE reject_reason IS NOT NULL;
