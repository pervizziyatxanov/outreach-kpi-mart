"""Run with python -m unittest discover -s tests -v."""
import unittest

import pandas as pd

from pipeline import KEY, ROOT, aggregate, audit, clean


def sample(**overrides):
    row = dict(load_id=1, report_date="2026-01-12", channel="EMAIL", campaign_code="METER_APP",
               sent=100, delivered=90, opened=70, clicked=20, leads=10, spend_azn=6.50)
    return {**row, **overrides}


class ExportTest(unittest.TestCase):
    def test_invalid_copies_do_not_displace_first_valid_load(self):
        raw = pd.DataFrame([
            sample(load_id=4, report_date="12.01.2026", channel="E-mail"),
            sample(load_id=1, report_date="31.02.2026"),
            sample(load_id=2, leads=9999),
            sample(load_id=3, channel=" email "),
        ])
        self.assertEqual(clean(raw).load_id.tolist(), [3])
        reasons = audit(raw).reject_reason.fillna("OK").tolist()
        self.assertEqual(reasons, ["BAD_DATE", "BAD_FUNNEL", "OK", "DUPLICATE"])

    def test_broken_stage_order_and_negative_counts(self):
        for values in [dict(delivered=101), dict(opened=91), dict(clicked=71),
                       dict(leads=21), dict(leads=-1)]:
            with self.subTest(values=values):
                self.assertEqual(audit(pd.DataFrame([sample(**values)])).reject_reason[0], "BAD_FUNNEL")

    def test_missing_invalid_and_unknown_inputs(self):
        for values, expected in [
            (dict(report_date="2026-1-12"), "BAD_DATE"),
            (dict(report_date=None), "BAD_DATE"),
            (dict(campaign_code="TEST"), "UNKNOWN_CAMPAIGN"),
            (dict(channel=None), "BAD_CHANNEL"),
            (dict(channel="UNKNOWN"), "BAD_CHANNEL"),
            (dict(clicked=None), "MISSING_VALUE"),
            (dict(spend_azn=-1), "NEGATIVE_SPEND"),
            (dict(campaign_code="TEST", spend_azn=-1, leads=-1), "UNKNOWN_CAMPAIGN"),
        ]:
            with self.subTest(values=values):
                self.assertEqual(audit(pd.DataFrame([sample(**values)])).reject_reason[0], expected)

    def test_primary_key_required(self):
        with self.assertRaises(ValueError):
            audit(pd.DataFrame([sample(), sample()]))

    def test_ratios_use_totals_and_undefined_rates_remain_missing(self):
        raw = pd.DataFrame([sample(), sample(load_id=2, report_date="2026-01-13",
                                            sent=50, delivered=0, opened=0, clicked=0, leads=0)])
        totals = aggregate(clean(raw), "channel")
        self.assertAlmostEqual(totals.loc["EMAIL", "delivery_rate"], 90 / 150)
        self.assertAlmostEqual(totals.loc["EMAIL", "cost_per_lead"], 13 / 10)
        self.assertTrue(pd.isna(aggregate(raw.iloc[1:], "channel").loc["EMAIL", "cost_per_lead"]))

    def test_release_reconciliation(self):
        raw = pd.read_csv(ROOT / "data/channel_export.csv")
        checked = audit(raw)
        df = checked[checked.reject_reason.isna()]
        self.assertEqual((len(raw), len(df)), (1366, 1296))
        self.assertEqual(checked.reject_reason.value_counts().to_dict(), {
            "DUPLICATE": 46, "BAD_FUNNEL": 12, "NEGATIVE_SPEND": 6, "UNKNOWN_CAMPAIGN": 6})
        self.assertFalse(df.duplicated(KEY).any())
        self.assertEqual((df.sent.sum(), df.leads.sum()), (381339, 939))
        self.assertAlmostEqual(df.spend_azn.sum(), 3692.61)
        by_campaign = aggregate(df, "campaign_code")
        self.assertEqual(by_campaign.query("budget_used > 1").index.tolist(), ["SAFETY_HOME"])
        self.assertAlmostEqual(by_campaign.loc["SAFETY_HOME", "budget_used"], 1.05728)


if __name__ == "__main__":
    unittest.main()
