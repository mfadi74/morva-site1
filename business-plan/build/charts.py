"""Print-ready investor charts (PNG @ 200 dpi) — NORCO Vestwoods / Haier Energy plan v12 (v11 economics)."""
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

# 1. Revenue by channel (hero) ------------------------------------------------
def chart_revenue_channel():
    fig, ax = plt.subplots(figsize=(9, 4.8))
    series = [("Cash clients", M.REV_CASH, B["navy"]),
              ("Retail, installed", M.REV_RETAIL, B["gold"]),
              ("Wholesale", M.REV_WHOLESALE, B["teal"])]
    bottom = [0] * 5
    for name, vals, col in series:
        ax.bar(YRS, vals, bottom=bottom, color=col, width=0.62, label=name, zorder=3,
               edgecolor="white", linewidth=1.2)
        bottom = [bottom[i] + vals[i] for i in range(5)]
    for i, t in enumerate(M.REV):
        ax.text(i, t + 250_000, m(t), ha="center", va="bottom", fontsize=11, fontweight="bold", color=B["ink"])
    style(ax); ax.yaxis.set_major_formatter(musd); ax.set_ylim(0, max(M.REV) * 1.15); ax.yaxis.set_major_locator(MultipleLocator(4_000_000))
    title(ax, f"Net revenue grows to {m(M.REV[4])} by Year 5",
          f"USD, ex-VAT, counted when sold · containers ordered a year {' → '.join(str(int(c)) for c in M.CONT_ORDERED)}")
    ax.legend(loc="upper left", frameon=False, ncol=3, fontsize=10)
    save(fig, "revenue_by_channel.png")

# 2. Profit trend ------------------------------------------------------------
def chart_profit():
    fig, ax = plt.subplots(figsize=(9, 4.6))
    ax.bar(YRS, M.EGYPT_NP, color=B["navy"], width=0.62, label="NORCO Egypt net profit", zorder=3,
           edgecolor="white", linewidth=1.2)
    ax.bar(YRS, M.UAE_NP, bottom=M.EGYPT_NP, color=B["gold"], width=0.62, label="NOR CO UAE net profit",
           zorder=3, edgecolor="white", linewidth=1.2)
    for i, g in enumerate(M.GROUP_NP):
        ax.text(i, g + 60_000, m(g), ha="center", va="bottom", fontsize=11, fontweight="bold")
    style(ax); ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"${v/1e6:.1f}M" if v else "0"))
    ax.set_ylim(0, max(M.GROUP_NP) * 1.18); ax.yaxis.set_major_locator(MultipleLocator(1_000_000))
    title(ax, f"Group net profit after tax: {m(M.GROUP_5YR)} over five years",
          "USD · Egypt after 22.5% corporate tax · UAE after paying the investor 20% a year and 9% tax")
    ax.legend(loc="upper left", frameon=False, ncol=2, fontsize=10)
    save(fig, "profit_trend.png")

# 3. Per-order waterfall -------------------------------------------------------
def chart_waterfall():
    O = M.ORD
    steps = [("Net revenue", O["net_revenue"], "total"),
             ("Landed cost", -O["landed_cogs"], "neg"),
             ("Install &\ndelivery", -(O["installation"] + O["delivery"]), "neg"),
             ("After-sales", -O["aftersales"], "neg"),
             ("Opex", -O["egypt_opex_2mo"], "neg"),
             ("Egypt profit\nbefore tax", O["egypt_np_pretax"], "total")]
    fig, ax = plt.subplots(figsize=(9, 4.6))
    run = 0
    for i, (lab, v, kind) in enumerate(steps):
        if kind == "total":
            ax.bar(i, v, color=B["navy"] if i == 0 else B["teal"], width=0.6, zorder=3); run = v
            ax.text(i, v + 25_000, f"${v/1e6:.2f}M" if v > 950_000 else m(v), ha="center", va="bottom", fontsize=10.5, fontweight="bold")
        else:
            ax.bar(i, -v, bottom=run + v, color=B["gold"], width=0.6, zorder=3)
            ax.text(i, run + 25_000, "−" + (f"${-v/1e6:.2f}M" if -v > 950_000 else m(-v)), ha="center", va="bottom", fontsize=10, color=B["muted"])
            run = run + v
    ax.set_xticks(range(len(steps))); ax.set_xticklabels([s[0] for s in steps], fontsize=10)
    style(ax); ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"${v/1e6:.1f}M" if v else "0"))
    ax.set_ylim(0, O["net_revenue"] * 1.12); ax.yaxis.set_major_locator(MultipleLocator(500_000))
    title(ax, "One order: $1.75M of sales, $362K of Egypt profit",
          "USD per 1,116-unit order (3 containers) · ties to the founder's v11 Annual Plan · 20.8% before tax")
    save(fig, "order_waterfall.png")

