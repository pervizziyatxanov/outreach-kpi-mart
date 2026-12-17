-- Synthetic rows use negative load IDs. Run after setup in the demo schema.
SAVEPOINT outreach_test;
INSERT INTO stg_channel_daily VALUES (-4, '31.02.2026', 'SMS', 'AUTOPAY', 8,8,7,2,1,1);
INSERT INTO stg_channel_daily VALUES (-3, '2026-03-01', 'SMS', 'AUTOPAY', 8,8,7,2,3,1);
INSERT INTO stg_channel_daily VALUES (-2, '01.03.2026', 'Sms ', 'AUTOPAY', 8,8,7,2,1,1);
INSERT INTO stg_channel_daily VALUES (-1, '2026-03-01', 'SMS', 'AUTOPAY', 8,8,7,2,1,1);
DECLARE
  matched PLS_INTEGER;
BEGIN
  SELECT COUNT(*) INTO matched
  FROM v_stg_checked
  WHERE (load_id = -4 AND reject_reason = 'BAD_DATE')
     OR (load_id = -3 AND reject_reason = 'BAD_FUNNEL')
     OR (load_id = -2 AND reject_reason IS NULL)
     OR (load_id = -1 AND reject_reason = 'DUPLICATE');
  IF matched <> 4 THEN
    RAISE_APPLICATION_ERROR(-20002, 'Daily load validation failed');
  END IF;
END;
/
ROLLBACK TO outreach_test;
PROMPT Four campaign checks passed
