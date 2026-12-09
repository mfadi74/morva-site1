# -*- coding: utf-8 -*-
"""Generate the NORCO investor brief v9 (standalone HTML; PDF is a Chromium print of it)."""
import base64, os
import model as M

HERE = os.path.dirname(__file__)
ASSETS = os.path.join(HERE, "..", "assets")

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
PA, PB = M.PA, M.PB
RA = M.RET_A["rec"]
def tr(cells, cls=""):
    c = f' class="{cls}"' if cls else ""
    return f"<tr{c}>" + "".join(f"<td>{x}</td>" for x in cells) + "</tr>"
pl_rows = "".join([
    tr(["Egypt revenue", *[k(v) for v in PA["net_revenue"]]]),
    tr(["Export revenue (Sudan, Algeria, Libya)", *[k(v) for v in PA["exp_rev_total"]]]),
    tr(["After-sales service revenue", *[k(v) for v in PA["service_rev"]]]),
    tr(["Project revenue", *[k(v) for v in PA["group_revenue"]]], "tot"),
    tr(["Egypt net profit", *[k(v) for v in PA["egypt_np"]]]),
    tr(["NOR CO UAE net profit (mark-up + exports)", *[k(v) for v in PA["uae_np"]]]),
    tr(["Project net profit after tax", *[k(v) for v in PA["group_np"]]], "tot"),
    tr(["Cash at year end", *[k(M.SIM_A["cash"][12*y+11]) for y in range(5)]]),
])
val_rows = "".join([
    tr(["Cost: what founders have put in", "$" + k(M.PRE_MONEY_COST), f"{M.SHARE_COST*100:.1f}%"]),
    tr(["Earnings: 4 × Year-2 profit", "$" + k(M.PRE_MONEY_EARN), f"{M.SHARE_EARN*100:.1f}%"]),
    tr(["Suggested: midpoint", "$" + k(M.PRE_MONEY_REC), f"{M.SHARE_REC*100:.1f}%"], "tot"),
])
tf_rows = "".join(tr(["$" + k(a), k(a * 0.1), k(a * 0.2)]) for a in (250000, 500000, 750000, M.FACILITY_B))
preop_rows = "".join([
    tr(["Spending before launch (showroom, licences, staff, branding)", k(M.PRE_OP_TOTAL)]),
    tr([f"First shipment at UAE price (${M.FIRST_ORDER_CIF:,} CIF Egypt + 35%)", k(M.FIRST_ORDER_UAE_PRICE)]),
    tr(["Customs & handling, first shipment", k(M.FIRST_ORDER_CUSTOMS)]),
    tr(["Founders' invested capital", k(M.FOUNDERS_INVESTED)], "tot"),
])