# 4. Investor options: cash back on $1.0M -------------------------------------
def chart_options():
    amt = M.RAISE
    eq = M.equity_return(amt)
    eq_cum, c = [], 0
    for v in eq["cf"][1:]:
        c += v; eq_cum.append(c)
    tf_cum = [amt * M.TF_RATE_12MO * (i + 1) for i in range(5)]        # profit only, capital returned
    fig, ax = plt.subplots(figsize=(9, 4.6))
    x = list(range(5)); w = 0.36
    ax.bar([i - w/2 for i in x], tf_cum, width=w, color=B["teal"], label="Option B — trade finance (profit, 20%/yr, rolled)", zorder=3)
    ax.bar([i + w/2 for i in x], eq_cum, width=w, color=B["navy"], label="Option A — equity (dividends + Year-5 exit)", zorder=3)
    for i in x:
        ax.text(i - w/2, tf_cum[i] + 40_000, m(tf_cum[i]), ha="center", fontsize=9.5, color=B["teal"], fontweight="bold")
        ax.text(i + w/2, eq_cum[i] + 40_000, m(eq_cum[i]), ha="center", fontsize=9.5, color=B["navy"], fontweight="bold")
    ax.axhline(amt, color=B["gold"], linewidth=1.2, linestyle="--", zorder=2)
    ax.text(-0.45, amt + 50_000, f"Capital invested {m(amt)}", color=B["gold"], fontsize=9.5)
    ax.set_xticks(x); ax.set_xticklabels(YRS)
    style(ax); ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"${v/1e6:.1f}M" if v else "0"))
    ax.set_ylim(0, max(eq_cum) * 1.15); ax.yaxis.set_major_locator(MultipleLocator(500_000))
    title(ax, "Two ways in: steady 20% a year, or ownership upside",
          f"Cumulative cash back on USD 1.0M · Option B also returns the capital itself · Option A illustrative at {m(M.VALUATION_POST)} post-money")
    ax.legend(loc="upper left", frameon=False, fontsize=9.5)
    save(fig, "investor_options.png")

# 5. Ownership ---------------------------------------------------------------
def chart_ownership():
    fig, ax = plt.subplots(figsize=(9, 3.4))
    names = [p[0].split(" —")[0].replace(" / founding partner", " (founding)") for p in M.PARTNERS][::-1]
    vals = [p[1] for p in M.PARTNERS][::-1]
    cols = [B["navy"] if v >= 0.5 else (B["gold"] if "OjO" in n else B["teal"]) for n, v in zip(names, vals)]
    ax.barh(names, vals, color=cols, height=0.55, zorder=3)
    for i, v in enumerate(vals):
        ax.text(v + 0.01, i, f"{v*100:.0f}%", va="center", fontsize=11, fontweight="bold")
    style(ax, ygrid=False, xgrid=True)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v*100:.0f}%"))
    ax.set_xlim(0, 0.75)
    title(ax, "NORCO Egypt partners — OjOMoney at 15%",
          "Share of Egypt net profit, before any new equity · OjOMoney runs all sales")
    save(fig, "ownership.png")

# 6. Competitor price per kWh -------------------------------------------------
def chart_prices():
    rows = sorted(M.BATTERY_COMPETITORS, key=lambda r: r[2] / r[3])
    names = [r[0] for r in rows]; perkwh = [r[2] / r[3] for r in rows]
    cols = [B["gold"] if "NORCO" in n else B["grid"] if "Grey" in n else B["teal"] for n in names]
    fig, ax = plt.subplots(figsize=(9, 4.0))
    ax.barh(names, perkwh, color=cols, height=0.55, zorder=3)
    for i, v in enumerate(perkwh):
        ax.text(v + 6, i, f"${v:,.0f}", va="center", fontsize=10.5, fontweight="bold" if "NORCO" in names[i] else "normal")
    style(ax, ygrid=False, xgrid=True)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"${v:,.0f}"))
    ax.set_xlim(0, max(perkwh) * 1.18)
    title(ax, "Priced inside the tier-1 band — and the only one installed",
          "USD per kWh, ~5 kWh home battery · NORCO = cash-client price incl. VAT, installation & delivery")
    save(fig, "battery_prices.png")

# 7. Month-by-month cash: why USD 1.0M is enough ------------------------------
def chart_cash():
    fig, ax = plt.subplots(figsize=(9, 4.4))
    months = list(range(1, 19))
    with_raise = M.CASH_M[:18]
    raw, c = [], 0.0
    for v in M._flow0[:18]:
        c += v; raw.append(c)
    ax.axhline(0, color=B["muted"], linewidth=0.8)
    ax.fill_between(months, raw, 0, where=[v < 0 for v in raw], color=B["orange"], alpha=0.15, zorder=1)
    ax.plot(months, raw, color=B["orange"], linewidth=2, label="Without outside money", zorder=3)
    ax.plot(months, with_raise, color=B["teal"], linewidth=2.4, label="With USD 1.0M (0.75M now + 0.25M at month 6), after profit payouts", zorder=4)
    lo = min(raw); lom = raw.index(lo) + 1
    ax.annotate(f"Lowest point −{m(-lo)} (month {lom})", xy=(lom, lo), xytext=(lom + 1.2, lo - 230_000),
                fontsize=9.5, color=B["orange"], arrowprops=dict(arrowstyle="-", color=B["orange"], lw=0.8))
    style(ax); ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: ("−" if v < 0 else "") + f"${abs(v)/1e6:.1f}M" if v else "0"))
    ax.set_xlabel("Month"); ax.set_xlim(1, 18); ax.set_ylim(-1_000_000, max(with_raise) * 1.25); ax.yaxis.set_major_locator(MultipleLocator(500_000))
    title(ax, "Outside money needed: under USD 1M, not USD 3.5M",
          "Group cash by month, first 18 months · sales money is reused for the next order · first order already paid")
    ax.legend(loc="upper left", frameon=False, fontsize=9.5)
    save(fig, "cash_curve.png")

if __name__ == "__main__":
    chart_revenue_channel(); chart_profit(); chart_waterfall()
    chart_options(); chart_ownership(); chart_prices(); chart_cash()
