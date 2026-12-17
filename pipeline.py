"""Validate the simulated export and reproduce the main KPIs locally."""
from pathlib import Path

import pandas as pd

from make_data import CAMPAIGNS, CHANNELS

ROOT = Path(__file__).resolve().parent
METRICS = ["sent", "delivered", "opened", "clicked", "leads", "spend_azn"]
KEY = ["report_date", "channel", "campaign_code"]
BUDGET = {code: budget for code, _, _, _, budget in CAMPAIGNS}
ALIASES = {"E-MAIL": "EMAIL", "APP PUSH": "PUSH", "SOCIAL ADS": "SOCIAL"}


def parse_dates(values):
    """Match the two fixed-width Oracle FX masks, including leading zeroes."""
    values = values.astype("string")
    iso = values.where(values.str.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}"))
    dotted = values.where(values.str.fullmatch(r"[0-9]{2}\.[0-9]{2}\.[0-9]{4}"))
    return pd.to_datetime(iso, format="%Y-%m-%d", errors="coerce").fillna(
        pd.to_datetime(dotted, format="%d.%m.%Y", errors="coerce")
    )


def audit(raw):
    """Give each load one disposition, in the same order as v_stg_checked."""
    if raw.load_id.isna().any() or raw.load_id.duplicated().any():
        raise ValueError("load_id must be a unique, non-null staging key")
    df = raw.sort_values("load_id").reset_index(drop=True)
    df["channel"] = df.channel.astype("string").str.strip(" ").str.upper().replace(ALIASES)
    df["report_date"] = parse_dates(df.report_date)
    for metric in METRICS:
        df[metric] = pd.to_numeric(df[metric], errors="coerce")

    invalid_funnel = (
        (df.sent < df.delivered) | (df.delivered < df.opened)
        | (df.opened < df.clicked) | (df.clicked < df.leads) | (df.leads < 0)
    )
    rules = [
        ("BAD_DATE", df.report_date.isna()),
        ("UNKNOWN_CAMPAIGN", ~df.campaign_code.isin(BUDGET)),
        ("BAD_CHANNEL", ~df.channel.isin(CHANNELS)),
        ("MISSING_VALUE", df[METRICS].isna().any(axis=1)),
        ("NEGATIVE_SPEND", df.spend_azn < 0),
        ("BAD_FUNNEL", invalid_funnel),
    ]
    reason = pd.Series(pd.NA, index=df.index, dtype="string")
    for label, invalid in rules:
        reason.loc[invalid & reason.isna()] = label
    # Invalid rows must never consume a valid row's place in the daily grain.
    repeated = df.loc[reason.isna()].duplicated(KEY)
    reason.loc[repeated[repeated].index] = "DUPLICATE"
    return df.assign(reject_reason=reason)


def clean(raw):
    checked = audit(raw)
    return checked.loc[checked.reject_reason.isna()].drop(columns="reject_reason")


def aggregate(df, group):
    """Use ratios of totals. A zero denominator gives an undefined rate."""
    totals = df.groupby(group)[METRICS].sum()
    for name, top, base in [
        ("delivery_rate", "delivered", "sent"),
        ("open_rate", "opened", "delivered"),
        ("click_rate", "clicked", "opened"),
        ("lead_rate", "leads", "clicked"),
        ("cost_per_lead", "spend_azn", "leads"),
    ]:
        totals[name] = totals[top] / totals[base].replace(0, float("nan"))
    if group == "campaign_code":
        totals["budget_azn"] = totals.index.map(BUDGET)
        totals["budget_used"] = totals.spend_azn / totals.budget_azn
    return totals


def export():
    checked = audit(pd.read_csv(ROOT / "data/channel_export.csv"))
    rejected = checked.reject_reason.notna()
    daily = checked.loc[~rejected].drop(columns="reject_reason")
    folder = ROOT / "docs"
    folder.mkdir(exist_ok=True)
    checked.loc[rejected, ["load_id", "reject_reason"]].to_csv(folder / "rejects.csv", index=False)
    for group in ("campaign_code", "channel"):
        summary = aggregate(daily, group)
        summary.round(6).to_csv(folder / f"by_{group}.csv")
    print(f"{len(checked):,} loaded | {len(daily):,} accepted | {rejected.sum()} rejected")
    print(checked.reject_reason.value_counts().to_string())
    return daily


if __name__ == "__main__":
    export()