BODY = f"""
<div class="brief">

  <header class="hero">
    <div class="wrap">
      <div class="brand">NORCO<small>EGYPT &nbsp;&middot;&nbsp; UAE</small></div>
      <div class="tag" style="margin-top:22px">
        <span>Vestwoods (Haier Energy) battery storage</span>
        <span>Egypt &middot; Sudan &middot; Algeria &middot; Libya</span>
        <span>${M.FOUNDERS_INVESTED/1e3:,.0f}K already invested by founders</span>
      </div>
      <h1>Battery storage, installed and serviced,<br>across four markets.</h1>
      <p class="lede">NORCO sells Vestwoods lithium batteries and inverters in Egypt, installed and delivered, and
      wholesale to Sudan, Algeria and Libya. The plan grows revenue from
      <b style="color:#fff">${PA['group_revenue'][0]/1e6:.1f}M to ${PA['group_revenue'][4]/1e6:.1f}M a year</b> and earns
      <b style="color:#fff">${sum(PA['group_np'])/1e6:.1f}M after tax</b> over five years.</p>
      <div class="askbox">
        <div>
          <div class="lbl">Scenario A &middot; Full budget</div>
          <div class="big num">${M.BUDGET_A/1e6:.2f}M</div>
          <div class="sub">for {M.SHARE_REC*100:.1f}% of the project &middot; {RA['irr']*100:.0f}% IRR</div>
        </div>
        <div class="divider"></div>
        <div>
          <div class="lbl">Scenario B &middot; Order finance</div>
          <div class="big num">${M.FACILITY_B/1e3:,.0f}K</div>
          <div class="sub">10% after 6 months &middot; 20% after one year</div>
        </div>
        <div class="divider"></div>
        <div>
          <div class="lbl">Funding need</div>
          <div class="big num">${M.NEED_A_RAW/1e3:,.0f}K</div>
          <div class="sub">lowest cash point, month {M.NEED_A_MONTH} (no outside money)</div>
        </div>
      </div>
    </div>
  </header>

  <div class="kpis">
    <div class="kpi"><div class="v num">${sum(PA['group_revenue'])/1e6:.1f}M</div><div class="l">5-yr revenue</div></div>
    <div class="kpi"><div class="v num">${sum(PA['group_np'])/1e6:.1f}M</div><div class="l">5-yr net profit</div></div>
    <div class="kpi"><div class="v num">4</div><div class="l">markets</div></div>
    <div class="kpi"><div class="v num">65%</div><div class="l">of Egypt units paid on delivery</div></div>
  </div>

  <section class="band">
    <div class="wrap">
      <div class="eyebrow">Why invest</div>
      <h2 class="sec">Founders invested first; buyers mostly pay in advance</h2>
      <div class="why">
        <div class="item"><div class="h"><b>Already</b> invested</div>
          <p>${M.FOUNDERS_INVESTED:,.0f} so far: showroom, licences, the first shipment and its customs. That money
          counts towards the founders' share.</p></div>
        <div class="item"><div class="h"><b>Safe</b> payment terms</div>
          <p>Egyptian cash clients pay on delivery; Sudan pays 50% in advance; Algeria by LC before shipment;
          Libya in advance.</p></div>
        <div class="item"><div class="h"><b>Service</b> as well as sales</div>
          <p>An in-house service team sells maintenance contracts on installed systems and pays for itself from Year 2.</p></div>
      </div>
      <div class="tscroll"><table class="t"><tr><th>Founders' invested capital</th><th>USD</th></tr>{preop_rows}</table></div>
      <div class="figrid" style="margin-top:22px">
        <figure class="chart"><img alt="Revenue by stream" src="{CH['revenue_streams.png']}">
          <figcaption>Egypt per the founder's v11 economics; exports wholesale through NOR CO UAE.</figcaption></figure>
        <figure class="chart"><img alt="Profit after tax" src="{CH['profit_trend.png']}">
          <figcaption>Project profit after tax, Scenario A.</figcaption></figure>
      </div>
    </div>
  </section>

  <section class="band alt">
    <div class="wrap">
      <div class="eyebrow">Market check</div>
      <h2 class="sec">How NORCO's prices compare in Egypt</h2>
      <p class="sec-lead">Prices found online and on social media (Ultra Solar Egypt list of 27 Nov 2026, Solar Market Egypt,
      Power Shop EG) show comparable batteries and 20 kW inverters at about half of NORCO's v11 price.</p>
      <div class="figrid">
        <figure class="chart full"><img alt="Market price comparison" src="{CH['market_prices.png']}">
          <figcaption>Market: box price. NORCO: cash-client price less EGP 14,000 for installation and delivery.</figcaption></figure>
      </div>
      <div class="alert">The plan keeps the v11 prices. Egypt stays profitable with prices up to about
      {M.BREAKEVEN_PRICE_CUT*100:.0f}% lower. Before scaling, NORCO will negotiate Vestwoods prices, review the UAE price layers on
      Egypt sales, use a planning exchange rate closer to the bank rate, and lead with multi-branch and project clients
      who value installation and service.</div>
    </div>
  </section>

  <section class="band">
    <div class="wrap">
      <div class="eyebrow">Funding need</div>
      <h2 class="sec">A budget sized month by month</h2>
      <p class="sec-lead">With Year-1 orders paid in advance, cash is lowest in month {M.NEED_A_MONTH} at about
      ${M.NEED_A_RAW/1e3:,.0f}K. Vestwoods credit from month 13 and export advances then let the business fund itself.</p>
      <div class="figrid">
        <figure class="chart"><img alt="Cash by month" src="{CH['cash_curve.png']}">
          <figcaption>Group cash, first 24 months, under each scenario.</figcaption></figure>
        <figure class="chart"><img alt="Use of funds" src="{CH['use_of_funds.png']}">
          <figcaption>How the ${M.BUDGET_A/1e6:.2f}M Scenario A budget is used.</figcaption></figure>
      </div>
    </div>
  </section>

  <section class="band alt">
    <div class="wrap">
      <div class="eyebrow">The offer</div>
      <h2 class="sec">Two scenarios</h2>
      <div class="why two">
        <div class="offer">
          <div class="eyebrow">Scenario A</div><h3>Full budget for a share</h3>
          <div class="big num">${M.BUDGET_A/1e6:.2f}M &rarr; {M.SHARE_REC*100:.1f}%</div>
          <p>The investor funds the whole project (Egypt, three export markets, after-sales unit, marketing, set-up).
          The share depends on how the project is valued before the investment; the founders' ${M.FOUNDERS_INVESTED/1e3:,.0f}K counts.</p>
          <ul><li>{RA['irr']*100:.0f}% a year (IRR), {RA['moic']:.1f}&times; over five years</li>
          <li>Share of profits paid each year, plus sale of the stake after Year 5</li></ul>
          <div class="tscroll"><table class="t"><tr><th>Valuation</th><th>Value before</th><th>Investor share</th></tr>{val_rows}</table></div>
        </div>
        <div class="offer b">
          <div class="eyebrow" style="color:var(--teal)">Scenario B</div><h3>Order finance</h3>
          <div class="big num">${M.FACILITY_B/1e3:,.0f}K at 10% / 6 months</div>
          <p>The investor pays for the orders NORCO cannot yet cover from its own sales, as in NORCO's arrangement with
          Mr. Rashed Al Yafi. No shares; partners fund the ${M.SETUP_TOTAL/1e3:,.0f}K set-up.</p>
          <ul><li>20% after one year; ${M.TF_RETURN_TOTAL/1e3:,.0f}K over 24 months</li>
          <li>Capital returned at month {M.REPAY_B}, or rolled for more cycles</li></ul>
          <div class="tscroll"><table class="t"><tr><th>Amount</th><th>After 6 months</th><th>After 12 months</th></tr>{tf_rows}</table></div>
        </div>
      </div>
      <div class="figrid" style="margin-top:22px">
        <figure class="chart"><img alt="Investor returns" src="{CH['investor_returns.png']}">
          <figcaption>What each investor receives, cumulative.</figcaption></figure>
        <figure class="chart"><img alt="Ownership" src="{CH['ownership.png']}">
          <figcaption>Partners' shares today and after Scenario A at the suggested value.</figcaption></figure>
      </div>
    </div>
  </section>

  <section class="band">
    <div class="wrap">
      <div class="eyebrow">The numbers</div>
      <h2 class="sec">Five-year plan (Scenario A)</h2>
      <div class="tscroll"><table class="t"><tr><th>USD</th>{''.join(f'<th>{y}</th>' for y in M.YEARS)}</tr>{pl_rows}</table></div>
      <p class="note">Points to confirm: prices vs market; first shipment valued at the UAE price; export volumes and margins from
      earlier plans; Vestwoods credit from month 13; maintenance-contract take-up; valuation subject to a shareholders' agreement.</p>
    </div>
  </section>

  <section class="cta">
    <div class="wrap">
      <div class="eyebrow" style="color:var(--gold2)">Next step</div>
      <h2 class="serif">Choose a scenario and NORCO will issue a term sheet</h2>
      <p>The full business plan (24 pages) and the 18-sheet financial workbook are available on request.</p>
      <p class="contact">Fadi Jannan &middot; Chairman &amp; CEO, NOR CO General Trading &nbsp;&middot;&nbsp; www.norcotrading.com</p>
    </div>
  </section>

  <div class="foot">NORCO &middot; Haier Energy / Vestwoods Investment Proposal &middot; Version 9.2, December 2026 &middot; plan starts February 2027 &middot; Strictly Private &amp; Confidential</div>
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
frag = STYLE + BODY
with open(os.path.join(HERE, "..", "NORCO_Vestwoods_Investor_Brief.fragment.html"), "w") as f:
    f.write(frag)
standalone = ("<!doctype html><html lang=\"en\"><head><meta charset=\"utf-8\">"
              "<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">"
              "<title>NORCO Investment Proposal</title>"
              "<style>body{margin:0}</style>" + STYLE + "</head><body>" + BODY + "</body></html>")
with open(os.path.join(HERE, "..", "NORCO_Vestwoods_Investor_Brief.html"), "w") as f:
    f.write(standalone)
print("Wrote NORCO_Vestwoods_Investor_Brief.html and .fragment.html")

