"""Print-ready investor charts (PNG @ 200 dpi) — NORCO Haier Energy / Vestwoods plan v9."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter, MultipleLocator
import matplotlib.font_manager as fm
import model as M
import os, glob

from i18n import tr, AR
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets_ar" if AR else "assets")
if AR or os.environ.get("NORCO_EXTRACT"):
    # Every chart text passes through Text.set_text: translate it there. Matplotlib (3.11+, with libraqm)
    # shapes Arabic and lays it out right to left by itself, so no reshaping is done here.
    import matplotlib.text as _mtext
    _orig_set_text = _mtext.Text.set_text
    def _set_text(self, s):
        s = "" if s is None else str(s)
        return _orig_set_text(self, "\n".join(tr(line) for line in s.split("\n")))
    _mtext.Text.set_text = _set_text
os.makedirs(OUT, exist_ok=True)
for f in glob.glob(os.path.join(OUT, "*.png")):
    os.remove(f)                                    # clear stale charts from the old plan
for f in ["/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
          "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"]:
    try: fm.fontManager.addfont(f)
    except Exception: pass
B = M.BRAND
plt.rcParams.update({
    "font.family": "DejaVu Sans" if AR else "Liberation Sans", "font.size": 11,
    "axes.edgecolor": B["muted"], "axes.linewidth": 0.8,
    "text.color": B["ink"], "axes.labelcolor": B["ink"],
    "xtick.color": B["muted"], "ytick.color": B["muted"],
    "figure.dpi": 200, "savefig.dpi": 200,
    "text.parse_math": False,
})
YRS = M.YEARS

def style(ax, ygrid=True, xgrid=False):
    for s in ("top", "right"): ax.spines[s].set_visible(False)
    ax.spines["left"].set_color(B["grid"]); ax.spines["bottom"].set_color(B["muted"])
    if ygrid:
        ax.yaxis.grid(True, color=B["grid"], linewidth=0.8, zorder=0); ax.set_axisbelow(True)
    if xgrid:
        ax.xaxis.grid(True, color=B["grid"], linewidth=0.8, zorder=0); ax.set_axisbelow(True)
    ax.tick_params(length=0)

def save(fig, name):
    fig.savefig(os.path.join(OUT, name), bbox_inches="tight", facecolor="white", pad_inches=0.12)
    plt.close(fig); print("wrote", name)

def m(v): return f"${v/1e6:.1f}M" if abs(v) >= 950_000 else f"${v/1000:.0f}K"
musd = FuncFormatter(lambda v, _: f"${v/1e6:.0f}M" if v else "0")

def title(ax, t, sub):
    ax.set_title(t, loc="right" if AR else "left", fontsize=14, fontweight="bold", color=B["navy"], pad=26)
    ax.text(1 if AR else 0, 1.03, sub, transform=ax.transAxes, fontsize=10, color=B["muted"], ha="right" if AR else "left")

PA = M.PA
def mm(v): return f"${v/1e6:.2f}M"
def neg_fmt(step=None):
    return FuncFormatter(lambda v, _: ("−" if v < 0 else "") + (f"${abs(v)/1e6:.1f}M" if abs(v) >= 1e6 or v == 0 else f"${abs(v)/1e3:.0f}K") if v else "0")

# 1. Revenue by stream ---------------------------------------------------------
def chart_revenue():
    fig, ax = plt.subplots(figsize=(9, 4.8))
    series = [("Raya — 70%, cash on delivery", PA["rev_cash"], B["navy"]),
              ("Wholesale — 20%, 60-day credit", PA["rev_wholesale"], B["gold"]),
              ("Retail — 10%, cash", PA["rev_retail"], B["teal"])]
    bottom = [0] * 5
    for name, vals, col in series:
        ax.bar(YRS, vals, bottom=bottom, color=col, width=0.62, label=name, zorder=3, edgecolor="white", linewidth=1)
        bottom = [bottom[i] + vals[i] for i in range(5)]
    for i, t in enumerate(PA["group_revenue"]):
        ax.text(i, t + 200_000, m(t), ha="center", va="bottom", fontsize=11, fontweight="bold")
    style(ax); ax.yaxis.set_major_formatter(musd); ax.set_ylim(0, max(PA["group_revenue"]) * 1.32)
    ax.yaxis.set_major_locator(MultipleLocator(3_000_000))
    title(ax, f"Revenue grows to {m(PA['group_revenue'][4])} by Year 5",
          "USD, ex-VAT · Egypt only · new price list · " + ", ".join(f"{v:g}" for v in PA["cont_sold"]) + " containers a year")
    ax.legend(loc="upper left", frameon=False, ncol=3, fontsize=9.5)
    save(fig, "revenue_streams.png")

# 2. Profit -------------------------------------------------------------------
def chart_profit():
    fig, ax = plt.subplots(figsize=(9, 4.6))
    ax.bar(YRS, PA["egypt_np"], color=B["navy"], width=0.62, label="NORCO Egypt", zorder=3, edgecolor="white")
    for i, g in enumerate(PA["group_np"]):
        ax.text(i, g + 100_000, m(g), ha="center", va="bottom", fontsize=11, fontweight="bold")
    style(ax); ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"${v/1e6:.1f}M" if v else "0"))
    ax.set_ylim(0, max(PA["group_np"]) * 1.2); ax.yaxis.set_major_locator(MultipleLocator(500_000))
    title(ax, f"Net profit after tax: {m(sum(PA['group_np']))} over five years",
          "USD · NORCO Egypt · after 22.5% corporate tax")
    ax.legend(loc="upper left", frameon=False, ncol=2, fontsize=9.5)
    save(fig, "profit_trend.png")

# 3. Per-order waterfall --------------------------------------------------------
def chart_waterfall():
    O = M.ORD
    steps = [("Net revenue", O["net_revenue"], "total"), ("Landed cost", -O["landed_cogs"], "neg"),
             ("Install &\ndelivery", -(O["installation"] + O["delivery"]), "neg"),
             ("Sales\ncommission", -O["ojo_fee"], "neg"), ("Opex", -O["egypt_opex_2mo"], "neg"),
             ("Egypt profit\nbefore tax", O["egypt_np_pretax"], "total")]
    fig, ax = plt.subplots(figsize=(9, 4.4)); run = 0
    for i, (lab, v, kind) in enumerate(steps):
        if kind == "total":
            ax.bar(i, v, color=B["navy"] if i == 0 else B["teal"], width=0.6, zorder=3); run = v
            ax.text(i, v + 8_000, m(v), ha="center", fontsize=10.5, fontweight="bold")
        else:
            ax.bar(i, -v, bottom=run + v, color=B["gold"], width=0.6, zorder=3)
            ax.text(i, run + 8_000, "−" + m(-v), ha="center", fontsize=10, color=B["muted"])
            run += v
    ax.set_xticks(range(len(steps))); ax.set_xticklabels([s[0] for s in steps], fontsize=10)
    style(ax); ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"${v/1e3:.0f}K" if v else "0"))
    ax.set_ylim(0, O["net_revenue"] * 1.15); ax.yaxis.set_major_locator(MultipleLocator(100_000))
    title(ax, f"One container: {m(O['net_revenue'])} of sales, {m(O['egypt_np_pretax'])} of profit",
          f"USD per 372-unit container · new price list, v17 costs · {O['egypt_np_pretax']/O['net_revenue']*100:.1f}% before tax")
    save(fig, "order_waterfall.png")

# 4. Monthly cash, first 24 months ------------------------------------------------
def chart_cash():
    fig, ax = plt.subplots(figsize=(9, 4.6)); n = 24; months = list(range(1, n + 1))
    raw = M._rawA["cash"][:n]
    ax.axhline(0, color=B["muted"], linewidth=0.8)
    ax.fill_between(months, raw, 0, where=[v < 0 for v in raw], color=B["orange"], alpha=0.15, zorder=1)
    ax.plot(months, raw, color=B["orange"], lw=2, label="No outside money (profits kept)", zorder=3)
    ax.plot(months, M.SIM_A["cash"][:n], color=B["teal"], lw=2.4, label=f"With the {mm(M.BUDGET_A)} investment, after profit payouts", zorder=4)
    lo = min(raw); lom = raw.index(lo) + 1
    ax.annotate(f"Lowest point {'−' if lo < 0 else ''}{m(abs(lo))} (month {lom})", xy=(lom, lo), xytext=(lom + 1.5, lo - 150_000),
                fontsize=9.5, color=B["orange"], arrowprops=dict(arrowstyle="-", color=B["orange"], lw=0.8))
    style(ax); ax.yaxis.set_major_formatter(neg_fmt()); ax.set_xlabel("Month (1 = Jan 2027)")
    ax.set_xlim(1, n); ax.set_ylim(min(min(raw) * 1.6, -250_000), max(M.SIM_A["cash"][:n] + raw) * 1.25)
    ax.yaxis.set_major_locator(MultipleLocator(500_000))
    title(ax, (f"Without outside money cash would dip to −{m(M.NEED_A_RAW)}; with the investment it stays positive" if M.NEED_A_RAW > 0
               else f"Each container pays for the next; with the investment cash stays above {m(M.CASH_A_LOW)}"),
          "NORCO Egypt cash by month · first shipment already paid · 2027 containers paid in full on delivery; from 2028 20% at order, 80% on arrival")
    ax.legend(loc="upper left", frameon=False, fontsize=9.5)
    save(fig, "cash_curve.png")

# 5. Use of funds -----------------------------------------------------------------
def chart_use_of_funds():
    rows = M.USE_OF_FUNDS[::-1]
    fig, ax = plt.subplots(figsize=(9, 3.9))
    labels = [r[0].split(" (")[0].split(":")[0].split(" for the")[0].split(",")[0] for r in rows]
    labels = [("Set-up: lawyer, registrations, premises, car" if l.startswith("Set-up") else l) for l in labels]; vals = [r[1] for r in rows]
    cols = [B["grid"] if "Contingency" in l else (B["navy"] if "Working" in l else B["teal"]) for l in labels]
    ax.barh(labels, vals, color=cols, height=0.6, zorder=3)
    for i, v in enumerate(vals):
        ax.text(v + 8_000, i, f"${v:,.0f}", va="center", fontsize=10)
    style(ax, ygrid=False, xgrid=True); ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"${v/1e3:.0f}K"))
    ax.set_xlim(0, max(vals) * 1.25)
    title(ax, f"The investment: {mm(M.BUDGET_A)}", "How the money is used · USD · paid in December 2026")
    save(fig, "use_of_funds.png")

# 6. Market price check -------------------------------------------------------------
def chart_market():
    rows = M.PRICE_COMPARE[:5]
    fig, ax = plt.subplots(figsize=(9, 4.4))
    for i, r in enumerate(rows):
        norco, ratio = M.compare_ratio(r)
        ax.plot([r[4], r[5]], [i, i], color=B["teal"], lw=9, solid_capstyle="butt", zorder=3,
                label="Egypt market, box price (Nov–Dec 2026)" if i == 0 else None)
        ax.scatter([norco], [i], color=B["orange"], s=90, zorder=4, label="NORCO cash-client price, less EGP 14K install & delivery" if i == 0 else None)
        ax.text(norco + 7000, i, f"{ratio:.1f}×", fontsize=10.5, fontweight="bold", color=B["orange"], va="center")
    ax.set_yticks(range(len(rows))); ax.set_yticklabels([r[0] for r in rows], fontsize=10)
    ax.set_ylim(len(rows) - 0.4, -0.6)
    style(ax, ygrid=False, xgrid=True)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"EGP {v/1000:.0f}K" if v else "0"))
    ax.set_xlim(0, 320000)
    title(ax, f"Market check: most NORCO prices are {M.MARKET_RANGE} comparable products",
          "EGP incl. VAT · market = Felicity, Dyness, MUST, Eastman, Solis, Hoymiles (Ultra Solar list 27 Nov 2026)")
    ax.legend(loc="upper right", frameon=False, fontsize=9)
    save(fig, "market_prices.png")

# 7. Investor cash back ------------------------------------------------------------
def chart_scenarios():
    fig, ax = plt.subplots(figsize=(9, 4.4)); x = list(range(5)); w = 0.5
    cols = [B["navy"], B["teal"], B["gold"]]
    for j, (key, lab) in enumerate((("rec", "Agreed offer"),)):
        r = M.RET_A[key]; cum, c = [], 0
        for v in r["cf"][1:]:
            c += v; cum.append(c)
        ax.bar(x, cum, width=w, color=cols[j], zorder=3,
               label=f"{lab}: {M.SH[key]['inv']*100:.0f}% for {mm(M.BUDGET_A)} (profit share + Year-5 sale)")
        for i in x:
            ax.text(i, cum[i] + 60_000, m(cum[i]) if cum[i] else "—", ha="center", fontsize=10, fontweight="bold", color=cols[j])
    ax.axhline(M.BUDGET_A, color=B["orange"], lw=1.2, ls="--", zorder=4)
    ax.text(-0.3, M.BUDGET_A * 1.06, f"Money invested {mm(M.BUDGET_A)}", color=B["orange"], fontsize=9.5)
    ax.set_xticks(x); ax.set_xticklabels(YRS)
    style(ax); ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"${v/1e6:.1f}M" if v else "0"))
    ax.set_ylim(0, max(cum) * 1.18)
    title(ax, "What the investor receives (cumulative)",
          f"USD · IRR {M.RET_A['rec']['irr']*100:.0f}% · {M.RET_A['rec']['moic']:.1f}× over five years · Year 5 includes selling the stake at 5× profit")
    ax.legend(loc="upper left", frameon=False, fontsize=9.5)
    save(fig, "investor_returns.png")

# 8. Ownership before / after ----------------------------------------------------------
def chart_ownership():
    names = [p[0].replace(" / founding partner", "") for p in M.PARTNERS_NOW] + ["New investor"]
    before = [p[1] for p in M.PARTNERS_NOW] + [0]
    after = [v for _, v in M.CAP_TABLE]
    fig, ax = plt.subplots(figsize=(9, 3.9)); y = list(range(len(names)))[::-1]; h = 0.36
    ax.barh([v + h/2 for v in y], before, height=h, color=B["grid"], label="Today", zorder=3)
    ax.barh([v - h/2 for v in y], after, height=h, color=B["navy"], label="After the investor", zorder=3)
    for i, (b, a) in enumerate(zip(before, after)):
        if b: ax.text(b + 0.01, y[i] + h/2, f"{b*100:.0f}%", va="center", fontsize=9.5, color=B["muted"])
        ax.text(a + 0.01, y[i] - h/2, f"{a*100:.0f}%", va="center", fontsize=9.5, fontweight="bold")
    ax.set_yticks(y); ax.set_yticklabels(names, fontsize=10)
    style(ax, ygrid=False, xgrid=True); ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v*100:.0f}%"))
    ax.set_xlim(0, 0.9)
    title(ax, "Ownership of NORCO Egypt", f"Today and after new shares for the investor ({M.SHARE_REC*100:.0f}%), as agreed by the partners")
    ax.legend(loc="lower right", frameon=False, fontsize=9.5)
    save(fig, "ownership.png")

if __name__ == "__main__":
    chart_revenue(); chart_profit(); chart_waterfall(); chart_cash()
    chart_use_of_funds(); chart_market(); chart_scenarios(); chart_ownership()
