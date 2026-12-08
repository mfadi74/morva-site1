# -*- coding: utf-8 -*-
"""Generate the NORCO Vestwoods investor brief: standalone HTML + artifact fragment v8, built on the v11 pricing model."""
import base64, os
import model as M

HERE = os.path.dirname(__file__)
ASSETS = os.path.join(HERE, "..", "assets")

def data_uri(name):
    with open(os.path.join(ASSETS, name), "rb") as f:
        return "data:image/png;base64," + base64.b64encode(f.read()).decode()


CH = {n: data_uri(n) for n in [
    "revenue_by_channel.png", "profit_trend.png", "order_waterfall.png",
    "investor_options.png", "ownership.png", "battery_prices.png", "cash_curve.png"]}

EXTRA_CSS = """
<style>
  .why.two{grid-template-columns:1fr 1fr;}
  .why.two > *, .figrid > *{min-width:0;}
  .offer{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:24px;box-shadow:var(--shadow);
    border-top:5px solid var(--gold);}
  .offer.b{border-top-color:var(--teal);}
  .offer h3{font-size:22px;margin:4px 0 6px;color:var(--ink);}
  .offer .big{font-family:Georgia,serif;font-size:30px;font-weight:700;color:var(--ink);line-height:1.1;margin:8px 0;}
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
  @media(max-width:760px){ .why.two{grid-template-columns:1fr;} }
  @media print{ .offer{box-shadow:none;break-inside:avoid;} .tscroll{overflow:visible;} table.t{font-size:10.5px;} table.t th,table.t td{padding:5px 5px;} }
</style>
"""

def k(v): return f"{v:,.0f}"
EQ = M.equity_return(M.RAISE)
pl_rows = "".join(
    "<tr" + (' class="tot"' if tot else '') + f"><td>{lab}</td>" + "".join(f"<td>{k(v)}</td>" for v in vals) + "</tr>"
    for lab, vals, tot in [
        ("Containers ordered", M.CONT_ORDERED, False),
        ("Net revenue", M.REV, False),
        ("Gross contribution", M.GROSS_CONTRIB, False),
        ("Egypt net profit (after 22.5% tax)", M.EGYPT_NP, False),
        ("NOR CO UAE net profit", M.UAE_NP, False),
        ("Group net profit after tax", M.GROUP_NP, True),
    ])
eq_rows = "".join(
    f"<tr><td>${k(a)}</td><td>{M.equity_return(a)['pct']*100:.1f}%</td><td>{k(sum(M.equity_return(a)['div']))}</td>"
    f"<td>{k(M.equity_return(a)['terminal'])}</td><td>{M.equity_return(a)['irr']*100:.1f}%</td><td>{M.equity_return(a)['moic']:.2f}x</td></tr>"
    for a in M.EQUITY_TICKETS)
tf_rows = "".join(
    f"<tr><td>${k(a)}</td><td>{k(a*M.TF_RATE_6MO)}</td><td>{k(a*M.TF_RATE_12MO)}</td></tr>" for a in M.TF_TICKETS)

