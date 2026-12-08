# -*- coding: utf-8 -*-
"""Build the NORCO Haier Energy / Vestwoods Business Plan & Investment Proposal v8 (.docx) — v11 economics."""
import os
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import model as M

ASSETS = os.path.join(os.path.dirname(__file__), "..", "assets")
OUT = os.path.join(os.path.dirname(__file__), "..", "NORCO_Vestwoods_Business_Plan.docx")

NAVY = RGBColor(0x0F, 0x29, 0x42); TEAL = RGBColor(0x0F, 0x6E, 0x6A)
GOLD = RGBColor(0xC8, 0x89, 0x2A); INK = RGBColor(0x1A, 0x1A, 0x19)
MUTED = RGBColor(0x5C, 0x5B, 0x57); WHITE = RGBColor(0xFF, 0xFF, 0xFF)

doc = Document()
normal = doc.styles["Normal"]
normal.font.name = "Calibri"; normal.font.size = Pt(10.5)
normal.font.color.rgb = INK
normal.paragraph_format.space_after = Pt(6)
normal.paragraph_format.line_spacing = 1.12

def shade(cell, hex_color):
    tcPr = cell._tc.get_or_add_tcPr()
    sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), hex_color)
    tcPr.append(sh)

def cell_margins(cell, top=60, bottom=60, left=110, right=110):
    tcPr = cell._tc.get_or_add_tcPr()
    m = OxmlElement("w:tcMar")
    for name, val in (("top", top), ("bottom", bottom), ("start", left), ("end", right)):
        e = OxmlElement(f"w:{name}"); e.set(qn("w:w"), str(val)); e.set(qn("w:type"), "dxa"); m.append(e)
    tcPr.append(m)

def no_borders(table):
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement(f"w:{edge}"); e.set(qn("w:val"), "none"); borders.append(e)
    table._tbl.tblPr.append(borders)

def hairline(table, color="D8DCE0"):
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement(f"w:{edge}")
        e.set(qn("w:val"), "single"); e.set(qn("w:sz"), "4")
        e.set(qn("w:space"), "0"); e.set(qn("w:color"), color)
        borders.append(e)
    table._tbl.tblPr.append(borders)

def run(p, text, size=10.5, bold=False, color=INK, italic=False):
    r = p.add_run(text)
    r.font.size = Pt(size); r.font.bold = bold; r.font.italic = italic
    r.font.color.rgb = color; r.font.name = "Calibri"
    return r

def para(text="", size=10.5, bold=False, color=INK, align=None, space_after=6, space_before=0, italic=False):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.space_before = Pt(space_before)
    if align: p.alignment = align
    if text: run(p, text, size, bold, color, italic)
    return p

