"""Print-ready investor charts (PNG @ 200 dpi) — NORCO Haier Energy / Vestwoods plan v9."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter, MultipleLocator
import matplotlib.font_manager as fm
import model as M
import os, glob

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
os.makedirs(OUT, exist_ok=True)
for f in glob.glob(os.path.join(OUT, "*.png")):
    os.remove(f)                                    # clear stale charts from the old plan
for f in ["/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
          "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"]:
    try: fm.fontManager.addfont(f)
    except Exception: pass
B = M.BRAND
plt.rcParams.update({
    "font.family": "Liberation Sans", "font.size": 11,
    "axes.edgecolor": B["muted"], "axes.linewidth": 0.8,
    "text.color": B["ink"], "axes.labelcolor": B["ink"],
    "xtick.color": B["muted"], "ytick.color": B["muted"],
    "figure.dpi": 200, "savefig.dpi": 200,
    "text.parse_math": False,
})
YRS = ["Y1", "Y2", "Y3", "Y4", "Y5"]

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
    ax.set_title(t, loc="left", fontsize=14, fontweight="bold", color=B["navy"], pad=26)
    ax.text(0, 1.03, sub, transform=ax.transAxes, fontsize=10, color=B["muted"])

PA, PB = M.PA, M.PB
def mm(v): return f"${v/1e6:.2f}M"
def neg_fmt(step=None):
    return FuncFormatter(lambda v, _: ("−" if v < 0 else "") + (f"${abs(v)/1e6:.1f}M" if abs(v) >= 1e6 or v == 0 else f"${abs(v)/1e3:.0f}K") if v else "0")

# 1. Revenue by stream ---------------------------------------------------------
def chart_revenue():
    fig, ax = plt.subplots(figsize=(9, 4.8))
    series = [("Egypt (cash clients, retail, wholesale)", PA["net_revenue"], B["navy"]),
              ("Sudan", PA["exp_rev"]["Sudan"], B["teal"]),
              ("Algeria", PA["exp_rev"]["Algeria"], B["gold"]),
              ("Libya", PA["exp_rev"]["Libya"], B["blue"]),
              ("After-sales service", PA["service_rev"], B["aqua"])]
    bottom = [0] * 5
    for name, vals, col in series:
        ax.bar(YRS, vals, bottom=bottom, color=col, width=0.62, label=name, zorder=3, edgecolor="white", linewidth=1)
        bottom = [bottom[i] + vals[i] for i in range(5)]
    for i, t in enumerate(PA["group_revenue"]):
        ax.text(i, t + 300_000, m(t), ha="center", va="bottom", fontsize=11, fontweight="bold")
    style(ax); ax.yaxis.set_major_formatter(musd); ax.set_ylim(0, max(PA["group_revenue"]) * 1.32)
    ax.yaxis.set_major_locator(MultipleLocator(5_000_000))
    title(ax, f"Revenue grows to {m(PA['group_revenue'][4])} by Year 5",
          "USD, ex-VAT · Egypt per v11 economics · exports wholesale via NOR CO UAE · service from Year 2")
    ax.legend(loc="upper left", frameon=False, ncol=3, fontsize=9.5)
    save(fig, "revenue_streams.png")

# 2. Profit -------------------------------------------------------------------
def chart_profit():
    fig, ax = plt.subplots(figsize=(9, 4.6))
    ax.bar(YRS, PA["egypt_np"], color=B["navy"], width=0.62, label="NORCO Egypt", zorder=3, edgecolor="white")
    ax.bar(YRS, PA["uae_np"], bottom=PA["egypt_np"], color=B["gold"], width=0.62,
           label="NOR CO UAE (Haier line: mark-up + exports)", zorder=3, edgecolor="white")
    for i, g in enumerate(PA["group_np"]):
        ax.text(i, g + 100_000, m(g), ha="center", va="bottom", fontsize=11, fontweight="bold")
    style(ax); ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"${v/1e6:.0f}M" if v else "0"))
    ax.set_ylim(0, max(PA["group_np"]) * 1.2); ax.yaxis.set_major_locator(MultipleLocator(2_000_000))
    title(ax, f"Net profit after tax: {m(sum(PA['group_np']))} over five years",
          "USD · Scenario A · Egypt after 22.5% tax · UAE after 9% tax and export desk costs")
    ax.legend(loc="upper left", frameon=False, ncol=2, fontsize=9.5)
    save(fig, "profit_trend.png")

# 3. Per-order waterfall --------------------------------------------------------
def chart_waterfall():
    O = M.ORD
    steps = [("Net revenue", O["net_revenue"], "total"), ("Landed cost", -O["landed_cogs"], "neg"),
             ("Install &\ndelivery", -(O["installation"] + O["delivery"]), "neg"),
             ("After-sales", -O["aftersales"], "neg"), ("Opex", -O["egypt_opex_2mo"], "neg"),
             ("Egypt profit\nbefore tax", O["egypt_np_pretax"], "total")]
    fig, ax = plt.subplots(figsize=(9, 4.4)); run = 0
    for i, (lab, v, kind) in enumerate(steps):
        if kind == "total":
            ax.bar(i, v, color=B["navy"] if i == 0 else B["teal"], width=0.6, zorder=3); run = v
            ax.text(i, v + 25_000, f"${v/1e6:.2f}M" if v > 950_000 else m(v), ha="center", fontsize=10.5, fontweight="bold")
        else:
            ax.bar(i, -v, bottom=run + v, color=B["gold"], width=0.6, zorder=3)
            ax.text(i, run + 25_000, "−" + (f"${-v/1e6:.2f}M" if -v > 950_000 else m(-v)), ha="center", fontsize=10, color=B["muted"])
            run += v
    ax.set_xticks(range(len(steps))); ax.set_xticklabels([s[0] for s in steps], fontsize=10)
    style(ax); ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"${v/1e6:.1f}M" if v else "0"))
    ax.set_ylim(0, O["net_revenue"] * 1.12); ax.yaxis.set_major_locator(MultipleLocator(500_000))
    title(ax, "One Egypt order: $1.75M of sales, $362K of profit",
          "USD per 1,116-unit order (3 containers) · ties to the founder's v11 Annual Plan · 20.8% before tax")
    save(fig, "order_waterfall.png")

# 4. Monthly cash, first 24 months ------------------------------------------------
def chart_cash():
    fig, ax = plt.subplots(figsize=(9, 4.6)); n = 24; months = list(range(1, n + 1))
    raw = M._rawA["cash"][:n]
    ax.axhline(0, color=B["muted"], linewidth=0.8)
    ax.fill_between(months, raw, 0, where=[v < 0 for v in raw], color=B["orange"], alpha=0.15, zorder=1)
    ax.plot(months, raw, color=B["orange"], lw=2, label="No outside money (profits kept)", zorder=3)
    ax.plot(months, M.SIM_A["cash"][:n], color=B["teal"], lw=2.4, label=f"Scenario A: {mm(M.BUDGET_A)} equity, after payouts", zorder=4)
    ax.plot(months, M.SIM_B["cash"][:n], color=B["blue"], lw=2, ls="--", label=f"Scenario B: {mm(M.FACILITY_B)} order finance, repaid month 24", zorder=4)
    lo = min(raw); lom = raw.index(lo) + 1
    ax.annotate(f"Lowest point −{m(-lo)} (month {lom})", xy=(lom, lo), xytext=(lom + 1.5, lo - 350_000),
                fontsize=9.5, color=B["orange"], arrowprops=dict(arrowstyle="-", color=B["orange"], lw=0.8))
    style(ax); ax.yaxis.set_major_formatter(neg_fmt()); ax.set_xlabel("Month (1 = Jan 2027)")
    ax.set_xlim(1, n); ax.set_ylim(-1_400_000, max(M.SIM_A["cash"][:n] + raw) * 1.25)
    ax.yaxis.set_major_locator(MultipleLocator(1_000_000))
    title(ax, f"Funding need: about {m(M.NEED_A_RAW)} at the lowest point",
          "Group cash by month · first shipment already paid by the founders · supplier credit from month 13")
    ax.legend(loc="upper left", frameon=False, fontsize=9.5)
    save(fig, "cash_curve.png")

# 5. Use of funds -----------------------------------------------------------------
def chart_use_of_funds():
    rows = M.USE_OF_FUNDS[::-1]
    fig, ax = plt.subplots(figsize=(9, 3.9))
    labels = [r[0].split(" (")[0].split(":")[0] for r in rows]; vals = [r[1] for r in rows]
    cols = [B["grid"] if "Contingency" in l else (B["navy"] if "Order" in l else B["teal"]) for l in labels]
    ax.barh(labels, vals, color=cols, height=0.6, zorder=3)
    for i, v in enumerate(vals):
        ax.text(v + 8_000, i, f"${v:,.0f}", va="center", fontsize=10)
    style(ax, ygrid=False, xgrid=True); ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"${v/1e3:.0f}K"))
    ax.set_xlim(0, max(vals) * 1.25)
    title(ax, f"Scenario A budget: {mm(M.BUDGET_A)}", "How the full budget is used · USD")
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
    title(ax, "Market check: most NORCO prices are 1.6–2.2× comparable products",
          "EGP incl. VAT · market = Felicity, Dyness, MUST, Eastman, Solis, Hoymiles (Ultra Solar list 27 Nov 2026)")
    ax.legend(loc="upper right", frameon=False, fontsize=9)
    save(fig, "market_prices.png")

# 7. Investor cash back: A vs B -----------------------------------------------------
def chart_scenarios():
    ra = M.RET_A["rec"]; cumA, c = [], 0
    for v in ra["cf"][1:]:
        c += v; cumA.append(c)
    cumB = []; c = 0
    for y in range(5):
        c += sum(M.FACILITY_B * 0.10 for mth in range(6, 61, 6) if (mth - 1) // 12 == y and mth <= M.REPAY_B)
        cumB.append(c)
    fig, ax = plt.subplots(figsize=(9, 4.4)); x = list(range(5)); w = 0.36
    ax.bar([i - w/2 for i in x], cumA, width=w, color=B["navy"], label=f"A: {M.SHARE_REC*100:.1f}% equity for {mm(M.BUDGET_A)} (dividends + Year-5 sale)", zorder=3)
    ax.bar([i + w/2 for i in x], cumB, width=w, color=B["teal"], label=f"B: {mm(M.FACILITY_B)} order finance (10% / 6 months; capital back month 24)", zorder=3)
    for i in x:
        ax.text(i - w/2, cumA[i] + 120_000, m(cumA[i]) if cumA[i] else "—", ha="center", fontsize=9.5, color=B["navy"], fontweight="bold")
        ax.text(i + w/2, cumB[i] + 120_000, m(cumB[i]), ha="center", fontsize=9.5, color=B["teal"], fontweight="bold")
    ax.set_xticks(x); ax.set_xticklabels(YRS)
    style(ax); ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"${v/1e6:.1f}M" if v else "0"))
    ax.set_ylim(0, max(cumA) * 1.18)
    title(ax, "What each investor receives (cumulative, before return of capital)",
          f"USD · Scenario A IRR {M.RET_A['rec']['irr']*100:.0f}% · Scenario B 20% a year, capital returned at month 24")
    ax.legend(loc="upper left", frameon=False, fontsize=9.5)
    save(fig, "investor_returns.png")

# 8. Ownership before / after Scenario A ----------------------------------------------
def chart_ownership():
    s = M.SHARE_REC
    names = [p[0].split(" —")[0].replace(" / founding partner", "") for p in M.PARTNERS] + ["New investor (Scenario A)"]
    before = [p[1] for p in M.PARTNERS] + [0]
    after = [p[1] * (1 - s) for p in M.PARTNERS] + [s]
    fig, ax = plt.subplots(figsize=(9, 3.8)); y = list(range(len(names)))[::-1]; h = 0.36
    ax.barh([v + h/2 for v in y], before, height=h, color=B["grid"], label="Today", zorder=3)
    ax.barh([v - h/2 for v in y], after, height=h, color=B["navy"], label="After Scenario A", zorder=3)
    for i, (b, a) in enumerate(zip(before, after)):
        if b: ax.text(b + 0.01, y[i] + h/2, f"{b*100:.0f}%", va="center", fontsize=9.5, color=B["muted"])
        ax.text(a + 0.01, y[i] - h/2, f"{a*100:.1f}%", va="center", fontsize=9.5, fontweight="bold")
    ax.set_yticks(y); ax.set_yticklabels(names, fontsize=10)
    style(ax, ygrid=False, xgrid=True); ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v*100:.0f}%"))
    ax.set_xlim(0, 0.75)
    title(ax, "Ownership of the Haier Energy project", "Partners' shares today and after a Scenario A investment at the suggested value")
    ax.legend(loc="lower right", frameon=False, fontsize=9.5)
    save(fig, "ownership.png")

if __name__ == "__main__":
    chart_revenue(); chart_profit(); chart_waterfall(); chart_cash()
    chart_use_of_funds(); chart_market(); chart_scenarios(); chart_ownership()