BODY = f"""
<div class="brief">

  <header class="hero">
    <div class="wrap">
      <div class="brand">NORCO<small>EGYPT &nbsp;&middot;&nbsp; UAE</small></div>
      <div class="tag" style="margin-top:22px">
        <span>Vestwoods (Haier Energy) battery storage</span>
        <span>Installed &amp; delivered in Egypt</span>
        <span>First order already paid</span>
      </div>
      <h1>Battery storage for Egypt,<br>installed and paid for in cash.</h1>
      <p class="lede">NORCO sells Vestwoods lithium batteries and inverters in Egypt through multi-branch
      cash clients, wholesale dealers and its own showrooms. The plan grows sales from
      <b style="color:#fff">${M.REV[0]/1e6:.1f}M to ${M.REV[4]/1e6:.1f}M a year</b> and earns
      <b style="color:#fff">${M.GROUP_5YR/1e6:.1f}M of profit after tax</b> over five years.
      The first order, about USD 400,000, has already been paid for.</p>
      <div class="askbox">
        <div>
          <div class="lbl">Option A &middot; Equity</div>
          <div class="big num">{EQ['irr']*100:.0f}%<span style="font-size:20px;color:var(--hero-mute)"> IRR &middot; {EQ['moic']:.1f}x</span></div>
          <div class="sub">a share of the company sized to the amount invested</div>
        </div>
        <div class="divider"></div>
        <div>
          <div class="lbl">Option B &middot; Trade finance</div>
          <div class="big num">10% <span style="font-size:20px;color:var(--hero-mute)">/ 6 months</span></div>
          <div class="sub">or 20% after one year &middot; money returned each cycle</div>
        </div>
        <div class="divider"></div>
        <div>
          <div class="lbl">Amount sought</div>
          <div class="big num">$1.0M</div>
          <div class="sub">$750K at signing + $250K at month 6</div>
        </div>
      </div>
    </div>
  </header>

  <div class="kpis">
    <div class="kpi"><div class="v num">${M.REV_5YR/1e6:.1f}M</div><div class="l">5-yr net revenue</div></div>
    <div class="kpi"><div class="v num">${M.GROUP_5YR/1e6:.1f}M</div><div class="l">5-yr net profit</div></div>
    <div class="kpi"><div class="v num">{M.GROSS_CONTRIB[1]/M.REV[1]*100:.1f}%</div><div class="l">contribution margin</div></div>
    <div class="kpi"><div class="v num">65%</div><div class="l">of units sold for cash</div></div>
  </div>

  <section class="band">
    <div class="wrap">
      <div class="eyebrow">Why invest</div>
      <h2 class="sec">A simple business that makes money on every order</h2>
      <p class="sec-lead">Each order is three containers of 1,116 units. It brings in $1.75M of sales and
      $362K of Egypt profit before tax, after the goods, installation, delivery, warranty cover and the
      10% return to the investor who funds the stock.</p>
      <div class="why">
        <div class="item"><div class="h"><b>Already</b> under way</div>
          <p>The first order (PO NORCO-IC-2026-001, about USD 400,000) was paid for with NORCO's own money
          before any outside investment.</p></div>
        <div class="item"><div class="h"><b>Mostly</b> cash sales</div>
          <p>Cash clients with up to 250 branches take 65% of units and pay on delivery, so most of the
          money comes back within weeks.</p></div>
        <div class="item"><div class="h"><b>Sales run by</b> a partner</div>
          <p>OjOMoney runs all sales in return for a share of the profit (12&ndash;15%, shown at 15%),
          not a commission, so it earns only when NORCO does.</p></div>
      </div>
      <div class="figrid" style="margin-top:22px">
        <figure class="chart full"><img alt="Profit on one order" src="{CH['order_waterfall.png']}">
          <figcaption>Figures for one regular order. They match the founder's v11 pricing and cost model exactly.</figcaption></figure>
      </div>
    </div>
  </section>

  <section class="band">
    <div class="wrap">
      <div class="eyebrow">Funding need</div>
      <h2 class="sec">A modest raise, checked month by month</h2>
      <p class="sec-lead">Sales money pays for the next order, and only the real cash cost counts (about $963K of each
      $1.18M order leaves NORCO). The lowest cash point with no outside money is about ${M.FUNDING_NEED_BASE/1e3:,.0f}K;
      in a slow-sales case it is about ${M.FUNDING_NEED_STRESS/1e3:,.0f}K. $1.0M covers both, with a cushion.</p>
      <div class="figrid">
        <figure class="chart full"><img alt="Group cash by month" src="{CH['cash_curve.png']}">
          <figcaption>Orange: no outside money. Teal: with $1.0M, after paying the investor, taxes and profit to the owners.
          Lowest cash with the raise: ${M.CASH_LOW/1e3:,.0f}K.</figcaption></figure>
      </div>
    </div>
  </section>

  <section class="band alt">
    <div class="wrap">
      <div class="eyebrow">The offer</div>
      <h2 class="sec">Two ways to invest</h2>
      <p class="sec-lead">Up to $1.0M in total: $750K at signing and $250K at month 6. Choose either option, or combine them.</p>
      <div class="why two">
        <div class="offer">
          <div class="eyebrow">Option A</div><h3>Equity</h3>
          <div class="big num">{EQ['pct']*100:.1f}% for $1.0M</div>
          <p>Buy a share of NORCO Egypt. The share depends on the amount invested, at a suggested company value
          of ${M.VALUATION_POST/1e6:.1f}M after the investment (about 5&times; NORCO Egypt's Year-2 profit).</p>
          <ul><li>A share of every year's profit after tax</li>
          <li>Sale of the stake from Year 5 (5&times; that year's profit)</li>
          <li>{EQ['irr']*100:.0f}% a year (IRR), {EQ['moic']:.1f}&times; your money over 5 years</li></ul>
          <div class="tscroll"><table class="t"><tr><th>Amount</th><th>Share</th><th>Profit share</th><th>Sale of stake</th><th>IRR</th><th>Multiple</th></tr>{eq_rows}</table></div>
        </div>
        <div class="offer b">
          <div class="eyebrow" style="color:var(--teal)">Option B</div><h3>Trade finance</h3>
          <div class="big num">10% in 6 months &middot; 20% in a year</div>
          <p>Pay for import orders and get your money back plus 10% after six months, or 20% if you leave it in
          for a year. This is the same arrangement NORCO has with Mr. Rashed Al Yafi.</p>
          <ul><li>Built into every order's price; far more than the $200K a year owed on $1.0M</li>
          <li>Linked to a specific order and secured on the stock</li>
          <li>No shares and no dilution; renew or withdraw every 6 months</li></ul>
          <div class="tscroll"><table class="t"><tr><th>Amount invested</th><th>After 6 months</th><th>After 12 months</th></tr>{tf_rows}</table></div>
        </div>
      </div>
      <div class="figrid" style="margin-top:22px">
        <figure class="chart full"><img alt="Cash returned under each option" src="{CH['investor_options.png']}">
          <figcaption>Cash returned on $1.0M. Option B also returns the $1.0M itself. Option A uses the
          suggested ${M.VALUATION_POST/1e6:.1f}M company value and is for discussion.</figcaption></figure>
      </div>
    </div>
  </section>

  <section class="band">
    <div class="wrap">
      <div class="eyebrow">The numbers</div>
      <h2 class="sec">Five-year plan</h2>
      <p class="sec-lead">Profit per container comes from the founder's v11 model at 65 EGP/USD. Containers ordered
      grow 12 &rarr; 18 &rarr; 21 &rarr; 24 &rarr; 27 a year, and revenue is counted when units sell. Egypt corporate
      tax of 22.5% is included.</p>
      <div class="figrid">
        <figure class="chart"><img alt="Revenue by channel" src="{CH['revenue_by_channel.png']}">
          <figcaption>Cash clients bring in most of the revenue in every year.</figcaption></figure>
        <figure class="chart"><img alt="Net profit after tax" src="{CH['profit_trend.png']}">
          <figcaption>Group net profit after tax grows from ${M.GROUP_NP[0]/1e6:.1f}M to ${M.GROUP_NP[4]/1e6:.1f}M.</figcaption></figure>
      </div>
      <div class="tscroll"><table class="t"><tr><th>USD</th>{''.join(f'<th>{y}</th>' for y in M.YEARS)}</tr>{pl_rows}</table></div>
    </div>
  </section>

  <section class="band alt">
    <div class="wrap">
      <div class="eyebrow">Partners &amp; market</div>
      <h2 class="sec">Partners who are paid from profit, and a clear price position</h2>
      <div class="figrid">
        <figure class="chart"><img alt="Partner shares" src="{CH['ownership.png']}">
          <figcaption>NORCO Egypt partners before any new investor joins. An equity investor reduces each share
          in proportion; a trade-finance investor takes no shares.</figcaption></figure>
        <figure class="chart"><img alt="Price per kWh comparison" src="{CH['battery_prices.png']}">
          <figcaption>NORCO's price includes VAT, installation and delivery. Competitor prices are indicative,
          for the box only.</figcaption></figure>
      </div>
      <p class="note">Points still to confirm: the company value and partner shares need a signed shareholders'
      agreement; rent for the 5th Settlement site is estimated; the order plan and 4-month sell-through are this plan's assumptions.</p>
    </div>
  </section>

  <section class="cta">
    <div class="wrap">
      <div class="eyebrow" style="color:var(--gold2)">Next step</div>
      <h2 class="serif">Fund the next order, or own part of the company</h2>
      <p>The next three-container order is ready to place. Choose Option A, Option B or both, and NORCO
      will issue a term sheet. The full business plan and financial workbook are available on request.</p>
      <p class="contact">Fadi Jannan &middot; Chairman &amp; CEO, NOR CO General Trading &nbsp;&middot;&nbsp; www.norcotrading.com</p>
    </div>
  </section>

  <div class="foot">NORCO &middot; Haier Energy / Vestwoods Investment Proposal &middot; Version 8.0, December 2026 &middot; Strictly Private &amp; Confidential</div>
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

