SELECT channel, SUM(sent) AS sent, SUM(delivered) AS delivered, SUM(leads) AS leads,
       SUM(spend_azn) AS spend_azn,
       ROUND(SUM(spend_azn) / NULLIF(SUM(leads), 0), 2) AS cpl_azn
FROM v_channel_daily
GROUP BY channel
ORDER BY channel;
