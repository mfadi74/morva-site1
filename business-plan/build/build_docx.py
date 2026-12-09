# -*- coding: utf-8 -*-
"""Build the NORCO Haier Energy / Vestwoods Business Plan & Investment Proposal v9 (.docx)."""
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
def KK(v): return f"${v/1e3:,.0f}K"
def neg(v): return f"({K(-v)})" if v < 0 else K(v)
PA, PB, FA = M.PA, M.PB, M.SIM_A["f"]
RA = M.RET_A["rec"]
YH = ["Year 1", "Year 2", "Year 3", "Year 4", "Year 5"]
W5 = [2.2, 0.9, 0.9, 0.9, 0.9, 0.9]

# =====================================================================
# COVER
# =====================================================================
sec = doc.sections[0]
sec.top_margin = Inches(0.85); sec.bottom_margin = Inches(0.8)
sec.left_margin = Inches(0.9); sec.right_margin = Inches(0.9)
para(space_after=18)
t = doc.add_table(rows=1, cols=1); no_borders(t)
c = t.rows[0].cells[0]; shade(c, "0F2942"); cell_margins(c, 300, 300, 260, 260)
p = c.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after = Pt(0)
run(p, "NORCO", 42, True, WHITE)
p2 = c.add_paragraph(); p2.alignment = WD_ALIGN_PARAGRAPH.CENTER; p2.paragraph_format.space_after = Pt(0)
run(p2, "EGYPT  ·  UAE", 13, True, GOLD)
p3 = c.add_paragraph(); p3.alignment = WD_ALIGN_PARAGRAPH.CENTER; p3.paragraph_format.space_before = Pt(6)
p3.paragraph_format.space_after = Pt(0)
run(p3, "Vestwoods (Haier Energy) battery storage — installed, delivered and serviced", 10.5, False, RGBColor(0xC7, 0xD3, 0xDE))
para(space_after=18)
para("BUSINESS PLAN & INVESTMENT PROPOSAL", 20, True, NAVY, WD_ALIGN_PARAGRAPH.CENTER, space_after=4)
para("Egypt · Sudan · Algeria · Libya   |   Five years from February 2027", 12.5, False, TEAL, WD_ALIGN_PARAGRAPH.CENTER, space_after=18, italic=True)
t = doc.add_table(rows=1, cols=1); t.alignment = WD_TABLE_ALIGNMENT.CENTER; no_borders(t)
c = t.rows[0].cells[0]; shade(c, "C8892A"); cell_margins(c, 140, 140, 200, 200)
p = c.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after = Pt(3)
run(p, "Two ways to invest", 15, True, WHITE)
for line in (f"Scenario A — the full budget of USD {K(M.BUDGET_A)} for a share of the project",
             f"Scenario B — USD {K(M.FACILITY_B)} to fund orders: 10% after 6 months, 20% after one year"):
    pp = c.add_paragraph(); pp.alignment = WD_ALIGN_PARAGRAPH.CENTER; pp.paragraph_format.space_after = Pt(0)
    run(pp, line, 10.5, False, RGBColor(0xFF, 0xF4, 0xDF))
