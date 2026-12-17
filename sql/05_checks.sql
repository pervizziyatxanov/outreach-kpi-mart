-- every query here should return no rows

SELECT load_id FROM v_channel_daily WHERE delivered > sent OR spend_azn < 0;

SELECT report_date, channel, campaign_code
  FROM v_channel_daily
 GROUP BY report_date, channel, campaign_code
HAVING COUNT(*) > 1;

SELECT channel FROM v_channel_daily WHERE channel NOT IN ('SMS', 'EMAIL', 'SOCIAL', 'PUSH');

SELECT 'row count mismatch' AS problem
  FROM dual
 WHERE (SELECT COUNT(*) FROM stg_channel_daily)
    <> (SELECT COUNT(*) FROM v_channel_daily) + (SELECT COUNT(*) FROM v_rejected);

SELECT load_id FROM v_channel_daily
 WHERE report_date IS NULL OR opened > delivered OR clicked > opened
    OR leads > clicked OR leads < 0;
