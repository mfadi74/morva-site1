# -*- coding: utf-8 -*-
"""Generate the NORCO investor brief v10 (standalone HTML; PDF is a Chromium print of it)."""
import base64, os
import model as M
from i18n import tr as T, AR

HERE = os.path.dirname(__file__)
ASSETS = os.path.join(HERE, "..", "assets_ar" if AR else "assets")

def data_uri(name):
    with open(os.path.join(ASSETS, name), "rb") as f:
        return "data:image/png;base64," + base64.b64encode(f.read()).decode()


CH = {n: data_uri(n) for n in [
    "revenue_streams.png", "profit_trend.png", "order_waterfall.png", "cash_curve.png",
    "use_of_funds.png", "market_prices.png", "investor_returns.png", "ownership.png"]}

EXTRA_CSS = """
<style>
  .why.two{grid-template-columns:1fr 1fr;}
  .why.two > *, .figrid > *{min-width:0;}
  .offer{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:24px;box-shadow:var(--shadow);
    border-top:5px solid var(--gold);}
  .offer.b{border-top-color:var(--teal);}
  .offer h3{font-size:22px;margin:4px 0 6px;color:var(--ink);}
  .offer .big{font-family:Georgia,serif;font-size:28px;font-weight:700;color:var(--ink);line-height:1.15;margin:8px 0;}
  .offer p{color:var(--muted);font-size:14.5px;margin:0 0 10px;}
  .offer ul{margin:6px 0 0;padding-left:18px;color:var(--ink);font-size:14.5px;}
  .offer li{margin-bottom:4px;}
  table.t{width:100%;border-collapse:collapse;font-size:14px;margin-top:14px;font-variant-numeric:tabular-nums;}
  table.t th{background:var(--navy);color:#fff;text-align:right;padding:8px 10px;font-weight:600;}
  table.t th:first-child,table.t td:first-child{text-align:left;}
  table.t td{padding:7px 10px;border-bottom:1px solid var(--line);text-align:right;color:var(--ink);}
  table.t tr.tot td{font-weight:700;background:rgba(200,137,42,.10);}
  .tscroll{overflow-x:auto;}
  .note{font-size:13px;color:var(--muted);margin-top:10px;}
  .alert{border-left:5px solid var(--gold);background:var(--card);border-radius:10px;padding:16px 20px;margin-top:18px;
    box-shadow:var(--shadow);color:var(--ink);font-size:15px;}
  @media(max-width:760px){ .why.two{grid-template-columns:1fr;} }
  @media print{ .offer,.alert{box-shadow:none;break-inside:avoid;} .tscroll{overflow:visible;} table.t{font-size:10.5px;}
    table.t th,table.t td{padding:5px 5px;} }
</style>
"""

def k(v): return f"{v:,.0f}"
PA = M.PA
RA = M.RET_A["rec"]
SR = M.SH
def tr(cells, cls=""):
    c = f' class="{cls}"' if cls else ""
    return f"<tr{c}>" + "".join(f"<td>{x}</td>" for x in cells) + "</tr>"
pl_rows = "".join([
    tr(["Containers sold", *[f"{v:g}" for v in PA["cont_sold"]]]),
    tr(["Egypt revenue", *[k(v) for v in PA["net_revenue"]]]),
    tr(["Total revenue", *[k(v) for v in PA["group_revenue"]]], "tot"),
    tr(["Net profit after tax", *[k(v) for v in PA["group_np"]]], "tot"),
    tr(["Cash at year end", *[k(M.SIM_A["cash"][12*y+11]) for y in range(5)]]),
])
val_rows = "".join([
    tr(["Cost: money already invested", "$" + k(M.PRE_COST), f"{SR['cost']['inv']*100:.0f}%"]),
    tr(["Profit: 4 × Year-2 profit", "$" + k(M.PRE_EARN), f"{SR['earn']['inv']*100:.0f}%"]),
    tr(["Agreed offer", "$" + k(round(M.PRE_REC, -4)), f"{SR['rec']['inv']*100:.0f}%"], "tot"),
])
cap_rows = "".join(tr([n.replace(" / founding partner", "").split(" (")[0], f"{v*100:.0f}%"]) for n, v in M.CAP_TABLE)
preop_rows = "".join(tr([n.split(" (")[0].replace(" — table above", ""), k(v)]) for n, v in M.FOUNDERS_CAPITAL) + \
    tr(["Total already invested", k(M.FOUNDERS_INVESTED)], "tot")

