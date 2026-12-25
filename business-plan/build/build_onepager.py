# -*- coding: utf-8 -*-
"""One-page investor infographic (A4): KPI tiles + four charts, English and Arabic. Static (PDF/PNG)."""
import os
import model as M

HERE = os.path.dirname(os.path.abspath(__file__))
BLUE, GOLD, GREEN = "#2a78d6", "#d08c22", "#1baf7a"           # validated categorical slots (light surface)
NAVY, INK, MUTED, GRID = "#0f2942", "#1a1a19", "#5c5b57", "#e6e6e2"
YRS = [2027, 2028, 2029, 2030, 2031]
PA = M.PA

def money(v, ar=False):
    if abs(v) >= 1e6: s = f"{v/1e6:.1f}M"
    else: s = f"{v/1e3:.0f}K"
    return f"${s}"

def grouped_bars(series, labels, w=360, h=262, ref=None, ref_label="", fmt=money, ar=False, label_idx=None):
    """series: [(name, color, values)], single y-axis from 0. Values labelled above each bar."""
    pad_l, pad_r, pad_t, pad_b = 8, 8, 22, 26
    vmax = max(max(v) for _, _, v in series + ([("", "", [ref])] if ref else [])) * 1.18
    pw, ph = w - pad_l - pad_r, h - pad_t - pad_b
    n, k = len(labels), len(series)
    gw = pw / n; bw = min(26, (gw - 14) / k)
    y = lambda v: pad_t + ph - ph * v / vmax
    out = [f'<svg viewBox="0 0 {w} {h}" width="100%" xmlns="http://www.w3.org/2000/svg" direction="ltr">']
    for frac in (0.25, 0.5, 0.75):
        yy = pad_t + ph * (1 - frac)
        out.append(f'<line x1="{pad_l}" x2="{w-pad_r}" y1="{yy:.1f}" y2="{yy:.1f}" stroke="{GRID}" stroke-width="1"/>')
    out.append(f'<line x1="{pad_l}" x2="{w-pad_r}" y1="{pad_t+ph}" y2="{pad_t+ph}" stroke="#bdbcb6" stroke-width="1"/>')
    if ref:
        out.append(f'<line x1="{pad_l}" x2="{w-pad_r}" y1="{y(ref):.1f}" y2="{y(ref):.1f}" stroke="{MUTED}" stroke-width="1.2" stroke-dasharray="4 3"/>')
        out.append(f'<text x="{pad_l+2}" y="{y(ref)-5:.1f}" font-size="9.5" fill="{MUTED}" font-weight="600">{ref_label}</text>')
    for i, lab in enumerate(labels):
        gx = pad_l + gw * i + (gw - (bw * k + 2 * (k - 1))) / 2
        for j, (_, col, vals) in enumerate(series):
            v = vals[i]; x = gx + j * (bw + 2); top = y(v); hh = pad_t + ph - top
            r = min(4, hh / 2)
            out.append(f'<path d="M{x:.1f},{pad_t+ph} V{top+r:.1f} Q{x:.1f},{top:.1f} {x+r:.1f},{top:.1f} H{x+bw-r:.1f} '
                       f'Q{x+bw:.1f},{top:.1f} {x+bw:.1f},{top+r:.1f} V{pad_t+ph} Z" fill="{col}"/>')
            if label_idx is None or i in label_idx:
                out.append(f'<text x="{x+bw/2:.1f}" y="{top-4:.1f}" font-size="{8.5 if k > 1 else 10}" text-anchor="middle" '
                           f'fill="{INK}" font-weight="600">{fmt(v)}</text>')
        out.append(f'<text x="{pad_l+gw*i+gw/2:.1f}" y="{h-8}" font-size="10" text-anchor="middle" fill="{MUTED}">{lab}</text>')
    out.append("</svg>")
    return "".join(out)

def stacked_bar(parts, w=360, h=60):
    tot = sum(v for _, _, v in parts); x = 0; out = [f'<svg viewBox="0 0 {w} {h}" width="100%" xmlns="http://www.w3.org/2000/svg" direction="ltr">']
    for i, (_, col, v) in enumerate(parts):
        ww = w * v / tot - (2 if i < len(parts) - 1 else 0)
        out.append(f'<rect x="{x:.1f}" y="6" width="{max(ww,1):.1f}" height="30" rx="4" fill="{col}"/>')
        if ww > 46:
            out.append(f'<text x="{x+ww/2:.1f}" y="26" font-size="11" text-anchor="middle" fill="#fff" font-weight="700">{v/tot*100:.0f}%</text>')
        x += ww + 2
    out.append("</svg>"); return "".join(out)