def h1(num, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(16); p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.keep_with_next = True
    run(p, f"{num}   ", 15, True, GOLD); run(p, text, 15, True, NAVY)
    pPr = p._p.get_or_add_pPr(); pbdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single"); bottom.set(qn("w:sz"), "6")
    bottom.set(qn("w:space"), "4"); bottom.set(qn("w:color"), "0F2942")
    pbdr.append(bottom); pPr.append(pbdr)
    return p

def h2(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(11); p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    run(p, text, 12, True, TEAL)
    return p

def bullet(text_runs, space_after=4):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.28)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.1
    run(p, "▪  ", 10.5, True, GOLD)
    if isinstance(text_runs, str): text_runs = [(text_runs, False)]
    for t, b in text_runs: run(p, t, 10.5, b, INK)
    return p

def add_chart(name, width=6.4, caption=None):
    doc.add_picture(os.path.join(ASSETS, name), width=Inches(width))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    if caption:
        para(caption, 8.5, False, MUTED, WD_ALIGN_PARAGRAPH.CENTER, space_after=10, italic=True)

def table(headers, rows, widths=None, zebra=True, total_row=False, align_right_from=1, font_size=9.5):
    t = doc.add_table(rows=1, cols=len(headers))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    hairline(t)
    for j, htext in enumerate(headers):
        c = t.rows[0].cells[j]; shade(c, "0F2942"); cell_margins(c)
        p = c.paragraphs[0]; p.paragraph_format.space_after = Pt(0)
        if j >= align_right_from: p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        run(p, str(htext), font_size, True, WHITE)
    for i, rowvals in enumerate(rows):
        cells = t.add_row().cells
        is_total = total_row and i == len(rows)-1
        for j, val in enumerate(rowvals):
            c = cells[j]; cell_margins(c)
            if is_total: shade(c, "E9EDF0")
            elif zebra and i % 2 == 1: shade(c, "F5F7F9")
            p = c.paragraphs[0]; p.paragraph_format.space_after = Pt(0)
            if j >= align_right_from: p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            run(p, str(val), font_size, bold=is_total, color=NAVY if is_total else INK)
    if widths:
        for j, w in enumerate(widths):
            for row_ in t.rows: row_.cells[j].width = Inches(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t

def kpi_band(items):
    t = doc.add_table(rows=2, cols=len(items)); t.alignment = WD_TABLE_ALIGNMENT.CENTER
    no_borders(t)
    for j, (val, label) in enumerate(items):
        cv, cl = t.rows[0].cells[j], t.rows[1].cells[j]
        shade(cv, "0F2942"); shade(cl, "0F2942")
        cell_margins(cv, top=90, bottom=10); cell_margins(cl, top=0, bottom=90)
        pv = cv.paragraphs[0]; pv.alignment = WD_ALIGN_PARAGRAPH.CENTER; pv.paragraph_format.space_after = Pt(0)
        run(pv, val, 16, True, WHITE)
        pl = cl.paragraphs[0]; pl.alignment = WD_ALIGN_PARAGRAPH.CENTER; pl.paragraph_format.space_after = Pt(0)
        run(pl, label, 8, False, RGBColor(0xC7, 0xD3, 0xDE))
    doc.add_paragraph().paragraph_format.space_after = Pt(4)

def K(v): return f"{v:,.0f}"
def MM(v): return f"${v/1e6:.2f}M"

def P(v): return f"{v*100:.1f}%"
def P0(v): return f"{v*100:.0f}%"
def KM(v): return f"${v/1e6:.1f}M"

EQ = M.equity_return(M.RAISE)
EQ_PCT = EQ["pct"]
SS = 1  # index of the run-rate year (Year 2)

# =====================================================================
# COVER
# =====================================================================
sec = doc.sections[0]
sec.top_margin = Inches(0.9); sec.bottom_margin = Inches(0.8)
sec.left_margin = Inches(0.9); sec.right_margin = Inches(0.9)

para(space_after=20)
t = doc.add_table(rows=1, cols=1); no_borders(t)
c = t.rows[0].cells[0]; shade(c, "0F2942"); cell_margins(c, 300, 300, 260, 260)
p = c.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after = Pt(0)
run(p, "NORCO", 42, True, WHITE)
p2 = c.add_paragraph(); p2.alignment = WD_ALIGN_PARAGRAPH.CENTER; p2.paragraph_format.space_after = Pt(0)
run(p2, "EGYPT  ·  UAE", 13, True, GOLD)
p3 = c.add_paragraph(); p3.alignment = WD_ALIGN_PARAGRAPH.CENTER
p3.paragraph_format.space_before = Pt(6); p3.paragraph_format.space_after = Pt(0)
run(p3, "Distributor of Vestwoods (Haier Energy) Lithium Battery Storage in Egypt", 10.5, False, RGBColor(0xC7, 0xD3, 0xDE))
para(space_after=22)
para("BUSINESS PLAN & INVESTMENT PROPOSAL", 20, True, NAVY, WD_ALIGN_PARAGRAPH.CENTER, space_after=6)
para("Five-Year Plan · 2027 – 2031", 13, False, TEAL, WD_ALIGN_PARAGRAPH.CENTER, space_after=20, italic=True)

t = doc.add_table(rows=1, cols=1); t.alignment = WD_TABLE_ALIGNMENT.CENTER
no_borders(t); c = t.rows[0].cells[0]; shade(c, "C8892A"); cell_margins(c, 140, 140, 200, 200)
p = c.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after = Pt(2)
run(p, "Two ways to invest in NORCO", 15, True, WHITE)
p2 = c.add_paragraph(); p2.alignment = WD_ALIGN_PARAGRAPH.CENTER; p2.paragraph_format.space_after = Pt(0)
run(p2, "Option A — Equity: an ownership share sized to the amount invested", 10.5, False, RGBColor(0xFF, 0xF4, 0xDF))
p3 = c.add_paragraph(); p3.alignment = WD_ALIGN_PARAGRAPH.CENTER; p3.paragraph_format.space_after = Pt(0)
run(p3, "Option B — Trade finance: 10% profit after 6 months, or 20% after one year", 10.5, False, RGBColor(0xFF, 0xF4, 0xDF))
para(space_after=22)
para("Prepared by  Fadi Jannan — Chairman & CEO, NOR CO General Trading", 10.5, True, INK, WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
para("Dubai, UAE  ·  Cairo, Egypt   |   www.norcotrading.com", 9.5, False, MUTED, WD_ALIGN_PARAGRAPH.CENTER, space_after=14)
para("December 2026  ·  Version 8.0  ·  Built on the v11 pricing & cost model  ·  Strictly Private & Confidential",
     9, True, MUTED, WD_ALIGN_PARAGRAPH.CENTER)
doc.add_page_break()

footer = sec.footer.paragraphs[0]; footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
run(footer, "NORCO  ·  Haier Energy / Vestwoods Business Plan & Investment Proposal  ·  Strictly Private & Confidential", 7.5, False, MUTED)

# =====================================================================
# 1. EXECUTIVE SUMMARY
# =====================================================================
h1("1", "Executive Summary")
para("NORCO imports Vestwoods (Haier Energy) lithium battery storage systems — home batteries, hybrid "
     "inverters and all-in-one power units — and sells them in Egypt, installed and delivered, through three "
     "channels: multi-branch cash clients, wholesale dealers and NORCO's own showrooms. NOR CO General "
     "Trading L.L.C. (Dubai, Meydan Free Zone) buys from Vestwoods and supplies NORCO Egypt, which sells "
     "to the market.", space_after=8)
para("The business is already moving. NORCO has placed and paid for its first order (about USD 400,000, "
     "purchase order NORCO-IC-2026-001) with its own money, and OjOMoney has offered to join as a partner "
     "and run the sales. To grow from one container an order to three, NORCO needs a modest amount of "
     f"outside money: USD 1.0M in total, USD 750,000 at signing and USD 250,000 at month 6. A month-by-month "
     f"cash plan shows the business needs about {MM(M.FUNDING_NEED_BASE)} at its lowest point, because money from "
     "each sale pays for the next order. The rest of the USD 1.0M is a safety cushion.", space_after=8)

kpi_band([(KM(M.REV_5YR), "5-YEAR NET REVENUE"), (KM(M.GROUP_5YR), "5-YEAR NET PROFIT (GROUP)"),
          ("$1.0M", "OUTSIDE MONEY NEEDED"), ("20% / yr", "TRADE-FINANCE RETURN")])

h2("Why invest in NORCO")
bullet([("A first order is already paid for. ", True), ("NORCO has put its own money into stock "
        "before asking anyone else to invest.", False)])
bullet([("Healthy profit on every unit. ", True), (f"Each order of 1,116 units brings in {MM(M.ORD['net_revenue'])} "
        f"of sales and {K(M.ORD['egypt_np_pretax'])} USD of Egypt profit before tax — "
        f"{P(M.ORD['egypt_np_pretax']/M.ORD['net_revenue'])} of sales. That is after delivery, installation, "
        "warranty cover and the 10% return to the people funding the stock.", False)])
bullet([("A small, safe funding need. ", True), (f"USD 1.0M covers the plan with about USD {K(M.CASH_LOW)} left "
        f"at the lowest point, and it still covers a slow-sales case (need about {MM(M.FUNDING_NEED_STRESS)}). "
        f"NORCO could repay it from its own cash from Year {M.TF_REPAY_FROM}.", False)])
bullet([("Most sales are paid in cash. ", True), ("Cash clients take 65% of units and pay when the goods arrive, "
        "so most of the money comes back quickly and bad debt is low.", False)])
bullet([("A strong product partner. ", True), ("Vestwoods is part of the Haier Energy group. NORCO adds what "
        "imported batteries usually lack in Egypt: installation, local stock and after-sales service.", False)])
bullet([("Sales are run by a partner who shares the profit. ", True), ("OjOMoney runs all sales in return for a "
        "share of the profit (12–15%, shown here at 15%), not a commission, so it only earns when NORCO does.", False)])

h2("The two offers at a glance")
table(["", "Option A — Equity", "Option B — Trade finance"], [
    ["What you get", "Ownership of NORCO Egypt, sized to the amount", "10% after 6 months, or 20% after 12 months"],
    ["Example: USD 1.0M", f"{P(EQ_PCT)} of the company · {EQ['irr']*100:.0f}% a year (IRR) · {EQ['moic']:.1f}x over 5 years",
     "USD 100,000 after 6 months, or USD 200,000 after 12 months"],
    ["Your money back", "Yearly profit share, plus the sale of the stake (Year 5)", "All of it, at the end of each cycle"],
    ["Risk", "Shares in the company's results", "Tied to a specific order; secured on the goods"],
    ["Suits", "Long-term partners who want a share of the growth", "Investors who want a fixed, short-term return"],
], widths=[1.2, 2.6, 2.6], align_right_from=9)

# =====================================================================
# 2. THE INVESTMENT CASE
# =====================================================================
h1("2", "The Investment Case")
para("These are the main reasons to invest, each with the risk that goes with it. Section 12 covers the risks in more detail.",
     space_after=8)
table(["Reason to invest", "Evidence", "What to watch"], [
    ["Demand is driven by need", "Power cuts in Egypt in 2023–24 and the national push for solar make home "
     "and business storage a practical need, not a luxury", "Fewer power cuts could slow homeowner demand; businesses and solar users still need storage"],
    ["Profit in every order", f"{P(M.ORD['gross_contrib']/M.ORD['net_revenue'])} of each order's sales is left after the "
     "goods, installation, delivery and warranty cover", "Exchange rate; protected by planning at 65 EGP/USD (banks ~54 in Nov 2026)"],
    ["Money comes back quickly", "65% of units go to cash clients who pay on delivery", "Cash-client agreements are still being signed"],
    ["Little overhead", f"Egypt running costs are about USD {K(M.EGYPT_OPEX[SS])} a year: two showrooms and a small team",
     "Rent for the 5th Settlement site is not final yet"],
    ["Partners share the profit", "OjOMoney, Mahmoud Sherif and Mohamad Higazi are paid from profit, not salaries or commissions",
     "Partner terms need a signed shareholders' agreement"],
    ["The founder has invested first", f"First order of about USD {K(M.FIRST_ORDER_USD)} already paid", "—"],
], widths=[1.5, 2.9, 2.2], align_right_from=9, font_size=9)

doc.add_page_break()
# =====================================================================
# 3. COMPANY, PARTNERS & OWNERSHIP
# =====================================================================
h1("3", "Company, Partners & Ownership")
h2("Two companies, each with its own job")
bullet([("NOR CO General Trading L.L.C. (UAE, Meydan Free Zone) — ", True), ("buys from Vestwoods in China, "
        "arranges shipping and supplies NORCO Egypt. It charges a 15% mark-up on the shipped cost (CIF), "
        "plus its running costs (2.5%) and the 10% return to whoever funded the stock. Chairman & CEO: Fadi Jannan.", False)])
bullet([("NORCO Egypt — ", True), ("brings the goods into Egypt, sells them through the three channels, "
        "and handles installation, delivery and after-sales. Its profit is shared among the partners below.", False)])
h2("Partners in NORCO Egypt")
para("OjOMoney has offered to join as a partner for a small share. With the first USD 400,000 order already paid, "
     "its share is set at 12–15% of the company; this plan uses 15% because OjOMoney runs all the sales. In the "
     "v11 model OjOMoney had 20% of profit; the 5 percentage points released go to the founding partner. "
     "No partner is paid a commission or a fee on sales; they are paid only from profit.", space_after=6)
rows = []
for name, share in M.PARTNERS:
    pp = M.partner_profit(share)
    rows.append([name, P0(share), K(pp[0]), K(pp[SS]), K(pp[4]), K(sum(pp))])
rows.append(["Total — Egypt net profit after tax", "100%", K(M.EGYPT_NP[0]), K(M.EGYPT_NP[SS]), K(M.EGYPT_NP[4]), K(M.NP_5YR)])
table(["Partner", "Share", "Year 1", "Year 2", "Year 5", "5-year total"], rows,
      widths=[2.5, 0.6, 0.85, 0.85, 0.85, 1.0], total_row=True)
add_chart("ownership.png", 6.0, "Partners' shares of NORCO Egypt's profit before any new investor joins. A new equity "
          "investor (Option A) reduces every share in proportion; a trade-finance investor (Option B) takes no shares.")
h2("Management team")
table(["Role", "Who / basis", "Monthly cost (EGP)"], [
    ["Chairman & CEO, NOR CO UAE", "Fadi Jannan", "UAE payroll"],
    ["CEO, NORCO Egypt (also manages cash-client accounts)", "To be appointed", "118,750"],
    ["Sales", "OjOMoney (partner, paid from profit)", "—"],
    ["Showroom manager — 6th October", "Existing showroom", "14,250"],
    ["Showroom manager — 5th Settlement", "New showroom", "21,375"],
    ["Executive assistant · Accountant · Sales executive", "Egypt team", "51,063"],
    ["External auditor", "Monthly retainer", "10,000"],
], widths=[3.0, 2.2, 1.4], font_size=9)
para("Salaries include employer social insurance (18.75%). Total Egypt running costs: EGP 317,438 a month "
     "(about USD 4,900), of which EGP 70,000 is estimated rent for the 5th Settlement site.", 8.5, False, MUTED, italic=True)

# =====================================================================
# 4. MARKET
# =====================================================================
h1("4", "The Market")
para("Egypt has three groups of buyers who need battery storage:", space_after=6)
bullet([("Homes and small shops — ", True), ("after the power cuts of 2023–24, families and shops want backup "
        "power that is quieter, cleaner and cheaper to run than a diesel or petrol generator.", False)])
bullet([("Solar users — ", True), ("Egypt is pushing for more renewable energy (a national target of 42% by 2030), "
        "and solar systems need batteries to store power for the evening.", False)])
bullet([("Businesses with many branches — ", True), ("chains with up to 250 branches need standard, reliable "
        "backup power at each site. These are NORCO's cash clients: they buy in volume, pay on delivery and want "
        "one supplier who also installs.", False)])
para("The main gap in the market is service. Most lithium batteries in Egypt are sold as a box, with no "
     "installation, no local spare parts and no one to call when something goes wrong. NORCO's prices "
     "include installation and delivery, and every sale carries a 1.5% provision for after-sales service.", space_after=8)

# =====================================================================
# 5. PRODUCTS & PRICING
# =====================================================================
h1("5", "Products & Pricing")
para("Each regular order contains the seven products below, three containers of 372 units each, with the same "
     "mix in every container. Prices are in EGP and include 14% VAT.", space_after=6)
table(["Code", "Product", "Spec", "Cash clients", "Wholesale", "Retail"],
      [[c_, p_, s_, K(a), K(b), K(r_)] for c_, p_, s_, a, b, r_, _, _ in M.PRICE_LIST],
      widths=[0.8, 1.35, 1.6, 0.95, 0.95, 0.95], align_right_from=3, font_size=9)
bullet([("Cash clients ", True), ("pay the lowest price: always at least 4% below wholesale. Installation and delivery are included.", False)])
bullet([("Wholesale ", True), ("is for orders of more than 20 units, paid by one or two post-dated cheques, the last within 60 days.", False)])
bullet([("Retail ", True), ("is at least 35% above the higher of the cash-client and wholesale prices, installed in NORCO showrooms.", False)])
add_chart("battery_prices.png", 6.2, "Prices for competing brands are indicative shelf prices for the box only. "
          "NORCO's price is the cash-client price, including VAT, installation and delivery. Competitor prices should be checked before this chart is used externally.")
doc.add_page_break()

# =====================================================================
# 6. GO-TO-MARKET
# =====================================================================
h1("6", "Sales & Marketing")
table(["Channel", "Share of units", "NORCO margin", "Payment terms", "Who sells"], [
    ["Cash clients (multi-branch)", "65%", "8% of the pre-VAT price", "Cash on delivery", "OjOMoney + Egypt CEO"],
    ["Wholesale", "10%", "12% of the pre-VAT price", "Post-dated cheques, last within 60 days", "OjOMoney"],
    ["NORCO retail (installed)", "25%", "35% above the higher channel price", "Paid at the showroom", "Showroom teams"],
], widths=[1.7, 0.9, 1.4, 1.5, 1.2], align_right_from=9, font_size=9)
bullet([("OjOMoney runs all sales ", True), ("and is paid only from its share of profit, so sales costs do not "
        "rise with volume and there is no sales commission.", False)])
bullet([("Two showrooms: ", True), ("6th October (already open) and 5th Settlement (new Cairo showroom and warehouse).", False)])
bullet([("Installation (EGP 12,500 per installed unit) and delivery (EGP 1,500 per unit) ", True),
        ("are included in all prices. Customers buy a working system, not a box.", False)])
rr = M.REV_CASH[SS] / M.REV[SS]
para(f"In Year 2, cash clients bring in {P0(rr)} of revenue, retail {P0(M.REV_RETAIL[SS]/M.REV[SS])} and wholesale "
     f"{P0(M.REV_WHOLESALE[SS]/M.REV[SS])}.", space_after=6)

# =====================================================================
# 7. OPERATIONS & SUPPLY CHAIN
# =====================================================================
h1("7", "Operations & Supply Chain")
table(["Step", "What happens", "Timing"], [
    ["1. Order", "NOR CO UAE orders from Vestwoods (1 container at first, building to 3: 1,116 units) and pays for the goods", "Month 0"],
    ["2. Shipping", "Shipped from China to Alexandria; freight and insurance USD 9,300 per container", "Months 0–2"],
    ["3. Customs", "Duty 8.77%, advance income tax 1%, importer's commission 2.5%, handling EGP 100,000 per container", "Month 2"],
    ["4. Sale", "Installed and delivered to cash clients, wholesale buyers and retail customers", "Months 2–6"],
    ["5. Reuse", "Money from sales pays for the next order; a new order goes out every two months", "Months 2–6"],
], widths=[1.1, 4.3, 1.2], align_right_from=9, font_size=9)
h2("How the landed cost is built up")
para("Vestwoods price (FOB) + shipping and insurance = shipped cost (CIF) → NOR CO UAE price = CIF × 1.15 (mark-up), "
     "plus 10% to the stock investor, 2.5% UAE running costs and 5% UAE VAT → Egypt customs duty, advance tax and "
     f"importer's commission → handling. Result: about USD {K(M.LANDED_PER_ORDER)} per order, or USD "
     f"{K(M.LANDED_PER_ORDER/M.UNITS_PER_ORDER)} per unit.", space_after=6)
para(f"Only about USD {K(M.CASH_OUT_PER_ORDER)} of each order's landed cost actually leaves NORCO: the payment to Vestwoods "
     "and freight, and the Egypt import costs. The rest moves between the two NORCO companies.", 9.5, True, TEAL)

# =====================================================================
# 8. UNIT ECONOMICS
# =====================================================================
h1("8", "Profit per Order")
add_chart("order_waterfall.png", 6.3, "Figures for one regular order (1,116 units). These match the founder's v11 Annual Plan exactly.")
O = M.ORD
table(["Line", "Per order (USD)", "Per unit (USD)", "% of sales"], [
    ["Net revenue (excluding VAT)", K(O["net_revenue"]), K(O["net_revenue"]/O["units"]), "100.0%"],
    ["Landed cost of goods", f"({K(O['landed_cogs'])})", f"({K(O['landed_cogs']/O['units'])})", P(O['landed_cogs']/O['net_revenue'])],
    ["Installation + delivery", f"({K(O['installation']+O['delivery'])})", f"({K((O['installation']+O['delivery'])/O['units'])})",
     P((O['installation']+O['delivery'])/O['net_revenue'])],
    ["After-sales provision (1.5%)", f"({K(O['aftersales'])})", f"({K(O['aftersales']/O['units'])})", "1.5%"],
    ["Gross contribution", K(O["gross_contrib"]), K(O["gross_contrib"]/O["units"]), P(O["gross_contrib"]/O["net_revenue"])],
    ["Egypt running costs (2 months)", f"({K(O['egypt_opex_2mo'])})", f"({K(O['egypt_opex_2mo']/O['units'])})", P(O['egypt_opex_2mo']/O['net_revenue'])],
    ["Egypt profit before tax", K(O["egypt_np_pretax"]), K(O["egypt_np_pretax"]/O["units"]), P(O["egypt_np_pretax"]/O["net_revenue"])],
    ["+ NOR CO UAE mark-up (15%)", K(O["uae_markup"]), K(O["uae_markup"]/O["units"]), P(O["uae_markup"]/O["net_revenue"])],
    ["Group profit before tax", K(O["group_pretax"]), K(O["group_pretax"]/O["units"]), P(O["group_pretax"]/O["net_revenue"])],
], widths=[2.6, 1.3, 1.3, 1.1], total_row=True)
doc.add_page_break()

# =====================================================================
# 9. FIVE-YEAR FINANCIAL PLAN
# =====================================================================
h1("9", "Five-Year Financial Plan")
para("The v11 model shows one steady year of six orders. For five years, the profit per container from v11 stays the "
     "same (at 65 EGP/USD, no price inflation) and orders grow. Year 1 starts with the single container already "
     "paid for and builds to three containers an order (12 containers ordered). Then 18, 21, 24 and 27 containers a "
     "year. Revenue is counted when units are sold, over months 2–5 after each order, so Year 1 shows only the "
     "7.5 containers sold by month 12.", space_after=6)
pl = [
    ["Containers ordered / sold", *[f"{int(o)} / {s:g}" for o, s in zip(M.CONT_ORDERED, M.CONT_SOLD)]],
    ["Units sold", *[K(u) for u in M.UNITS]],
    ["Net revenue", *[K(v) for v in M.REV]],
    ["Landed cost of goods", *[f"({K(v)})" for v in M.COGS]],
    ["Installation, delivery, after-sales", *[f"({K(M.INSTALL[i]+M.DELIVERY[i]+M.AFTERSALES[i])})" for i in range(5)]],
    ["Gross contribution", *[K(v) for v in M.GROSS_CONTRIB]],
    ["Egypt running costs", *[f"({K(v)})" for v in M.EGYPT_OPEX]],
    ["Egypt profit before tax", *[K(v) for v in M.EGYPT_EBT]],
    ["Egypt corporate tax (22.5%)", *[f"({K(v)})" for v in M.EGYPT_TAX]],
    ["Egypt net profit", *[K(v) for v in M.EGYPT_NP]],
    ["NOR CO UAE net profit", *[K(v) for v in M.UAE_NP]],
    ["Group net profit after tax", *[K(v) for v in M.GROUP_NP]],
]
table(["USD", *M.YEARS], pl, widths=[2.1, 0.92, 0.92, 0.92, 0.92, 0.92], total_row=True, font_size=9)
doc.add_page_break()
add_chart("revenue_by_channel.png", 5.5)
add_chart("profit_trend.png", 5.5)
h2("Key assumptions")
bullet("Exchange rate 65 EGP/USD (banks were at about 54 in November 2026, so this leaves room for the pound to weaken).")
bullet("Egypt corporate tax of 22.5% is included here; the v11 sheet shows Egypt profit before this tax.")
bullet("UAE profit = NOR CO UAE's 15% mark-up plus the 10% investor allowance in its price, minus the 20% a year paid "
       "to the trade-finance investor on USD 1.0M, taxed at 9% to be safe (Meydan Free Zone income may qualify for 0%). "
       "The Haier line carries only its 2.5% share of UAE running costs, which its price recovers in full. "
       "NOR CO UAE's other business (Al Reem, Borouge, commission deals) is not included.")
bullet(f"Egypt running costs rise from USD {K(M.EGYPT_OPEX[0])} to USD {K(M.EGYPT_OPEX[4])} a year as NORCO grows.")
doc.add_page_break()

# =====================================================================
# 10. FUNDING NEED
# =====================================================================
h1("10", "How Much Funding Is Needed")
para("The earlier estimate of USD 3.55M assumed three full orders held at landed value with no money coming back in. "
     "That overstated the need. A month-by-month cash plan gives a much smaller figure, for three reasons:", space_after=6)
bullet([("Sales money is reused. ", True), ("Each container sells over months 2–5, and cash clients (65% of units) pay on "
        "delivery, so money from one order pays for the next.", False)])
bullet([("Only the real cash cost counts. ", True), (f"About USD {K(M.CASH_OUT_PER_ORDER)} of each USD {K(M.LANDED_PER_ORDER)} "
        "order leaves NORCO. The rest moves between the two NORCO companies.", False)])
bullet([("Orders start small. ", True), ("The first container is already paid for; orders build from one container to three during Year 1.", False)])
add_chart("cash_curve.png", 6.3, "Group cash by month. Orange: with no outside money. Teal: with USD 1.0M, after paying the "
          "investor 10% every 6 months, taxes and profit payouts to the owners.")
table(["Funding need", "USD"], [
    ["Lowest cash with no outside money — base case", K(M.FUNDING_NEED_BASE)],
    ["Lowest cash with no outside money — slow sales (6 months to sell, 90-day cheques, smaller Year-1 orders)", K(M.FUNDING_NEED_STRESS)],
    ["Outside money raised: USD 750,000 at signing + USD 250,000 at month 6", K(M.RAISE)],
    [f"Lowest cash after the raise, base case (month {M.CASH_LOW_MONTH})", K(M.CASH_LOW)],
], widths=[5.2, 1.4], font_size=9)
para(f"Cash at the end of each year after paying the investor, taxes and profit to the owners: "
     + ", ".join(f"Year {i+1} USD {K(v)}" for i, v in enumerate(M.CASH_YEAR_END)) + ". "
     f"From Year {M.TF_REPAY_FROM}, NORCO could repay the USD 1.0M from its own cash if it chose to.", space_after=6)

doc.add_page_break()
# =====================================================================
# 11. THE INVESTMENT OFFER
# =====================================================================
h1("11", "The Investment Offer")
para("The new investor can choose either option, or combine them.", space_after=6)
h2("Option A — Equity")
para(f"The investor buys a share of NORCO Egypt. The share depends on the amount invested, at a suggested "
     f"company value of {KM(M.VALUATION_POST)} after the investment. This is about 5 times NORCO Egypt's Year-2 net profit "
     f"after tax ({MM(M.GROUP_NP_SS)}). The investor receives their share of each year's profit, and the plan "
     f"assumes they sell the stake at the end of Year 5 for 5 times that year's profit.", space_after=6)
eq_rows = []
for amt in M.EQUITY_TICKETS:
    r_ = M.equity_return(amt)
    eq_rows.append([f"USD {K(amt)}", P(r_["pct"]), K(sum(r_["div"])), K(r_["terminal"]),
                    f"{r_['irr']*100:.1f}%", f"{r_['moic']:.2f}x"])
table(["Amount", "Share", "5-yr profit share", "Sale of stake (Yr 5)", "IRR", "Multiple"], eq_rows,
      widths=[1.2, 0.8, 1.3, 1.4, 0.8, 0.8], font_size=9)
para("How the company value changes the share for USD 1.0M: "
     + "; ".join(f"at {mlt}× profit (USD {round(mlt*M.GROUP_NP_SS,-5)/1e6:.1f}M) the investor gets {M.RAISE/round(mlt*M.GROUP_NP_SS,-5)*100:.1f}%" for mlt in M.VAL_MULTIPLES)
     + ". These figures are for discussion and depend on the final shareholders' agreement.", 9, False, MUTED, italic=True)
h2("Option B — Trade finance (as with Mr. Rashed Al Yafi)")
para("The investor pays for import orders. After 6 months they receive their money back plus 10%. If they "
     "leave the money in for a second cycle, they earn 20% over the year. This is the same arrangement NORCO "
     "has with Mr. Rashed Al Yafi.", space_after=6)
table(["Amount invested", "Profit after 6 months (10%)", "Profit after 12 months (20%)", "What it pays for"],
      [[f"USD {K(a)}", K(a*M.TF_RATE_6MO), K(a*M.TF_RATE_12MO), w] for a, w in zip(M.TF_TICKETS,
       ["Part of tranche 1", "Two-thirds of tranche 1", "Tranche 1, at signing", "Both tranches (the full raise)"])],
      widths=[1.3, 1.6, 1.6, 2.1], font_size=9)
bullet([("The return is already built into the price. ", True), ("Every order's price carries a 10% investor allowance "
        "(about USD 80,000 an order), far more than the USD 200,000 a year owed on USD 1.0M, so the return does "
        "not depend on NORCO's profit.", False)])
bullet([("It is backed by real goods. ", True), ("Each investment is linked to a specific Vestwoods order and is "
        "secured on the stock and on money owed by customers. Cash clients (65% of units) pay on delivery.", False)])
bullet([("No shares and no dilution. ", True), ("The investor can renew or withdraw at the end of each 6-month cycle.", False)])
add_chart("investor_options.png", 6.3, "Cash returned on USD 1.0M under each option. Option B also gives back the "
          f"USD 1.0M itself. Option A is based on the suggested USD {M.VALUATION_POST/1e6:.1f}M company value.")
h2("Main terms proposed")
table(["Term", "Option A — Equity", "Option B — Trade finance"], [
    ["Company invested in", "NORCO Egypt (Haier Energy business)", "Order funding through NOR CO UAE"],
    ["Amount", "Up to USD 1.0M (0.75M at signing, 0.25M at month 6)", "Up to USD 1.0M (0.75M at signing, 0.25M at month 6)"],
    ["Price", f"Suggested company value {KM(M.VALUATION_POST)} after investment", "10% per 6-month cycle (20% a year)"],
    ["Investor rights", "Board seat over ~10%; approval needed for major decisions", "Reports on each order; security on the goods"],
    ["Profit paid out", "Share of each year's net profit after tax", "At the end of each cycle, with the money invested"],
    ["Exit", "Sale of the stake or buy-back from Year 5", "At the end of any cycle"],
], widths=[1.5, 2.6, 2.5], align_right_from=9, font_size=9)
doc.add_page_break()

# =====================================================================
# 12. RISKS
# =====================================================================
h1("12", "Risks and How They Are Managed")
table(["Risk", "Impact", "How it is managed"], [
    ["The Egyptian pound weakens", "High", "Plan uses 65 EGP/USD, against about 54 at the banks; prices are reviewed with each order"],
    ["Cash-client agreements are slow to sign", "Medium", "Orders start at one container; if stock sells slowly, the next order is kept small. Slow-sales case still fits within USD 1.0M"],
    ["Late payment on wholesale cheques", "Medium", "Wholesale is only 10% of units; cheques must clear within 60 days"],
    ["Supply or quality problems from Vestwoods", "Medium", "Haier Energy group supplier; warranty claims go back to Vestwoods; 1.5% after-sales provision"],
    ["Changes to customs or tax rules", "Medium", "Duty rate checked for each product code; customs handled by a licensed importer"],
    ["Rent and running costs end up higher", "Low", "Running costs are under 1% of sales; even doubling them barely changes profit"],
    ["Partner disagreements", "Medium", "Shares and roles set out in a signed shareholders' agreement before investment"],
], widths=[2.0, 0.8, 3.8], align_right_from=9, font_size=9)

# =====================================================================
# 13. NEXT STEPS & DILIGENCE NOTES
# =====================================================================
h1("13", "Next Steps")
table(["Step", "Timing"], [
    ["Investor chooses Option A, Option B or both; term sheet signed", "Month 0"],
    ["OjOMoney partnership signed at 12–15%; shareholders' agreement updated", "Month 0–1"],
    ["First tranche (USD 750,000) received; second order placed", "Month 0–1"],
    ["5th Settlement showroom and warehouse lease signed; first cash-client agreements", "Months 1–3"],
    ["Second tranche (USD 250,000); first 10% paid to Option B investors", "Month 6"],
    ["Full rate of 3 containers every two months", "Year 2"],
], widths=[5.0, 1.6], align_right_from=9, font_size=9.5)
h2("Points still to confirm")
for n in [
    "The suggested company value and the partner shares are for discussion and need a signed shareholders' agreement. "
    "OjOMoney is shown at 15%, the top of its 12–15% range.",
    "Rent for the 5th Settlement showroom and warehouse (EGP 70,000 a month) is an estimate.",
    "The order plan (12, 18, 21, 24, 27 containers a year) and the 4-month sell-through are this plan's assumptions; v11 covers one year of 6 orders.",
    "v11 charges the 10% investor allowance on every order. With only USD 1.0M of outside money, most of it becomes NOR CO UAE profit; "
    "NORCO may instead choose to lower prices by up to that amount.",
    "Competitor prices in Section 5 are indicative and should be checked before use.",
    "The first order (about USD 400,000) was priced at the earlier supplier rates; later orders use the Vestwoods price list of 16 Nov 2026.",
]:
    bullet(n)
para(space_after=10)
para("The detailed figures are in the companion workbook NORCO_Vestwoods_Investor_Model.xlsx.",
     9, False, MUTED, WD_ALIGN_PARAGRAPH.CENTER, italic=True)

doc.save(OUT)
print("docx written:", OUT)