BODY = f"""
<div class="brief">

  <header class="hero">
    <div class="wrap">
      <div class="brand">NORCO<small>EGYPT</small></div>
      <div class="tag" style="margin-top:22px">
        <span>Vestwoods (Haier Energy) battery storage</span>
        <span>Egypt &middot; 2027&ndash;2031</span>
        <span>${M.FOUNDERS_INVESTED/1e3:,.0f}K already invested by founders</span>
      </div>
      <h1>Battery storage for Egypt,<br>installed and delivered.</h1>
      <p class="lede">NORCO sells Vestwoods lithium batteries and inverters in Egypt, installed and delivered. A container
      arrives every two months, one at a time at first, growing to {PA['cont_sold'][4]:.0f} containers a year, taking revenue from
      <b style="color:#fff">${PA['group_revenue'][0]/1e6:.1f}M to ${PA['group_revenue'][4]/1e6:.1f}M a year</b> and earning
      <b style="color:#fff">${sum(PA['group_np'])/1e6:.1f}M after tax</b> over five years. The investor's 30% profit share repays the
      ${M.BUDGET_A/1e3:,.0f}K by {2027 + M.INV_PAYBACK_YEAR}, within four years.</p>
      <div class="askbox">
        <div>
          <div class="lbl">The investment &middot; Dec 2026 – Feb 2027</div>
          <div class="big num">${M.BUDGET_A/1e3:,.0f}K</div>
          <div class="sub">for {M.SHARE_REC*100:.0f}% of NORCO Egypt (new shares)</div>
        </div>
        <div class="divider"></div>
        <div>
          <div class="lbl">Expected return</div>
          <div class="big num">{RA['irr']*100:.0f}% a year</div>
          <div class="sub">{RA['moic']:.1f}&times; the money over five years</div>
        </div>
        <div class="divider"></div>
        <div>
          <div class="lbl">Already invested</div>
          <div class="big num">${M.FOUNDERS_INVESTED/1e3:,.0f}K</div>
          <div class="sub">first shipment, customs &amp; handling, CRM, social media, after-sales system, showroom, licences</div>
        </div>
      </div>
    </div>
  </header>

  <div class="kpis">
    <div class="kpi"><div class="v num">${sum(PA['group_revenue'])/1e6:.1f}M</div><div class="l">5-yr revenue</div></div>
    <div class="kpi"><div class="v num">${sum(PA['group_np'])/1e6:.1f}M</div><div class="l">5-yr net profit</div></div>
    <div class="kpi"><div class="v num">{M.FOUNDERS_INVESTED/(M.FOUNDERS_INVESTED+M.BUDGET_A)*100:.0f}%</div><div class="l">of the money comes from founders</div></div>
    <div class="kpi"><div class="v num">{2027 + M.INV_PAYBACK_YEAR}</div><div class="l">investor repaid from profit share (Year 4)</div></div>
  </div>

  <section class="band">
    <div class="wrap">
      <div class="eyebrow">Why invest</div>
      <h2 class="sec">Founders invested first; a lean team sells through Egypt's retail chains</h2>
      <div class="why">
        <div class="item"><div class="h"><b>Already</b> invested</div>
          <p>${M.FOUNDERS_INVESTED:,.0f}: the first container of stock paid and on its way (mid-January 2027), NORCO's own CRM,
          social media and after-sales system, the 6th October showroom and licences. That money counts in the company's value.</p></div>
        <div class="item"><div class="h"><b>Retail</b> chains</div>
          <p>70% through Raya (62 branches, cash on delivery), 20% wholesale to dealers, showrooms and B2B clients on
          60-day credit, 10% retail. A team of seven; installation by a contractor; accounting and after-sales by OjOMoney.</p></div>
        <div class="item"><div class="h"><b>Low</b> import costs</div>
          <p>From the second container NORCO imports in its own name: 5% duty on batteries, 0% on inverters, 1.5% handling,
          VAT recovered. A container every two months: one at a time, two from November 2028, three from November 2030.</p></div>
      </div>
      <div class="tscroll"><table class="t"><tr><th>Already invested by the founders</th><th>USD</th></tr>{preop_rows}</table></div>
      <div class="figrid" style="margin-top:22px">
        <figure class="chart"><img alt="Revenue by channel" src="{CH['revenue_streams.png']}">
          <figcaption>Egypt revenue by channel, at the new price list.</figcaption></figure>
        <figure class="chart"><img alt="Profit after tax" src="{CH['profit_trend.png']}">
          <figcaption>NORCO Egypt profit after 22.5% corporate tax.</figcaption></figure>
      </div>
    </div>
  </section>

  <section class="band alt">
    <div class="wrap">
      <div class="eyebrow">Market check</div>
      <h2 class="sec">How NORCO's prices compare in Egypt</h2>
      <p class="sec-lead">Prices found online and on social media (Ultra Solar Egypt list of 27 Nov 2026, Solar Market Egypt,
      Power Shop EG) show NORCO's batteries and 20 kW inverter at {M.MARKET_RANGE} the price of comparable products.</p>
      <div class="figrid">
        <figure class="chart full"><img alt="Market price comparison" src="{CH['market_prices.png']}">
          <figcaption>Market: box price. NORCO: cash-client price less EGP 14,000 for installation and delivery.</figcaption></figure>
      </div>
      <div class="alert">The plan uses NORCO's new price list. Egypt stays profitable with prices up to about
      {M.BREAKEVEN_PRICE_CUT*100:.0f}% lower. Supplier prices cannot be negotiated, so the plan keeps them as they are; NORCO competes on a Haier-group brand,
      installation, availability in Raya and instalments.</div>
    </div>
  </section>

  <section class="band">
    <div class="wrap">
      <div class="eyebrow">The investment</div>
      <h2 class="sec">Checked month by month</h2>
      <p class="sec-lead">Each container sells within two months and pays for the next, even though 2027 containers are paid in full on delivery.
      The investment arrives as ${M.INVEST_SCHEDULE[0][1]/1e3:,.0f}K in December 2026 and ${M.INVEST_SCHEDULE[1][1]/1e3:,.0f}K in early February 2027; it pays in the
      capital increase to EGP 2,000,000, set-up and the two cars (bought in February, after the second payment), and cash never falls below ${M.CASH_A_LOW/1e3:,.0f}K.</p>
      <div class="figrid">
        <figure class="chart"><img alt="Cash by month" src="{CH['cash_curve.png']}">
          <figcaption>Group cash, first 24 months, with and without the investment.</figcaption></figure>
        <figure class="chart"><img alt="Use of funds" src="{CH['use_of_funds.png']}">
          <figcaption>How the ${M.BUDGET_A/1e3:,.0f}K is used.</figcaption></figure>
      </div>
    </div>
  </section>

  <section class="band alt">
    <div class="wrap">
      <div class="eyebrow">The offer</div>
      <h2 class="sec">New shares in NORCO Egypt</h2>
      <div class="why two">
        <div class="offer">
          <div class="eyebrow">The investor</div><h3>${M.BUDGET_A/1e3:,.0f}K for {M.SHARE_REC*100:.0f}%</h3>
          <p>The share depends on the company's value before the investment. NORCO offers {M.SHARE_REC*100:.0f}%, between a value based on the money
          already invested and one based on four times Year-2 profit.</p>
          <ul><li>{RA['irr']*100:.0f}% a year (IRR), {RA['moic']:.1f}&times; over five years</li>
          <li>Share of profits paid each year, plus sale of the stake after Year 5</li></ul>
          <div class="tscroll"><table class="t"><tr><th>Valuation</th><th>Value before</th><th>Investor share</th></tr>{val_rows}</table></div>
        </div>
        <div class="offer b">
          <div class="eyebrow" style="color:var(--teal)">After the investment</div><h3>Who owns NORCO Egypt</h3>
          <p>Shares after the investment are as agreed by the partners. OjOMoney holds no shares: it is a service provider
          paid 2% of the B2B sales it signs.</p>
          <div class="tscroll"><table class="t"><tr><th>Shareholder</th><th>Share</th></tr>{cap_rows}</table></div>
        </div>
      </div>
      <div class="figrid" style="margin-top:22px">
        <figure class="chart"><img alt="Investor returns" src="{CH['investor_returns.png']}">
          <figcaption>What the investor receives, cumulative.</figcaption></figure>
        <figure class="chart"><img alt="Ownership" src="{CH['ownership.png']}">
          <figcaption>Shares today and after the investor.</figcaption></figure>
      </div>
    </div>
  </section>

  <section class="band">
    <div class="wrap">
      <div class="eyebrow">The numbers</div>
      <h2 class="sec">Five-year plan</h2>
      <div class="tscroll"><table class="t"><tr><th>USD</th>{''.join(f'<th>{y}</th>' for y in M.YEARS)}</tr>{pl_rows}</table></div>
      <p class="note">Points to confirm: prices vs market; supplier terms from 2028 (20% at order, 80% 60 days later) to be signed; rents until leases are signed; valuation subject to a shareholders' agreement.</p>
    </div>
  </section>

  <section class="cta">
    <div class="wrap">
      <div class="eyebrow" style="color:var(--gold2)">Next step</div>
      <h2 class="serif">Agree the term sheet before the end of December 2026</h2>
      <p>The full business plan and the 20-sheet financial workbook are available on request.</p>
      <p class="contact">NORCO Egypt (Norco Trade and Export) &middot; 6th October City, Giza &nbsp;&middot;&nbsp; www.norcotrading.com</p>
    </div>
  </section>

  <div class="foot">NORCO &middot; Haier Energy / Vestwoods Investment Proposal &middot; Version 12, December 2026 &middot; NORCO Egypt only &middot; Strictly Private &amp; Confidential</div>
</div>
"""