def build(lang):
    AR = lang == "ar"
    T = TXT[lang]
    rev = PA["group_revenue"]; np_ = PA["group_np"]
    c1 = grouped_bars([(T["rev"], BLUE, rev), (T["np"], GOLD, np_)], YRS)
    mkt = [m["tam"] for m in M.MARKET]
    c2 = grouped_bars([(T["mkt"], BLUE, mkt)], YRS, fmt=lambda v: f"${v/1e9:.1f}B")
    c3 = grouped_bars([(T["opt_a"], BLUE, M.OPT_A_CUM), (T["opt_b"], GOLD, M.OPT_B_CUM)], YRS, ref=M.BUDGET, ref_label=T["ref"], label_idx={4})
    uof = [(T["u1"], BLUE, M.USE_OF_FUNDS[0][1]), (T["u2"], GOLD, M.USE_OF_FUNDS[1][1]), (T["u3"], GREEN, M.USE_OF_FUNDS[2][1] + M.USE_OF_FUNDS[3][1])]
    c4 = stacked_bar([uof[2], uof[0], uof[1]])
    mix = stacked_bar([(T["m1"], BLUE, 70), (T["m2"], GOLD, 20), (T["m3"], GREEN, 10)])
    def legend(items):
        return '<div class="lg">' + "".join(f'<span><i style="background:{c}"></i>{n}</span>' for n, c in items) + "</div>"
    def uof_keys():
        return '<div class="keys">' + "".join(f'<div><i style="background:{c}"></i><b>${v/1e3:,.0f}K</b> {n}</div>' for n, c, v in [uof[2], uof[0], uof[1]]) + "</div>"
    kpis = [(f"${M.BUDGET/1e3:.0f}K", T["k1"]), (f"{M.INV_PAYOUTS[0]/M.BUDGET*100:.0f}%", T["k2"]), (f"${sum(np_)/1e6:.1f}M", T["k3"]),
            (f"{M.RET_A['rec']['moic']:.1f}×", T["k4"]), (str(2027 + M.INV_PAYBACK_YEAR), T["k5"])]
    font = "'Cairo','Noto Sans Arabic',Tahoma,sans-serif" if AR else "'Inter','Helvetica Neue',Arial,sans-serif"
    fonts = ("https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700;800&display=swap" if AR
             else "https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&display=swap")
    html = f"""<!doctype html><html lang="{lang}" {'dir="rtl"' if AR else ''}><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{T['title_tag']}</title>
<link rel="stylesheet" href="{fonts}">
<style>
@page {{ size: A4; margin: 0; }}
*{{box-sizing:border-box}} body{{margin:0;background:#fff;color:{INK};font-family:{font};-webkit-print-color-adjust:exact;print-color-adjust:exact}}
.page{{width:794px;height:1123px;margin:0 auto;display:flex;flex-direction:column;overflow:hidden}}
.hero{{background:{NAVY};color:#fff;padding:26px 34px 20px}}
.brand{{font-size:12px;letter-spacing:.18em;text-transform:uppercase;color:#e7b45a;font-weight:700}}
h1{{font-size:{30 if AR else 29}px;line-height:1.15;margin:8px 0 6px;font-weight:800}}
.sub{{font-size:13.5px;color:#c7d3de;line-height:1.45;max-width:640px}}
.kpis{{display:grid;grid-template-columns:repeat(5,1fr);gap:8px;margin-top:16px}}
.kpi{{background:rgba(255,255,255,.08);border-radius:10px;padding:10px 10px 9px}}
.kpi .v{{font-size:22px;font-weight:800;color:#fff;line-height:1}} .kpi .l{{font-size:10.5px;color:#c7d3de;margin-top:5px;line-height:1.3}}
.grid{{display:grid;grid-template-columns:1fr 1fr;gap:14px;padding:16px 26px 0;flex:1}}
.card{{border:1px solid #eceae4;border-radius:12px;padding:12px 14px 8px;background:#fff}}
.card h3{{margin:0;font-size:14px;color:{NAVY};font-weight:800}} .card p.c{{margin:3px 0 4px;font-size:10.5px;color:{MUTED};line-height:1.35}}
.lg{{display:flex;gap:12px;font-size:10px;color:{MUTED};margin:2px 0}} .lg i,.keys i{{display:inline-block;width:9px;height:9px;border-radius:2px;margin-inline-end:5px;vertical-align:-1px}}
.keys{{font-size:10px;color:{MUTED};line-height:1.55}} .keys b{{color:{INK}}}
.wide{{grid-column:1 / span 2;display:grid;grid-template-columns:1fr 1fr;gap:18px}}
.foot{{margin:12px 26px 18px;padding:11px 14px;border-radius:10px;background:#fbf4e6;border:1px solid #f0dcb6;font-size:11px;line-height:1.45;color:#5a4317}}
.foot b{{color:{NAVY}}} .fine{{font-size:9px;color:{MUTED};text-align:center;margin:-8px 0 10px}}
</style></head><body><div class="page">
<div class="hero"><div class="brand">{T['brand']}</div><h1>{T['h1']}</h1><div class="sub">{T['sub']}</div>
<div class="kpis">{''.join(f'<div class="kpi"><div class="v"><span dir="ltr">{v}</span></div><div class="l">{l}</div></div>' for v, l in kpis)}</div></div>
<div class="grid">
<div class="card"><h3>{T['c1h']}</h3><p class="c">{T['c1p']}</p>{legend([(T['rev'], BLUE), (T['np'], GOLD)])}{c1}</div>
<div class="card"><h3>{T['c2h']}</h3><p class="c">{T['c2p']}</p>{c2}</div>
<div class="card"><h3>{T['c3h']}</h3><p class="c">{T['c3p']}</p>{legend([(T['opt_a'], BLUE), (T['opt_b'], GOLD)])}{c3}</div>
<div class="card"><h3>{T['c4h']}</h3><p class="c">{T['c4p']}</p>{c4}{uof_keys()}
<h3 style="margin-top:12px">{T['c5h']}</h3><p class="c">{T['c5p']}</p>{mix}<div class="keys"><div><i style="background:{BLUE}"></i><b>70%</b> {T['m1']}</div><div><i style="background:{GOLD}"></i><b>20%</b> {T['m2']}</div><div><i style="background:{GREEN}"></i><b>10%</b> {T['m3']}</div></div></div>
</div>
<div class="foot">{T['foot']}</div><div class="fine">{T['fine']}</div>
</div></body></html>"""
    out = os.path.join(HERE, "..", f"NORCO_Investor_OnePager{'_AR' if AR else ''}.html")
    open(out, "w", encoding="utf-8").write(html); print("written", out)

