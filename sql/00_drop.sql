BEGIN
  FOR o IN (SELECT object_name, object_type FROM user_objects
             WHERE object_type IN ('TABLE','VIEW') AND object_name IN ('CAMPAIGN', 'STG_CHANNEL_DAILY', 'V_STG_CHECKED', 'V_CHANNEL_DAILY',
                                   'V_REJECTED', 'V_CAMPAIGN_KPI', 'V_CHANNEL_MONTH')) LOOP
    EXECUTE IMMEDIATE 'DROP ' || o.object_type || ' ' || o.object_name;
  END LOOP;
END;
/
