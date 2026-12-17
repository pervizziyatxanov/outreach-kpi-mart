"""Plot budget concentration and the difference between spend share and lead share."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

from make_data import CAMPAIGNS
from pipeline import ROOT, aggregate, export


INK = "#172443"
BLUE = "#3252B4"
TEAL = "#087762"
RUST = "#B34624"
MUTED = "#4C5D71"


def chart(daily):
    channels = aggregate(daily, "channel").sort_values("leads", ascending=False)
    campaigns = aggregate(daily, "campaign_code").sort_values("budget_used", ascending=False)
    names = {code: label for code, label, *_ in CAMPAIGNS}
    leads = channels.leads.sum()
    spend = channels.spend_azn.sum()
    fig = plt.figure(figsize=(13, 7.2), facecolor="white")
    fig.text(.055, .92, "Campaign spend and lead volume", size=24, color=INK, weight="bold")
    fig.text(.055, .854, f"January – June 2026     /     Synthetic data     /     "
             f"{leads:,} leads     /     {spend:,.2f} AZN spent", color=MUTED, size=12)
    fig.text(.055, .737, "Share by channel", size=16, color=INK, weight="bold")
    fig.text(.53, .737, "Campaign budget used", size=16, color=INK, weight="bold")
    fig.text(.53, .688, "The dashed line marks the approved budget.", size=10, color=MUTED)
    ax = fig.add_axes([.135, .25, .32, .39])
    bx = fig.add_axes([.72, .25, .19, .39])
    for panel in [ax, bx]:
        panel.spines[:].set_visible(False)
        panel.tick_params(length=0, pad=8, colors=MUTED, labelsize=10)
        panel.xaxis.set_major_formatter(PercentFormatter(1, decimals=0))
        panel.invert_yaxis()

    x = channels.spend_azn / spend
    y = channels.leads / leads
    pos = range(len(channels))
    ax.hlines(pos, x, y, lw=4, color="#D8DFEC", zorder=1)
    ax.scatter(x, pos, s=105, color=BLUE, label="Spend", zorder=2)
    ax.scatter(y, pos, s=105, color=TEAL, label="Leads", zorder=2)
    for i, (a, b) in enumerate(zip(x, y)):
        for value, color in ((a, BLUE), (b, TEAL)):
            ax.annotate(f"{value:.1%}", (value, i), xytext=(0, 12), textcoords="offset points",
                        ha="center", color=color, weight="bold", size=10)
    ax.set_yticks(pos, channels.index)
    ax.set_ylim(len(channels) - .5, -.6)
    ax.set_xlim(-.02, max(x.max(), y.max()) + .05)
    ax.set_xticks([0, .1, .2, .3, .4, .5])
    ax.legend(loc="lower left", bbox_to_anchor=(-.275, 1.04), frameon=False,
              borderaxespad=0, ncol=2, labelcolor=MUTED, fontsize=10)
    colors = [RUST if v > 1 else BLUE for v in campaigns.budget_used]
    bx.barh(campaigns.index.map(names), campaigns.budget_used, height=.44, color=colors)
    bx.axvline(1, ls="--", lw=1.5, color=INK)
    for i, value in enumerate(campaigns.budget_used):
        bx.text(1.105, i, f"{value:.1%}", va="center", color=INK, weight="bold", fontsize=10)
    bx.set_xlim(0, max(1.1, campaigns.budget_used.max() + .04))
    bx.set_xticks([0, .5, 1])
    fig.text(.055, .113, "Before moving budget", size=13, color=INK, weight="bold")
    fig.text(.055, .062, "Check how often each channel’s leads become customers. "
             "A low cost per lead can hide a low conversion rate.", color=MUTED, size=11)
    fig.savefig(ROOT / "docs/overview.png", dpi=140)
    plt.close(fig)


if __name__ == "__main__":
    chart(export())
