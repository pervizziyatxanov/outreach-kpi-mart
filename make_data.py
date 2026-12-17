"""Writes the messy channel export (CSV) and the matching INSERT script."""
import csv
from datetime import date, timedelta
from pathlib import Path

import numpy as np

ROOT = Path(__file__).parent
CAMPAIGNS = [
    ("METER_APP", "Meter readings in the app", date(2026, 1, 12), date(2026, 3, 29), 750),
    ("SAVE_WINTER", "Winter energy saving tips", date(2026, 1, 5), date(2026, 2, 22), 450),
    ("AUTOPAY", "Automatic payment sign-up", date(2026, 2, 2), date(2026, 5, 31), 1100),
    ("SAFETY_HOME", "Electrical safety at home", date(2026, 3, 2), date(2026, 6, 28), 1000),
    ("COOL_SMART", "Summer cooling advice", date(2026, 5, 4), date(2026, 6, 28), 600),
]
# channel: (spellings seen in exports, daily volume, delivery, open, click, lead, cost per send)
CHANNELS = {
    "SMS": (["SMS", "sms", "Sms "], 420, .97, .88, .055, .16, .040),
    "EMAIL": (["Email", "E-mail", "EMAIL"], 650, .93, .27, .120, .11, .008),
    "SOCIAL": (["Social", "social ads", "SOCIAL"], 1800, 1.0, .42, .031, .07, .006),
    "PUSH": (["Push", "push", "App push"], 300, .91, .36, .140, .13, .002),
}


def main():
    rng = np.random.default_rng(7)
    rows = []
    load_id = 0
    for code, _, start, end, _ in CAMPAIGNS:
        day = start
        while day <= end:
            for channel, (names, volume, dlv, opn, clk, lead, cost) in CHANNELS.items():
                if day.weekday() >= 5 and channel != "SOCIAL":
                    continue
                load_id += 1
                sent = int(rng.poisson(volume / 3))
                delivered = int(rng.binomial(sent, dlv))
                opened = int(rng.binomial(delivered, opn))
                clicked = int(rng.binomial(opened, clk))
                text_date = day.strftime("%d.%m.%Y") if channel == "SOCIAL" else day.isoformat()
                rows.append([load_id, text_date, str(rng.choice(names)), code, sent, delivered,
                             opened, clicked, int(rng.binomial(clicked, lead)),
                             round(sent * cost * float(rng.uniform(.9, 1.1)), 2)])
            day += timedelta(days=1)

    # the usual export accidents
    picks = rng.choice(len(rows), 70, replace=False)
    for i in picks[:12]:
        rows[i][5] = rows[i][4] + int(rng.integers(5, 40))
    for i in picks[12:18]:
        rows[i][9] = -rows[i][9] - 1
    for i in picks[18:24]:
        rows[i][3] = "TEST"
    for i in picks[24:]:
        load_id += 1
        rows.append([load_id] + rows[i][1:])

    header = ["load_id", "report_date", "channel", "campaign_code", "sent", "delivered",
              "opened", "clicked", "leads", "spend_azn"]
    (ROOT / "data").mkdir(exist_ok=True)
    with open(ROOT / "data" / "channel_export.csv", "w", newline="") as f:
        csv.writer(f).writerows([header] + rows)

    out = ["SET DEFINE OFF"]
    for code, name, start, end, budget in CAMPAIGNS:
        out.append(f"INSERT INTO campaign VALUES ('{code}', '{name}', DATE '{start}', DATE '{end}', {budget});")
    for r in rows:
        out.append(f"INSERT INTO stg_channel_daily VALUES ({r[0]}, '{r[1]}', '{r[2]}', '{r[3]}', "
                   f"{', '.join(str(v) for v in r[4:])});")
    out.append("COMMIT;")
    (ROOT / "sql" / "02_load.sql").write_text("\n".join(out) + "\n")
    print(len(rows), "staging rows")


if __name__ == "__main__":
    main()
