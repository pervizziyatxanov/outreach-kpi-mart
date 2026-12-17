CREATE TABLE campaign (
  campaign_code  VARCHAR2(20)  PRIMARY KEY,
  campaign_name  VARCHAR2(60)  NOT NULL,
  starts_on      DATE          NOT NULL,
  ends_on        DATE          NOT NULL,
  budget_azn     NUMBER(10,2)  NOT NULL
);

-- loaded exactly as the channel tools export it
CREATE TABLE stg_channel_daily (
  load_id        NUMBER        PRIMARY KEY,
  report_date    VARCHAR2(10),
  channel        VARCHAR2(20),
  campaign_code  VARCHAR2(20),
  sent           NUMBER,
  delivered      NUMBER,
  opened         NUMBER,
  clicked        NUMBER,
  leads          NUMBER,
  spend_azn      NUMBER(10,2)
);