STYLE = """
<style>
  :root{
    --navy:#0f2942; --navy2:#163a5c; --gold:#c8892a; --gold2:#e0a94a;
    --teal:#0f6e6a; --blue:#2a78d6; --aqua:#1baf7a;
    --surface:#f6f5f1; --card:#ffffff; --ink:#17242f; --muted:#5c6b77;
    --line:#e4e6e0; --hero-ink:#eaf1f7; --hero-mute:#9fb6c9;
    --shadow:0 1px 2px rgba(15,41,66,.06),0 8px 28px rgba(15,41,66,.07);
  }
  @media (prefers-color-scheme:dark){
    :root:not([data-theme="light"]){
      --surface:#0b141d; --card:#122232; --ink:#e9eef2; --muted:#9db0bd;
      --line:#233543; --shadow:0 1px 2px rgba(0,0,0,.4),0 10px 30px rgba(0,0,0,.35);
    }
  }
  :root[data-theme="dark"]{
    --surface:#0b141d; --card:#122232; --ink:#e9eef2; --muted:#9db0bd;
    --line:#233543; --shadow:0 1px 2px rgba(0,0,0,.4),0 10px 30px rgba(0,0,0,.35);
  }
  *{box-sizing:border-box}
  .brief{background:var(--surface);color:var(--ink);
    font-family:-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;
    line-height:1.55;font-size:16px;-webkit-font-smoothing:antialiased;}
  .brief h1,.brief h2,.brief h3,.brief .serif{
    font-family:Georgia,"Iowan Old Style","Times New Roman",serif;
    text-wrap:balance;letter-spacing:-.01em;}
  .wrap{max-width:1000px;margin:0 auto;padding:0 28px;}
  .num{font-variant-numeric:tabular-nums;}
  .eyebrow{font-family:-apple-system,"Segoe UI",sans-serif;text-transform:uppercase;
    letter-spacing:.16em;font-size:12px;font-weight:700;color:var(--gold);}
  .hero{background:linear-gradient(160deg,#0f2942 0%,#173d5f 100%);color:var(--hero-ink);
    padding:0;overflow:hidden;position:relative;}
  .hero .wrap{padding:58px 28px 46px;position:relative;z-index:1;}
  .hero .brand{font-family:Georgia,serif;font-size:34px;font-weight:700;letter-spacing:.02em;color:#fff;}
  .hero .brand small{display:block;font-size:12px;letter-spacing:.30em;color:var(--gold2);
    font-family:-apple-system,sans-serif;font-weight:700;margin-top:4px;}
  .hero h1{font-size:clamp(30px,5vw,50px);line-height:1.05;margin:26px 0 14px;color:#fff;font-weight:700;}
  .hero p.lede{font-size:19px;color:var(--hero-ink);max-width:62ch;margin:0 0 30px;}
  .hero .tag{display:inline-flex;gap:8px;flex-wrap:wrap;margin-bottom:8px;}
  .hero .tag span{background:rgba(255,255,255,.09);border:1px solid rgba(255,255,255,.16);
    color:var(--hero-ink);padding:5px 13px;border-radius:999px;font-size:13px;font-weight:600;}
  .askbox{display:flex;flex-wrap:wrap;align-items:center;gap:22px;
    background:rgba(255,255,255,.06);border:1px solid rgba(224,169,74,.4);
    border-radius:14px;padding:20px 24px;margin-top:6px;}
  .askbox .big{font-family:Georgia,serif;font-size:40px;font-weight:700;color:#fff;line-height:1;}
  .askbox .lbl{font-size:13px;color:var(--gold2);text-transform:uppercase;letter-spacing:.12em;font-weight:700;}
  .askbox .sub{font-size:14px;color:var(--hero-mute);}
  .askbox .divider{width:1px;align-self:stretch;background:rgba(255,255,255,.15);}
  .kpis{display:grid;grid-template-columns:repeat(4,1fr);gap:0;background:var(--navy);}
  .kpi{padding:26px 22px;text-align:center;border-right:1px solid rgba(255,255,255,.09);}
  .kpi:last-child{border-right:none;}
  .kpi .v{font-family:Georgia,serif;font-size:30px;font-weight:700;color:#fff;line-height:1;}
  .kpi .l{font-size:12px;color:var(--hero-mute);text-transform:uppercase;letter-spacing:.09em;margin-top:8px;font-weight:600;}
  section.band{padding:52px 0;}
  section.band.alt{background:var(--card);border-top:1px solid var(--line);border-bottom:1px solid var(--line);}
  h2.sec{font-size:29px;margin:0 0 6px;color:var(--ink);font-weight:700;}
  .sec-lead{color:var(--muted);font-size:17px;margin:0 0 30px;max-width:66ch;}
  .figrid{display:grid;grid-template-columns:1fr 1fr;gap:22px;}
  figure.chart{margin:0;background:#fff;border:1px solid var(--line);border-radius:14px;
    padding:16px 16px 10px;box-shadow:var(--shadow);}
  figure.chart img{width:100%;height:auto;display:block;}
  figure.chart figcaption{font-size:13px;color:#5c6b77;margin-top:8px;padding:0 4px 4px;}
  .full{grid-column:1/-1;}
  .why{display:grid;grid-template-columns:repeat(3,1fr);gap:20px;}
  .why .item{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:22px;box-shadow:var(--shadow);}
  .why .item .h{font-family:Georgia,serif;font-weight:700;font-size:18px;color:var(--ink);margin-bottom:6px;}
  .why .item .h b{color:var(--gold);}
  .why .item p{color:var(--muted);font-size:14.5px;margin:0;}
  .mkts{display:grid;grid-template-columns:repeat(4,1fr);gap:16px;}
  .mkt{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:20px;box-shadow:var(--shadow);
    position:relative;overflow:hidden;}
  .mkt::before{content:"";position:absolute;left:0;top:0;bottom:0;width:5px;}
  .mkt.e::before{background:var(--blue);} .mkt.s::before{background:var(--aqua);}
  .mkt.a::before{background:var(--gold);} .mkt.l::before{background:var(--orange,#eb6834);}
  .mkt h3{font-size:18px;margin:2px 0 6px;color:var(--ink);}
  .mkt p{color:var(--muted);font-size:13.5px;margin:0 0 12px;}
  .mkt .n{font-family:Georgia,serif;font-size:19px;font-weight:700;color:var(--ink);}
  .mkt .c{font-size:11.5px;color:var(--muted);text-transform:uppercase;letter-spacing:.05em;}
  .timeline{display:grid;grid-template-columns:repeat(5,1fr);gap:14px;}
  .phase{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:18px 16px;box-shadow:var(--shadow);}
  .phase .p{font-size:12px;font-weight:700;color:var(--gold);text-transform:uppercase;letter-spacing:.08em;}
  .phase .t{font-family:Georgia,serif;font-weight:700;font-size:17px;color:var(--ink);margin:2px 0 8px;}
  .phase p{font-size:13px;color:var(--muted);margin:0;}
  .cta{background:linear-gradient(160deg,#0f2942,#173d5f);color:#fff;text-align:center;padding:56px 0;}
  .cta h2{font-size:32px;color:#fff;margin:0 0 12px;}
  .cta p{color:var(--hero-ink);max-width:66ch;margin:0 auto 22px;font-size:17px;}
  .cta .contact{color:var(--gold2);font-size:15px;font-weight:600;}
  .foot{background:var(--navy);color:var(--hero-mute);text-align:center;padding:22px;font-size:12.5px;
    border-top:1px solid rgba(255,255,255,.08);}
  @media(max-width:760px){
    .kpis{grid-template-columns:repeat(2,1fr);} .kpi:nth-child(2n){border-right:none;}
    .figrid,.why,.timeline,.mkts{grid-template-columns:1fr;}
    .askbox .divider{display:none;}
  }
  @media print{
    .brief{font-size:12px;} section.band{padding:26px 0;} .hero .wrap{padding:34px 28px 30px;}
    figure.chart,.why .item,.phase,.mkt,.askbox{box-shadow:none;break-inside:avoid;}
  }
</style>
"""


STYLE = STYLE + EXTRA_CSS
SUFFIX = "_AR" if AR else ""
if AR or os.environ.get("NORCO_EXTRACT"):
    from rtl_html import translate_html, RTL_CSS
    BODY = translate_html(BODY, T)
    if AR:
        STYLE = STYLE + RTL_CSS
frag = STYLE + BODY
with open(os.path.join(HERE, "..", f"NORCO_Vestwoods_Investor_Brief{SUFFIX}.fragment.html"), "w") as f:
    f.write(frag)
HTML_ATTRS = 'lang="ar"' if AR else 'lang="en"'   # RTL is set on .brief (a dir="rtl" root breaks scaled PDF printing)
standalone = ("<!doctype html><html " + HTML_ATTRS + "><head><meta charset=\"utf-8\">"
              "<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">"
              f"<title>{T('NORCO Investment Proposal')}</title>"
              "<style>body{margin:0}</style>" + STYLE + "</head><body>" + BODY + "</body></html>")
with open(os.path.join(HERE, "..", f"NORCO_Vestwoods_Investor_Brief{SUFFIX}.html"), "w") as f:
    f.write(standalone)
print(f"Wrote NORCO_Vestwoods_Investor_Brief{SUFFIX}.html and .fragment.html")