para(space_after=18)
para("Prepared by  Fadi Jannan — Chairman & CEO, NOR CO General Trading", 10.5, True, INK, WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
para("Dubai, UAE  ·  Cairo, Egypt   |   www.norcotrading.com", 9.5, False, MUTED, WD_ALIGN_PARAGRAPH.CENTER, space_after=12)
para("December 2026  ·  Version 9.2  ·  Built on the v11 pricing & cost model and the V4 plan  ·  Strictly Private & Confidential",
     9, True, MUTED, WD_ALIGN_PARAGRAPH.CENTER)
doc.add_page_break()
footer = sec.footer.paragraphs[0]; footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
run(footer, "NORCO  ·  Haier Energy / Vestwoods Business Plan & Investment Proposal v9.2  ·  Strictly Private & Confidential", 7.5, False, MUTED)

# =====================================================================
# 1. EXECUTIVE SUMMARY
# =====================================================================
h1("1", "Executive Summary")
para("NORCO imports Vestwoods (Haier Energy) lithium batteries, hybrid inverters and all-in-one power units. "
     "NOR CO General Trading L.L.C. (Dubai, Meydan Free Zone) buys from Vestwoods. NORCO Egypt sells in Egypt, "
     "installed and delivered, to multi-branch cash clients, wholesale dealers and its own showrooms. NOR CO UAE "
     "will sell wholesale to buyers in Sudan, Algeria and Libya from Year 2. The plan starts in February 2027; plan years run "
     "February to January.", space_after=6)
para(f"The founders have already put USD {K(M.FOUNDERS_INVESTED)} into the business. That covers "
     f"USD {K(M.PRE_OP_TOTAL)} of set-up spending before launch, the first shipment of USD {K(M.FIRST_ORDER_USD)} CIF Egypt "
     f"(USD {K(M.FIRST_ORDER_UAE_PRICE)} at the UAE price, +35%) and USD {K(M.FIRST_ORDER_CUSTOMS)} of customs and handling. "
     f"A month-by-month cash plan shows the full project needs about USD {K(M.NEED_A_RAW)} of outside money at its "
     f"lowest point ({M.MONTHS_Y1[M.NEED_A_MONTH-1].replace('-27', ' 2027').replace('-28', ' 2028')}). This plan asks for USD {K(M.BUDGET_A)}, which includes a 10% contingency "
     "and a cash cushion.", space_after=8)
kpi_band([(KM(sum(PA["group_revenue"])), "5-YEAR REVENUE"), (KM(sum(PA["group_np"])), "5-YEAR NET PROFIT"),
          (KK(M.FOUNDERS_INVESTED), "ALREADY INVESTED BY FOUNDERS"), (MM(M.BUDGET_A), "FULL BUDGET (SCENARIO A)")])
h2("Why invest")
bullet([("The founders invested first. ", True), (f"USD {K(M.FOUNDERS_INVESTED)} is already in: the showroom, licences, "
        "the first shipment and its customs costs.", False)])
bullet([("Profit on every order. ", True), (f"Each Egypt order of 1,116 units earns USD {K(M.ORD['egypt_np_pretax'])} before tax "
        f"({P(M.ORD['egypt_np_pretax']/M.ORD['net_revenue'])} of sales), after installation, delivery, warranty cover and the "
        "investor allowance.", False)])
bullet([("Four markets, mostly paid in advance. ", True), ("Cash clients in Egypt pay on delivery. Sudan pays 50% in advance, "
        "Algeria by letter of credit before shipment, Libya in advance.", False)])
bullet([("Service as well as sales. ", True), ("An in-house after-sales team sells maintenance contracts on every "
        "installed system and pays for itself from Year 2.", False)])
bullet([("A sales partner paid from profit. ", True), ("OjOMoney runs all sales for a 12–15% share (modelled at 15%), "
        "not for commission.", False)])
h2("An important finding from the market check")
para("We compared NORCO's v11 prices with prices advertised in Egypt in November–December 2026 (Section 5). "
     "Comparable 5–16 kWh lithium batteries and 20 kW inverters sell for roughly half of NORCO's prices, even after "
     "removing installation and delivery from NORCO's price. This plan keeps the v11 prices as instructed. It shows that "
     f"Egypt profit disappears if prices must fall by about {P0(M.BREAKEVEN_PRICE_CUT)}, and it sets out how to bring "
     "costs down (Section 5.3). Investors will check these prices, so the plan addresses them openly.", space_after=6)
h2("The two scenarios at a glance")
table(["", "Scenario A — full budget for equity", "Scenario B — order finance"], [
    ["Amount", f"USD {K(M.BUDGET_A)} (whole project)", f"USD {K(M.FACILITY_B)} (cost of orders only)"],
    ["What the investor gets", f"{P(M.SHARE_REC)} of the project at the suggested value", "10% after 6 months, 20% after one year"],
    ["Return", f"{RA['irr']*100:.0f}% a year (IRR), {RA['moic']:.1f}× over 5 years", f"USD {K(M.TF_RETURN_TOTAL)} over 24 months; capital back at month {M.REPAY_B}"],
    ["Covers", "Orders, set-up, after-sales unit, marketing launch, contingency", f"Orders only; partners fund the USD {K(M.SETUP_TOTAL)} set-up"],
    ["Risk", "Shares in profits and losses", "Tied to orders; secured on the goods"],
], widths=[1.3, 2.7, 2.6], align_right_from=9, font_size=9)

# =====================================================================
# 2. COMPANY, OWNERSHIP & READINESS
# =====================================================================
doc.add_page_break()
h1("2", "Company, Ownership & Readiness")
bullet([("NOR CO General Trading L.L.C. (UAE, Meydan Free Zone) — ", True), ("buys from Vestwoods, ships, supplies NORCO Egypt "
        "at the UAE price (shipped cost + 2.5% UAE costs + 15% mark-up + 10% investor allowance), and sells exports wholesale. "
        "Chairman & CEO: Fadi Jannan.", False)])
bullet([("NORCO Egypt — ", True), ("imports into Egypt and sells through three channels with installation, delivery "
        "and after-sales service. Chairman & Managing Director: Nour Al Agha.", False)])
h2("Partners today")
table(["Partner", "Share", "Role"], [
    ["OjOMoney", "15%", "Runs all sales; joining as partner (range 12–15%) instead of the earlier services contract"],
    ["Mahmoud Sherif", "10%", "Partner"],
    ["Mohamad Higazi", "10%", "Partner"],
    ["Nour Al Agha / founding partner", "65%", "Founder; funded the first shipment and set-up with NORCO"],
], widths=[2.0, 0.7, 3.9], align_right_from=9, font_size=9.5)
h2("Ready to trade")
table(["Item", "Status"], [
    ["Showroom — 6th October City", "Renovated, furnished and trading; lease June 2026 – June 2028 at EGP 10,000 a month"],
    ["Showroom & warehouse — 5th Settlement", "Planned; fit-out in the Year-1 budget"],
    ["Legal", "Egypt company registered, import permits issued; UAE licence (Meydan Free Zone) active"],
    ["First shipment", f"Purchased for USD {K(M.FIRST_ORDER_USD)} (PO NORCO-IC-2026-001) at factory price CIF Egypt, about one container of stock"],
    ["Brand & web", "Logo, stationery and norcotrading.com live"],
], widths=[2.2, 4.4], align_right_from=9, font_size=9.5)

# =====================================================================
# 3. PRE-OPERATION INVESTMENT
# =====================================================================
doc.add_page_break()
h1("3", "Pre-Operation Investment & Founders' Capital")
para("The founders have paid for everything needed to start trading, including the first shipment. This money "
     "counts towards their share of the company in Scenario A (Section 13).", space_after=6)
rows = [[d, dt, orig, K(usd)] for d, dt, orig, usd, _ in M.PRE_OP]
rows.append(["Subtotal — spent before launch", "", "", K(M.PRE_OP_TOTAL)])
table(["Item", "Date", "Original amount", "USD"], rows, widths=[3.4, 1.0, 1.3, 0.9], align_right_from=3, font_size=8.5, total_row=True)
table(["Founders' invested capital", "USD"], [
    ["Spending before launch (above)", K(M.PRE_OP_TOTAL)],
    [f"First shipment at the UAE price (USD {K(M.FIRST_ORDER_CIF)} CIF Egypt + 35%)", K(M.FIRST_ORDER_UAE_PRICE)],
    ["Customs and handling, first shipment", K(M.FIRST_ORDER_CUSTOMS)],
    ["Total founders' invested capital", K(M.FOUNDERS_INVESTED)],
], widths=[5.2, 1.4], total_row=True)
para("The first shipment is valued at the UAE price: factory price CIF plus 35% for the UAE costs, mark-up, investor "
     "allowance and UAE VAT. This matches what NORCO Egypt pays NOR CO UAE for every order (v11).", 9, False, MUTED, italic=True)

# =====================================================================
# 4. MARKET ANALYSIS
# =====================================================================
doc.add_page_break()
h1("4", "Market Analysis")
bullet([("Egypt — ", True), ("the power cuts of 2023–24 and the national push for renewables (42% target by 2030) "
        "created steady demand for batteries from homes, shops, solar users and businesses with many branches.", False)])
cfgS, cfgA, cfgL = M.EXPORT["Sudan"], M.EXPORT["Algeria"], M.EXPORT["Libya"]
bullet([("Sudan — ", True), (f"committed buyer; orders when stock reaches NORCO's warehouse; {cfgS['terms']}. "
        f"From Year 2: 2 containers every 3 months (8 a year); gross margin {P0(cfgS['gm'])}.", False)])
bullet([("Algeria — ", True), (f"agency under negotiation with an Algerian importer; {cfgA['terms']}. "
        f"From Year 2: 2 containers every 3 months; margin {P0(cfgA['gm'])}.", False)])
bullet([("Libya — ", True), (f"distributors in Tripoli and Benghazi from Year 2; {cfgL['terms']}. "
        f"From Year 2: 2 containers every 3 months; margin {P0(cfgL['gm'])}.", False)])
h2("SWOT")
table(["Strengths", "Weaknesses"], [
    ["Haier Energy brand; installed, delivered and serviced; founders invested; showroom trading; committed Sudan buyer; sales partner paid from profit",
     "Prices well above the Egyptian market (Section 5); one supplier; Year-1 orders prepaid; export terms not yet signed for Algeria and Libya"],
], widths=[3.3, 3.3], align_right_from=9, font_size=9)
table(["Opportunities", "Threats"], [
    ["Multi-branch clients (banks, chains, telecom sites) wanting one supplier; solar growth; service contracts; four markets",
     "Cheaper Chinese brands (Felicity, Dyness, MUST, Eastman); currency moves; customs changes; instability in export markets"],
], widths=[3.3, 3.3], align_right_from=9, font_size=9)

# =====================================================================
# 5. MARKET PRICE STUDY
# =====================================================================
h1("5", "Market Price Study — Egypt")
para("Prices were collected online and on social media in early December 2026: the official price list of Ultra Solar "
     "Egypt (dated 27 November 2026), the Solar Market Egypt online shop, Power Shop EG, and Facebook and Instagram "
     "sellers. These are box prices, without installation.", space_after=6)
table(["Product", "Capacity", "EGP", "Seller"],
      [[p_, cap, K(egp), s_] for cls, p_, cap, egp, s_, dt in M.MARKET_PRICES if cls != "Hybrid inverter 50 kW"],
      widths=[2.2, 1.2, 1.0, 2.2], align_right_from=2, font_size=8.5)
h2("5.1 NORCO compared with the market")
add_chart("market_prices.png", 6.2, "Teal: range of comparable products. Orange: NORCO cash-client price minus EGP 14,000 for installation and delivery.")
rows = []
for r_ in M.PRICE_COMPARE:
    norco, ratio = M.compare_ratio(r_)
    rows.append([r_[0], K(r_[2]), K(norco), f"{K(r_[4])} – {K(r_[5])}", f"{ratio:.1f}×"])
table(["NORCO product", "NORCO cash", "Less install", "Market range", "Ratio"], rows,
      widths=[2.4, 1.0, 1.0, 1.5, 0.7], align_right_from=1, font_size=8.5)
h2("5.2 What this means")
para(f"NORCO's landed cost for the 5.12 kWh battery is USD 1,122 "
     "(about EGP 72,900), which is already above the price other brands sell at (about EGP 50,000). Only the 6 kW "
     "hybrid inverter is priced in line with the market. Installation, delivery, a Haier-group brand and local service "
     "justify some premium, especially for multi-branch clients who buy a working, serviced system. A premium of about "
     "2× will be hard to hold with homes and dealers.", space_after=6)
h2("5.3 Actions before scaling")
for b in [
    "Negotiate Vestwoods FOB prices against Felicity and Dyness benchmarks, starting with the 5 kWh and 10 kWh batteries.",
    f"Review the UAE price layers on Egypt sales (15% mark-up + 10% investor allowance + 2.5% costs). With only USD {M.FACILITY_B/1e3:,.0f}–{M.BUDGET_A/1e3:,.0f}K of outside money, the 10% allowance is not fully needed.",
    "Price in EGP at a planning rate closer to the bank rate (about 54 in November 2026) plus a smaller buffer than 65.",
    "Lead with cash clients and C&I/telecom projects, where installation, service and one supplier matter more than box price.",
    "Test real prices in Year 1: track win/loss against Felicity, Dyness and MUST quotes for every lead.",
]:
    bullet(b)

# =====================================================================
# 6. PRODUCTS & CHANNELS
# =====================================================================
h1("6", "Products, Pricing & Sales Channels")
para("Each order holds the seven products below (2 to 4 containers of 372 units, same mix). Prices in EGP, including 14% VAT; "
     "installed prices include EGP 12,500 installation and EGP 1,500 delivery.", space_after=6)
table(["Code", "Product", "Spec", "Cash clients", "Wholesale", "Retail"],
      [[c_, p_, s_, K(a), K(b), K(r__)] for c_, p_, s_, a, b, r__, _, _ in M.PRICE_LIST],
      widths=[0.8, 1.35, 1.6, 0.95, 0.95, 0.95], align_right_from=3, font_size=8.5)
table(["Channel", "Share of units", "NORCO margin", "Payment", "Who sells"], [
    ["Cash clients (multi-branch)", "65%", "8% of pre-VAT price", "On delivery", "OjOMoney + Egypt CEO"],
    ["Wholesale dealers", "10%", "12%", "Cheques within 60 days", "OjOMoney"],
    ["NORCO retail (installed)", "25%", "35% above the higher channel price", "At the showroom", "Showroom teams"],
    ["Exports (Sudan, Algeria, Libya)", "Separate containers", "20–25% gross margin", "Advance / LC", "NOR CO UAE export desk"],
], widths=[1.8, 1.0, 1.4, 1.3, 1.1], align_right_from=9, font_size=8.5)

# =====================================================================
# 7. MARKETING PLAN
# =====================================================================
h1("7", "Marketing Plan")
h2("7.1 Positioning")
para("“Power your home. Own your energy.”  —  «احمِ بيتك من انقطاع الكهرباء»", 11, True, TEAL, space_after=4)
para("NORCO sells a complete, working system: a Haier Energy-group battery and inverter, installed, delivered and "
     "maintained by one company that answers the phone. Every campaign compares the total installed and serviced "
     "system with buying a box and finding an installer, not box price with box price.", space_after=6)
h2("7.2 Target customers")
table(["Segment", "What they need", "Our offer", "Main channel"], [
    ["Multi-branch clients (banks, chains, pharmacies, telecom sites)", "Same backup at every branch; one supplier; service", "Installed packages + maintenance contract; cash price", "Key-account sales (OjOMoney, Egypt CEO)"],
    ["Villas & homes in new Cairo cities", "Silent backup during power cuts; solar storage", "Installed systems; finance via partners", "Showrooms, Facebook/Instagram, WhatsApp"],
    ["Solar installers & dealers", "Reliable stock, margin, technical support", "Dealer price, training, certification, demo kits", "Installer programme, WhatsApp broadcast"],
    ["Commercial & industrial", "Larger storage, inverters, payback", "Project quotes, site surveys", "Key accounts, exhibitions"],
    ["Export distributors (Sudan, Algeria, Libya)", "Stock in containers on safe terms", "FOB/CIF wholesale, marketing support", "Export desk, trade visits"],
], widths=[1.6, 1.6, 1.8, 1.6], align_right_from=9, font_size=8)
h2("7.3 Channels and activities")
for t_, d in [
    ("Key accounts: ", "target list of 40 multi-branch companies; site surveys; pilot at 2–3 branches, then roll-out pricing per branch."),
    ("Installer & dealer programme: ", "monthly training days in Cairo, a NORCO-certified installer badge, demo kits and a referral fee; target 60 certified installers in Year 1."),
    ("Showrooms: ", "6th October and 5th Settlement demo walls showing a live system, power-cut simulation and the Vestwoods app."),
    ("Digital & social: ", "Arabic-first posts on Facebook and Instagram (3–4 a week plus daily stories); Meta lead ads; Google Arabic search ads (بطارية ليثيوم مصر، انفرتر شمسي); Kling AI short videos; Canva brand kit."),
    ("WhatsApp Business API: ", "one number for enquiries with auto-reply; broadcast lists for installers, dealers and clients; monthly offers."),
    ("Exhibitions: ", "two Cairo energy exhibitions a year (solar and storage shows) with live demos and installer sign-ups."),
    ("Exports: ", "distributor price lists, sample containers and joint promotions with the Sudan buyer and future Algeria/Libya partners."),
]:
    bullet([(t_, True), (d, False)])
h2("7.4 Year-1 launch calendar")
table(["When", "Activity"], [
    ["Feb–Mar 2027", "Brand kit, Arabic content, WhatsApp API, first installer training; key-account target list"],
    ["Apr–May 2027", "First exhibition; Meta and Google campaigns live; first pilots with multi-branch clients"],
    ["Jun–Jul 2027", "5th Settlement showroom launch event; summer power-cut campaign"],
    ["Aug–Oct 2027", "Peak-season offers; installer referral programme; case studies from first installations"],
    ["Nov 2027–Jan 2028", "Second exhibition; maintenance-contract campaign to the installed base; Year-2 dealer agreements"],
], widths=[1.3, 5.3], align_right_from=9, font_size=9)
h2("7.5 Budget and targets")
table(["Year-1 activity", "USD"], [[a, K(v)] for a, v in M.MARKETING_Y1] + [["Total Year 1", K(M.MARKETING[0])]],
      widths=[5.4, 1.2], total_row=True, font_size=8.5)
table(["", *YH], [["Marketing budget (USD)", *[K(v) for v in M.MARKETING]],
                  ["% of revenue", *[P(M.MARKETING[i] / PA["group_revenue"][i]) for i in range(5)]]],
      widths=W5, font_size=9)
table(["KPI", "Month 3", "Month 6", "Month 12"], [list(r_) for r_ in M.MARKETING_KPI],
      widths=[3.4, 1.05, 1.05, 1.1], font_size=8.5)
para("Rule: every post and advert is reviewed by Fadi before publishing, and no price or product claim is made "
     "without confirming stock, price and certification first.", 9, False, MUTED, italic=True)

# =====================================================================
# 8. OPERATIONS & SUPPLIER TERMS
# =====================================================================
doc.add_page_break()
h1("8", "Operations, Supply Chain & Supplier Terms")
table(["Step", "What happens", "Timing"], [
    ["1. Order", "NOR CO UAE orders from Vestwoods every 3 months: 2 containers in Year 1, rising to 4 by Year 4", "Month 0"],
    ["2. Shipping", "China to Alexandria (exports to Port Sudan / Algeria / Libya); USD 9,300 freight per container", "Months 0–2"],
    ["3. Customs", "Duty 8.77%, advance tax 1%, importer's commission 2.5%, handling EGP 100,000 per container", "Month 2"],
    ["4. Sales", "Installed and delivered to cash clients, dealers and retail customers", "Months 2–5"],
    ["5. Next order", "Money from sales pays for the next order", "Every 3 months"],
], widths=[1.1, 4.4, 1.1], align_right_from=9, font_size=9)
h2("Supplier terms")
table(["Period", "Terms", "Effect on cash"], [
    ["Year 1 (Feb 2027 – Jan 2028)", "100% paid at order", f"Funding need peaks in month {M.NEED_A_MONTH}"],
    ["From month 13", "10% at order + 90% three months later (Vestwoods / Sinosure)", "Releases about 90% of order money for three months; growth funds itself"],
], widths=[1.3, 2.8, 2.5], align_right_from=9, font_size=9)
para(f"Of each order's USD {K(M.LANDED_PER_ORDER)} landed cost, only USD {K(M.CASH_OUT_PER_ORDER)} leaves NORCO "
     "(Vestwoods, freight and Egypt import costs). The UAE mark-up, the 10% investor allowance and the UAE cost share "
     "move between the two NORCO companies.", space_after=6)

# =====================================================================
# 9. AFTER-SALES
# =====================================================================
h1("9", "After-Sales Service & Maintenance")
para("NORCO will run its own service unit rather than relying on outside installers for support. It does three things: "
     "maintenance contracts for installed systems (two visits a year), paid call-outs, and warranty handling with Vestwoods. "
     "Parts and warranty costs stay in the 1.5% provision included in every price.", space_after=6)
table(["", *YH], [
    ["Installed systems (start of year)", *[K(v) for v in PA["installed_base"]]],
    ["Maintenance contracts", *[K(v) for v in PA["amc_contracts"]]],
    ["Technicians / vans", *[f"{M.TECHS[i]} / {M.VANS[i]}" for i in range(5)]],
    ["Service revenue (USD)", *[K(v) for v in PA["service_rev"]]],
    ["Team & van costs (USD)", *[f"({K(v)})" for v in PA["service_cost"]]],
    ["Result before depreciation", *[neg(PA["service_rev"][i] - PA["service_cost"][i]) for i in range(5)]],
], widths=W5, total_row=True, font_size=9)
para(f"Feasible: start-up costs are USD 40,000 (van, tools, spare parts), the running cost in Year 1 is about USD "
     f"{K(PA['service_cost'][0])}, and the unit is profitable from Year 2. Assumptions to test with clients: "
     f"maintenance contracts at EGP {M.AMC_EGP:,} a year, taken by 20% of cash-client systems and 10% of retail systems.", space_after=6)

# =====================================================================
# 10. STAFFING
# =====================================================================
h1("10", "Staffing Plan")
table(["Role", "Start", "Monthly gross", "Y1", "Y2", "Y3", "Y4", "Y5"],
      [[r_[0], r_[1], r_[2], *[str(x) for x in r_[3]]] for r_ in M.STAFF_PLAN] +
      [["Total headcount", "", "", *[str(sum(r_[3][i] for r_ in M.STAFF_PLAN)) for i in range(5)]],
       ["Annual staff cost (USD 000)", "", "", *[f"{v/1000:,.0f}" for v in M.STAFF_COST_TOTAL]]],
      widths=[2.6, 0.6, 0.95, 0.49, 0.49, 0.49, 0.49, 0.49], align_right_from=3, total_row=True, font_size=8.5)
para("OjOMoney leads sales as a partner paid from its profit share, working with NORCO's Sales Manager; there are no sales commissions. "
     "Management salaries are in USD and treated as total cost; Egypt salaries include 18.75% employer social insurance. Installation is "
     "subcontracted at EGP 12,500 per installed unit (included in the order economics).", 9, False, MUTED, italic=True)
h2("10.1 Monthly running costs: showrooms, warehouse, office and other costs")
para("These are the fixed monthly costs of running NORCO Egypt, apart from salaries and marketing. They were checked against "
     "the v11 cost model (Opex sheet) and Investor Model V4 (Monthly P&L). Where the two differ, the plan uses the v11 figure "
     "in Egyptian pounds, because V4 priced Cairo rents in US dollars at three to four times the current market.", space_after=6)
orows = [[n, f"{v:,}", K(v / M.FX), src, v4] for n, v, fy, src, v4 in M.OPEX_LINES if fy == 0]
orows.append(["Total a month, Year 1", f"{M.PREMISES_EGP[0]:,}", K(M.PREMISES_EGP[0] / M.FX), "", ""])
table(["Cost", "EGP / month", "USD / month", "Source", "V4 had"], orows,
      widths=[2.3, 0.85, 0.75, 2.0, 0.7], align_right_from=1, total_row=True, font_size=8)
later = [l for l in M.OPEX_LINES if l[2] > 0]
para("Added later: " + "; ".join(f"{n} EGP {v:,} a month from Year {fy+1}" for n, v, fy, *_ in later) + ". "
     f"Monthly running costs with salaries: about USD {K(M.EGYPT_CORE_OPEX[0] / 12)} a month in Year 1 "
     f"(salaries USD {K(M.EGYPT_STAFF[0] / 12)}, running costs USD {K(M.EGYPT_PREMISES[0] / 12)}), before marketing "
     f"(USD {K(M.MARKETING[0] / 12)} a month) and the service team.", 9, False, MUTED, italic=True)
table(["One-time set-up costs (Year 1)", "USD"], [[n, K(v)] for n, v, _ in M.SETUP] + [["Total set-up", K(M.SETUP_TOTAL)]],
      widths=[5.2, 1.4], total_row=True, font_size=9)

# =====================================================================
# 11. FINANCIAL PLAN
# =====================================================================
doc.add_page_break()
h1("11", "Financial Plan")
h2("11.1 Profit per Egypt order")
add_chart("order_waterfall.png", 6.0, "One regular order (1,116 units); matches the founder's v11 Annual Plan.")
h2("11.2 Five-year profit and loss (Scenario A)")
pl = [
    ["Egypt containers sold", *[f"{v:.1f}" for v in PA["cont_sold"]]],
    ["Egypt net revenue", *[K(v) for v in PA["net_revenue"]]],
    ["Egypt gross contribution", *[K(v) for v in PA["gross_contrib"]]],
    ["After-sales service revenue", *[K(v) for v in PA["service_rev"]]],
    ["Egypt team, premises, marketing, service, depreciation",
     *[f"({K(PA['egypt_opex'][i] + PA['marketing'][i] + PA['service_cost'][i] + PA['depreciation'][i])})" for i in range(5)]],
    ["Egypt profit before tax", *[K(v) for v in PA["egypt_ebt"]]],
    ["Egypt net profit (22.5% tax)", *[K(v) for v in PA["egypt_np"]]],
    ["Export revenue (Sudan, Algeria, Libya)", *[K(v) for v in PA["exp_rev_total"]]],
    ["Export gross profit", *[K(v) for v in PA["exp_gp"]]],
    ["UAE mark-up + investor allowance (Egypt)", *[K(PA["uae_markup"][i] + PA["uae_inv_allow"][i]) for i in range(5)]],
    ["UAE net profit (after export desk, 9% tax)", *[K(v) for v in PA["uae_np"]]],
    ["Project revenue", *[K(v) for v in PA["group_revenue"]]],
    ["Project net profit after tax", *[K(v) for v in PA["group_np"]]],
]
table(["USD", *YH], pl, widths=W5, total_row=True, font_size=8.5)
add_chart("revenue_streams.png", 5.8)
add_chart("profit_trend.png", 5.8)
h2("11.3 Year-1 monthly cash flow (Scenario A)")
def cf_rows(months):
    def s(cats, m): return sum(FA[c][m] for c in cats)
    groups = [("Egypt collections (incl. VAT recovered, service)", ["col_egypt", "vat_recovered", "service_rev"]),
              ("Export collections", ["col_export"]), ("Investor capital", ["investor_in"]),
              ("Vestwoods, freight & UAE cost share", ["pay_supplier"]), ("Egypt import costs & VAT", ["pay_import"]),
              ("Installation, delivery, provision", ["pay_variable"]),
              ("Running costs (team, marketing, service, export desk)", ["opex_core", "opex_marketing", "opex_service", "opex_export"]),
              ("Set-up & equipment", ["capex"])]
    rows = [[lab, *[neg(s(c, m)) for m in months]] for lab, c in groups]
    rows.append(["Net cash flow", *[neg(sum(FA[c][m] for c in M.CATS)) for m in months]])
    rows.append(["Closing cash", *[neg(M.SIM_A["cash"][m]) for m in months]])
    return rows
for half in (range(0, 6), range(6, 12)):
    table(["USD", *[M.MONTHS_Y1[m] for m in half]], cf_rows(list(half)),
          widths=[2.0, 0.77, 0.77, 0.77, 0.77, 0.77, 0.77], total_row=True, font_size=7.5)
h2("11.4 Five-year cash flow (Scenario A)")
def ys(cats, y): return sum(sum(FA[c][y*12:(y+1)*12]) for c in cats)
cf5 = [
    ("Egypt collections (incl. VAT recovered, service)", ["col_egypt", "vat_recovered", "service_rev"]),
    ("Export collections", ["col_export"]), ("Investor capital", ["investor_in"]),
    ("Vestwoods, freight & UAE cost share", ["pay_supplier"]), ("Egypt import costs & VAT", ["pay_import"]),
    ("Installation, delivery, provision", ["pay_variable"]),
    ("Running costs", ["opex_core", "opex_marketing", "opex_service", "opex_export"]),
    ("Set-up & equipment", ["capex"]), ("Corporate taxes (prior year)", ["tax"]),
    ("Profit paid to owners (prior year)", ["dividends"]),
]
rows = [[lab, *[neg(ys(c, y)) for y in range(5)]] for lab, c in cf5]
rows.append(["Net cash flow", *[neg(ys(M.CATS, y)) for y in range(5)]])
rows.append(["Closing cash", *[neg(M.SIM_A["cash"][12*y+11]) for y in range(5)]])
table(["USD", *YH], rows, widths=W5, total_row=True, font_size=8.5)
para("Each year's profit is paid to the owners in June of the following plan year, keeping at least USD 250,000 in the bank. "
     "Cash still grows because of the Vestwoods credit from month 13 and advance payments from export buyers.", 9, False, MUTED, italic=True)
h2("11.5 Sensitivity")
table(["Egypt prices", "Egypt net profit Year 2", "5-year project profit", "Lowest cash"],
      [[("v11 prices" if c_ == 0 else f"−{c_*100:.0f}%"), neg(e), neg(g), neg(lo)] for c_, e, g, lo in M.SENS_PRICE],
      widths=[1.4, 1.75, 1.75, 1.7], font_size=9)
table(["Egypt volume", "Egypt net profit Year 2", "5-year project profit"],
      [[f"{v*100:.0f}% of plan", neg(e), neg(g)] for v, e, g in M.SENS_VOLUME], widths=[1.6, 2.5, 2.5], font_size=9)

# =====================================================================
# 12. BUDGET NEEDED
# =====================================================================
doc.add_page_break()
h1("12", "Budget Needed for the Work")
add_chart("cash_curve.png", 6.2, "Group cash by month. Orange: with no outside money. Teal: Scenario A. Blue: Scenario B.")
table(["Use of the Scenario A budget", "USD"], [[n, K(v)] for n, v in M.USE_OF_FUNDS] + [["Total budget", K(M.BUDGET_A)]],
      widths=[5.2, 1.4], total_row=True, font_size=9)
table(["How the budget was sized", "USD"], [
    [f"Lowest cash with no outside money (month {M.NEED_A_MONTH}, all of Year 1 prepaid)", K(M.NEED_A_RAW)],
    ["Plus 10% contingency", K(M.NEED_A_RAW * M.CONTINGENCY)],
    ["Plus cash cushion", K(M.BUFFER_A)],
    ["Budget A, rounded up to USD 50,000", K(M.BUDGET_A)],
    [f"Scenario B — orders only (partners pay the USD {K(M.SETUP_TOTAL)} set-up)", K(M.FACILITY_B)],
], widths=[5.2, 1.4], total_row=False, font_size=9)

# =====================================================================
# 13. INVESTMENT SCENARIOS
# =====================================================================
doc.add_page_break()
h1("13", "Investment Scenarios")
h2(f"Scenario A — full budget (USD {K(M.BUDGET_A)}) for a share of the project")
para("The investor provides the whole budget for the Haier Energy project: Egypt, Sudan, Algeria and Libya, the "
     "after-sales unit, marketing and set-up. In return they get a share of the project. The share depends on how the "
     f"project is valued before the investment. The founders' USD {K(M.FOUNDERS_INVESTED)} is counted in that value, which raises the "
     "founders' side.", space_after=6)
table(["Valuation method", "Value before investment", "Investor share", "IRR", "Multiple"], [
    ["1. Cost — what the founders have put in", K(M.PRE_MONEY_COST), P(M.SHARE_COST), P0(M.RET_A['cost']['irr']), f"{M.RET_A['cost']['moic']:.1f}×"],
    ["2. Earnings — 4 × Year-2 project profit", K(M.PRE_MONEY_EARN), P(M.SHARE_EARN), P0(M.RET_A['earn']['irr']), f"{M.RET_A['earn']['moic']:.1f}×"],
    ["3. Suggested — midpoint of 1 and 2", K(M.PRE_MONEY_REC), P(M.SHARE_REC), P0(RA['irr']), f"{RA['moic']:.1f}×"],
], widths=[2.6, 1.3, 1.0, 0.8, 0.9], total_row=True, font_size=9)
para("Method 1 is the investor's best case and Method 2 the founders' best case. NORCO suggests Method 3, which counts both "
     "the money already invested and the profits the plan expects.", 9, False, MUTED, italic=True)
add_chart("ownership.png", 6.0)
table(["Investor at the suggested value", "At signing", *YH], [
    ["Cash flow (share of profit paid + Year-5 sale)", *[neg(v) for v in RA["cf"]]],
], widths=[2.0, 0.78, 0.76, 0.76, 0.76, 0.76, 0.78], font_size=8.5)
para(f"Assumes each year's profit is paid out the following year, and the investor's share is sold at 5 × the Year-5 "
     f"profit. Return: {RA['irr']*100:.0f}% a year, {RA['moic']:.1f}× the money over five years. For discussion; "
     "subject to a signed shareholders' agreement.", 9, False, MUTED, italic=True)
h2(f"Scenario B — order finance (USD {K(M.FACILITY_B)}): 10% after 6 months, 20% after one year")
para("The investor pays for the orders NORCO cannot yet cover from its own sales, on the same terms as NORCO's "
     "arrangement with Mr. Rashed Al Yafi. The investor takes no shares. The partners pay the one-time set-up "
     f"themselves (USD {K(M.SETUP_TOTAL)}).", space_after=6)
table(["Amount", "After 6 months (10%)", "After 12 months (20%)", "Over 24 months"],
      [[f"USD {K(a)}", K(a*0.1), K(a*0.2), K(a*0.4)] for a in (250000, 500000, 750000, M.FACILITY_B)],
      widths=[1.6, 1.7, 1.7, 1.6], font_size=9)
table(["Cost of orders (UAE price + Egypt costs)", "Cost", "10% at 6 months", "20% at 12 months"],
      [[k_, K(v), K(v*0.1), K(v*0.2)] for k_, v in M.ORDER_COST_UAE.items()],
      widths=[2.8, 1.3, 1.25, 1.25], font_size=9)
bullet([("Covered by the price. ", True), ("Every Egypt order already carries a 10% investor allowance (about USD 80,000 an order).", False)])
bullet([("Secured on goods. ", True), ("Money is tied to specific Vestwoods orders and the stock and receivables they create.", False)])
bullet([("Repaid from Year 2. ", True), (f"From month 13 Vestwoods credit and profits let NORCO repay the capital at month {M.REPAY_B}; "
        "the investor can instead roll it for more 6-month cycles.", False)])
add_chart("investor_returns.png", 6.0)
h2("Comparison")
table(["", "Scenario A", "Scenario B"], [
    ["Investor money", f"USD {K(M.BUDGET_A)}", f"USD {K(M.FACILITY_B)}"],
    ["Partners' extra money", "None", f"USD {K(M.SETUP_TOTAL)} set-up"],
    ["Investor return", f"{RA['irr']*100:.0f}% a year; share of profits + exit", f"20% a year; USD {K(M.TF_RETURN_TOTAL)} over 24 months"],
    ["Partners keep", f"{P(1 - M.SHARE_REC)} of the project", "100% of the project"],
    ["5-year project profit after tax", KM(sum(PA["group_np"])), KM(sum(PB["group_np"]))],
], widths=[1.8, 2.4, 2.4], align_right_from=9, font_size=9)

# =====================================================================
# 14. RISKS
# =====================================================================
h1("14", "Risks and How They Are Managed")
table(["Risk", "Impact", "How it is managed"], [
    ["Prices above the market (Section 5)", "High", f"Lead with cash clients and projects; negotiate FOB; review UAE price layers; Egypt still profitable with prices up to ~{P0(M.BREAKEVEN_PRICE_CUT)} lower"],
    ["Egyptian pound weakens", "High", "Planning rate 65 vs bank ~54; prices reviewed with each order"],
    ["Year-1 prepayment to Vestwoods", "Medium", "Budget sized on the monthly cash plan + 10% contingency; credit from month 13"],
    ["Export orders slower than planned", "Medium", "Advance/LC terms mean no stock is shipped unpaid; containers only ordered against buyer commitment"],
    ["Late payment on wholesale cheques", "Medium", "Wholesale only 10% of units; cheques within 60 days"],
    ["Supplier or quality problems", "Medium", "Haier Energy group supplier; warranty claims to Vestwoods; 1.5% provision; own service team"],
    ["Customs or tax changes", "Medium", "Duty checked per product code; licensed importer of record"],
    ["Partner disagreements", "Medium", "Shares and roles in a signed shareholders' agreement before investment"],
], widths=[1.9, 0.7, 4.0], align_right_from=9, font_size=8.5)

# =====================================================================
# 15. ROADMAP & NEXT STEPS
# =====================================================================
h1("15", "Roadmap & Next Steps")
table(["When", "Milestone"], [
    ["Dec 2026 – Jan 2027", "Investor chooses Scenario A or B; term sheet; OjOMoney partnership signed; factory registration (GOEIC) filed; first shipment arrives"],
    ["Feb – Apr 2027", "Money received (February); second order (2 containers) placed; installer programme and digital campaigns live"],
    ["May – Jul 2027", "5th Settlement showroom opens; first exhibition; first multi-branch client roll-outs"],
    ["Aug – Oct 2027", f"Lowest cash point ({M.MONTHS_Y1[M.NEED_A_MONTH-1]}); export agreements signed with Sudan, Algeria and Libya buyers"],
    ["Nov 2027 – Jan 2028", "Second exhibition; maintenance-contract campaign; Vestwoods credit terms agreed for Year 2"],
    ["Year 2 (from Feb 2028)", "Egypt 3 containers every 3 months; exports start: 2 containers every 3 months to each of Sudan, Algeria, Libya; Scenario B capital repaid at month 24"],
    ["Years 3–5", "Egypt 14 → 16 containers a year (4 per order); exports 24 containers a year; service unit grows with the installed base"],
], widths=[1.5, 5.1], align_right_from=9, font_size=9)
h2("Points to confirm")
for n in [
    "Prices: the market check shows most v11 prices are 1.6–2.2× comparable products. Agree the pricing and cost actions in Section 5.3 before scaling.",
    f"First shipment: USD {K(M.FIRST_ORDER_CIF)} CIF Egypt, valued at USD {K(M.FIRST_ORDER_UAE_PRICE)} at the UAE price (+35%).",
    "Exports: container numbers and margins come from the earlier plans; confirm with the Sudan buyer and the Algeria and Libya partners.",
    "Vestwoods credit from month 13 is expected, not yet signed.",
    "Rents for the 5th Settlement showroom, warehouse and office are estimates until the leases are signed (Section 10.1).",
    "Factory registration (GOEIC) is budgeted at USD 8,000, the top of the USD 5,000–8,000 range.",
    "Maintenance-contract price and take-up are assumptions to test with the first clients.",
    "Valuation and shares are for discussion; OjOMoney is shown at 15% (range 12–15%).",
]:
    bullet(n)
para(space_after=8)
para("Full figures: NORCO_Vestwoods_Investor_Model.xlsx (18 sheets, formula-driven).", 9, False, MUTED, WD_ALIGN_PARAGRAPH.CENTER, italic=True)
doc.save(OUT)
print("docx written:", OUT)