A, MOIC = M.RET_A["rec"], M.RET_A["rec"]["moic"]
mk0, mk4 = M.MARKET[0], M.MARKET[4]
TXT = {
 "en": dict(
    title_tag="NORCO Egypt investor one-pager", brand="NORCO Egypt · Haier Energy / Vestwoods",
    h1="Powering Egypt's homes and shops with Haier-group batteries",
    sub=f"Lithium batteries and inverters, installed and sold through Raya, wholesale buyers and our own showroom. "
        f"The founders have already invested ${M.FOUNDERS_INVESTED/1e3:,.0f}K; the first container is paid and on its way.",
    k1="investment sought (Dec 2026 – Feb 2027)", k2="paid to the investor in Year 1 (2027)", k3="profit after tax over five years",
    k4="money back over five years with 30% of the company", k5="investor repaid from the profit share",
    rev="Revenue", np="Profit after tax",
    c1h="Revenue and profit grow every year", c1p="USD, 2027–2031 · containers a year: " + ", ".join(f"{v:g}" for v in PA["cont_sold"]),
    mkt="Egypt battery market", c2h="A market growing about 18% a year",
    c2p=f"Egypt battery market, USD. NORCO's segment (home & business storage) grows from ${mk0['sam']/1e6:.0f}M to ${mk4['sam']/1e6:.0f}M; NORCO needs only {mk0['share_sam']*100:.0f}–{mk4['share_sam']*100:.0f}% of it.",
    opt_a="A: 30% of the company", opt_b="B: fixed 20% a year", ref=f"${M.BUDGET/1e3:,.0f}K invested",
    c3h=f"Two ways to invest ${M.BUDGET:,.0f}", c3p=f"What the investor has received by the end of each year. A: at least 20% (${M.INV_PAYOUTS[0]/1e3:,.0f}K) in 2027, about {A['irr']*100:.0f}% a year, and keeps 30% after 2031 (2031 includes the stake at 5× profit). B: ${M.OPT_B_INTEREST/1e3:,.0f}K a year and the ${M.BUDGET/1e3:,.0f}K back in 2031.",
    u1="set-up, incl. one car", u2="capital increase (stays in the bank)", u3=f"containers, working capital & ${M.CASH_RESERVE/1e3:,.0f}K reserve",
    c4h=f"Where the ${M.BUDGET:,.0f} goes", c4p="Every 2027 container is paid in full on delivery.",
    m1="Raya — cash on delivery", m2="Wholesale — 60 days", m3="Retail — cash",
    c5h="90% of sales are paid in cash", c5p="Share of units by channel.",
    foot=("<b>These are minimum sales.</b> The plan counts only residential and commercial customers — homes, shops and offices. "
          "Industrial customers and telecom sites are an additional line of sales, not included in these figures."),
    fine="USD at EGP 65 per dollar · NORCO Egypt business plan, December 2026 · terms subject to a signed agreement"),
 "ar": dict(
    title_tag="نوركو مصر — صفحة المستثمر", brand="نوركو مصر · Haier Energy / Vestwoods",
    h1="طاقة موثوقة لمنازل ومحلات مصر من مجموعة هاير",
    sub=f"بطاريات ليثيوم وإنفرترات مع التركيب، تُباع عبر راية ومشتري الجملة ومعرضنا. "
        f"استثمر المؤسسون بالفعل {M.FOUNDERS_INVESTED/1e3:,.0f} ألف دولار، والحاوية الأولى مدفوعة وفي الطريق.",
    k1="الاستثمار المطلوب (ديسمبر 2026 – فبراير 2027)", k2="تُدفع للمستثمر في السنة الأولى (2027)", k3="صافي الربح خلال خمس سنوات",
    k4="ضعف المبلغ خلال خمس سنوات مقابل 30% من الشركة", k5="استرداد المستثمر من حصة الأرباح",
    rev="الإيرادات", np="صافي الربح",
    c1h="الإيرادات والأرباح تنمو كل عام", c1p="بالدولار، 2027–2031 · الحاويات سنوياً: " + "، ".join(f"{v:g}" for v in PA["cont_sold"]),
    mkt="سوق البطاريات في مصر", c2h="سوق ينمو نحو 18% سنوياً",
    c2p=f"سوق البطاريات في مصر بالدولار. وتنمو شريحة نوركو (تخزين المنازل والشركات) من {mk0['sam']/1e6:.0f} إلى {mk4['sam']/1e6:.0f} مليون دولار، ولا تحتاج نوركو إلا إلى {mk0['share_sam']*100:.0f}–{mk4['share_sam']*100:.0f}% منها.",
    opt_a="(أ): 30% من الشركة", opt_b="(ب): 20% سنوياً ثابتة", ref=f"{M.BUDGET/1e3:,.0f} ألف دولار مستثمرة",
    c3h=f"طريقتان لاستثمار {M.BUDGET:,.0f} دولار", c3p=f"ما يحصل عليه المستثمر حتى نهاية كل سنة. (أ): 20% على الأقل ({M.INV_PAYOUTS[0]/1e3:,.0f} ألف دولار) في 2027، ونحو {A['irr']*100:.0f}% سنوياً، ويحتفظ بحصة 30% بعد 2031 (تشمل 2031 قيمة الحصة بخمسة أضعاف الربح). (ب): {M.OPT_B_INTEREST/1e3:,.0f} ألف دولار سنوياً واسترداد {M.BUDGET/1e3:,.0f} ألف دولار في 2031.",
    u1="التأسيس، شاملاً سيارة واحدة", u2="زيادة رأس المال (تبقى في البنك)", u3=f"الحاويات ورأس المال العامل واحتياطي {M.CASH_RESERVE/1e3:,.0f} ألف دولار",
    c4h=f"أين تذهب الـ {M.BUDGET:,.0f} دولار", c4p="تُدفع كل حاوية في 2027 بالكامل عند التسليم.",
    m1="راية — نقداً عند التسليم", m2="الجملة — 60 يوماً", m3="التجزئة — نقداً",
    c5h="90% من المبيعات تُدفع نقداً", c5p="حصة الوحدات حسب القناة.",
    foot=("<b>هذه هي المبيعات في حدها الأدنى.</b> تحتسب الخطة العملاء السكنيين والتجاريين فقط — المنازل والمحلات والمكاتب. "
          "أما العملاء الصناعيون ومواقع الاتصالات فهم خط مبيعات إضافي غير مدرج في هذه الأرقام."),
    fine="بالدولار بسعر 65 جنيهاً للدولار · خطة عمل نوركو مصر، ديسمبر 2026 · الشروط رهن اتفاق موقّع"),
}

if __name__ == "__main__":
    build("en"); build("ar")
