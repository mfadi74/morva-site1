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
PA, FA = M.PA, M.SIM_A["f"]
RA = M.RET_A["rec"]
YH = M.YEARS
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
para("Egypt   |   Five years, January 2027 – December 2031", 12.5, False, TEAL, WD_ALIGN_PARAGRAPH.CENTER, space_after=18, italic=True)
t = doc.add_table(rows=1, cols=1); t.alignment = WD_TABLE_ALIGNMENT.CENTER; no_borders(t)
c = t.rows[0].cells[0]; shade(c, "C8892A"); cell_margins(c, 140, 140, 200, 200)
p = c.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after = Pt(3)
run(p, "The investment", 15, True, WHITE)
for line in (f"USD {K(M.BUDGET_A)} in December 2026 for {P0(M.SHARE_REC)} of NORCO Egypt (new shares)",
             f"Founders have already invested USD {K(M.FOUNDERS_INVESTED)}"):
    pp = c.add_paragraph(); pp.alignment = WD_ALIGN_PARAGRAPH.CENTER; pp.paragraph_format.space_after = Pt(0)
    run(pp, line, 10.5, False, RGBColor(0xFF, 0xF4, 0xDF))
para(space_after=18)
para("Prepared by  Fadi Jannan — Chairman & CEO, NOR CO General Trading", 10.5, True, INK, WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
para("Dubai, UAE  ·  Cairo, Egypt   |   www.norcotrading.com", 9.5, False, MUTED, WD_ALIGN_PARAGRAPH.CENTER, space_after=12)
para("December 2026  ·  Version 10.0  ·  Built on the v11 pricing & cost model and the V4 plan  ·  Strictly Private & Confidential",
     9, True, MUTED, WD_ALIGN_PARAGRAPH.CENTER)
doc.add_page_break()
footer = sec.footer.paragraphs[0]; footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
run(footer, "NORCO  ·  Haier Energy / Vestwoods Business Plan & Investment Proposal v10  ·  Strictly Private & Confidential", 7.5, False, MUTED)

# =====================================================================
# 1. EXECUTIVE SUMMARY
# =====================================================================
h1("1", "Executive Summary")
para("NORCO imports Vestwoods (Haier Energy) lithium batteries, hybrid inverters and all-in-one power units. "
     "NOR CO General Trading L.L.C. (Dubai, Meydan Free Zone) buys from Vestwoods and supplies NORCO Egypt, which sells "
     "installed and delivered to multi-branch cash clients, wholesale dealers and its own showrooms. The plan covers Egypt "
     "from January 2027 to December 2031; exports to Sudan, Algeria and Libya are kept as later upside.", space_after=6)
para(f"The founders have already put USD {K(M.FOUNDERS_INVESTED)} into the business: the first shipment (USD "
     f"{K(M.FIRST_ORDER_UAE_PRICE)} plus USD {K(M.FIRST_ORDER_CUSTOMS)} customs), the CRM (USD {K(M.CRM_COST)}), the "
     f"6th October showroom, licences and the costs of August–December 2026. A month-by-month cash plan shows the "
     f"business needs about USD {K(M.NEED_A_RAW)} of outside money at its lowest point ({M.month_label(M.NEED_A_MONTH-1).replace('-27', ' 2027')}). "
     f"NORCO asks for USD {K(M.BUDGET_A)} in December 2026, for new shares. This includes a 10% contingency and a cash "
     f"cushion, and it pays in the capital increase to EGP {M.CAPITAL_NEW_EGP:,} that NORCO Egypt needs to import in its own name.", space_after=8)
kpi_band([(KK(M.FOUNDERS_INVESTED), "ALREADY INVESTED BY FOUNDERS"), (KK(M.BUDGET_A), "INVESTMENT NEEDED (DEC 2026)"),
          (KM(sum(PA["group_revenue"])), "5-YEAR REVENUE"), (KM(sum(PA["group_np"])), "5-YEAR NET PROFIT")])
h2("Why invest")
bullet([("The founders invested first. ", True), (f"USD {K(M.FOUNDERS_INVESTED)} is already in, {P0(M.FOUNDERS_INVESTED/(M.FOUNDERS_INVESTED+M.BUDGET_A))} "
        "of all the money behind this plan. The first container of stock is paid for and cleared.", False)])
bullet([("A careful start. ", True), ("Sales start at one container every two months, step up to three containers a quarter from "
        "September 2027 and then grow 20% a year. Extra staff start only when sales step up; there is no second showroom.", False)])
bullet([("Profit on every container. ", True), (f"Each container sold earns about USD {K(M.PC['gross_contrib'])} after installation, "
        "delivery and warranty cover; Year 1 is profitable after all running costs.", False)])
bullet([("Mostly cash sales. ", True), ("65% of units go to multi-branch cash clients who pay on delivery; wholesale cheques clear within 60 days.", False)])
bullet([("A partner for market entry. ", True), ("OjOMoney handles registrations, sales contracts, B2B and B2C set-up in return for "
        "shares instead of cash fees.", False)])
h2("An important finding from the market check")
para(f"We compared NORCO's new price list (December 2026) with prices advertised in Egypt in November–December 2026 (Section 5). "
     f"NORCO's 5–16 kWh batteries and 20 kW inverter are {M.MARKET_RANGE} the price of comparable products, even after "
     "removing installation and delivery; the 6 kW hybrid inverter is in line with the market. Egypt profit disappears if prices "
     f"must fall by about {P0(M.BREAKEVEN_PRICE_CUT)}, and Section 5.3 sets out how to bring costs down. Investors will "
     "check these prices, so the plan addresses them openly.", space_after=6)
h2("The offer at a glance")
table(["", "The investment"], [
    ["Amount and timing", f"USD {K(M.BUDGET_A)}, paid in December 2026"],
    ["What the investor gets", f"{P0(M.SHARE_REC)} of NORCO Egypt (new shares); implied company value before the investment USD {K(round(M.PRE_REC, -4))}"],
    ["Expected return", f"{RA['irr']*100:.0f}% a year (IRR), {RA['moic']:.1f}× the money over five years"],
    ["What the money pays for", f"Capital increase to EGP {M.CAPITAL_NEW_EGP:,}, set-up, stock orders, running costs until sales catch up, contingency"],
    ["Other new shareholder", f"OjOMoney, for services instead of fees (modelled at {P0(M.OJO_MODEL)})"],
], widths=[1.8, 4.8], align_right_from=9, font_size=9)

# =====================================================================
# 2. COMPANY, OWNERSHIP & READINESS
# =====================================================================
doc.add_page_break()
h1("2", "Company, Ownership & Readiness")
bullet([("NOR CO General Trading L.L.C. (UAE, Meydan Free Zone) — ", True), ("buys from Vestwoods, ships, and supplies NORCO Egypt "
        "at the UAE price (shipped cost + 2.5% UAE costs + 15% mark-up + 10% allowance). Developed NORCO's CRM. "
        "Chairman & CEO: Fadi Jannan.", False)])
bullet([("NORCO Egypt (Norco Trade and Export) — ", True), ("imports into Egypt and sells through three channels with installation, "
        "delivery and after-sales service. Managing Director: Nour Al Agha.", False)])
h2("Capital increase")
para(f"NORCO Egypt's registered capital is EGP {M.CAPITAL_NOW_EGP:,}. To import directly in its own name it must rise to "
     f"EGP {M.CAPITAL_NEW_EGP:,} before the end of December 2026. The lawyer and all paperwork cost about EGP {M.LAWYER_EGP:,} "
     f"(USD {K(M.LAWYER_USD)}). The investor's money pays in the extra EGP {M.CAPITAL_INCREASE_EGP:,} (USD {K(M.CAPITAL_INCREASE_USD)}); "
     "this money stays in the company's bank and pays for stock.", space_after=6)
h2("Partners")
table(["Shareholder", "Today", f"After OjOMoney ({P0(M.OJO_MODEL)}) and the investor"],
      [[n, P0(w), P0(a)] for (n, w), (_, a) in zip(M.PARTNERS_NOW, M.CAP_TABLE)] +
      [["OjOMoney (services for shares)", "—", P0(M.CAP_TABLE[3][1])], ["New investor", "—", P0(M.CAP_TABLE[4][1])]],
      widths=[3.0, 1.2, 2.4], align_right_from=1, font_size=9.5)
para("Today's shares are as registered (80 / 10 / 10). "
     "OjOMoney and the investor receive new shares; the shares after the investment are as agreed by the partners.", 9, False, MUTED, italic=True)
h2("Ready to trade")
table(["Item", "Status"], [
    ["Showroom — 6th October City", "Renovated, furnished and trading; lease June 2026 – June 2028 at EGP 10,000 a month"],
    ["First shipment", f"Paid and cleared: USD {K(M.FIRST_ORDER_UAE_PRICE)} of product (USD {K(M.FIRST_ORDER_CIF)} CIF Egypt) plus USD {K(M.FIRST_ORDER_CUSTOMS)} customs; about one container of stock"],
    ["CRM", "Full CRM software, developed by NOR CO UAE and owned by NORCO"],
    ["Legal", "Egypt company registered and licences in place; capital increase and import registration by end December 2026; UAE licence active"],
    ["Office — 5th Settlement", "Small office for management and admin, up to EGP 25,000 a month"],
], widths=[2.2, 4.4], align_right_from=9, font_size=9.5)

# =====================================================================
# 3. MONEY ALREADY INVESTED
# =====================================================================
doc.add_page_break()
h1("3", "Money Already Invested by the Founders")
para("The founders have paid for everything needed to start trading, including the first shipment. This money is set "
     "against the new investment when the investor's share is worked out (Section 13).", space_after=6)
rows = [[d, dt, orig, K(usd)] for d, dt, orig, usd, _ in M.PRE_OP]
rows.append(["Subtotal — pre-operation costs", "", "", K(M.PRE_OP_TOTAL)])
table(["Pre-operation item", "Date", "Original amount", "USD"], rows, widths=[3.4, 1.0, 1.3, 0.9], align_right_from=3, font_size=8.5, total_row=True)
table(["Already invested", "USD"], [[n, K(v)] for n, v in M.FOUNDERS_CAPITAL] + [["Total already invested", K(M.FOUNDERS_INVESTED)]],
      widths=[5.2, 1.4], total_row=True, font_size=9)
table(["Already invested compared with the investment needed", "USD"], [
    ["Already invested by the founders", K(M.FOUNDERS_INVESTED)],
    ["New investment needed (December 2026)", K(M.BUDGET_A)],
    ["Total money behind the plan", K(M.FOUNDERS_INVESTED + M.BUDGET_A)],
    ["Founders' part of the total", P0(M.FOUNDERS_INVESTED / (M.FOUNDERS_INVESTED + M.BUDGET_A))],
], widths=[5.2, 1.4], total_row=False, font_size=9)
para("The first shipment is counted at what was paid (the UAE price: CIF Egypt plus UAE costs and mark-up), as for every "
     "later order. Customs of USD 26,000 include VAT.", 9, False, MUTED, italic=True)

# =====================================================================
# 4. MARKET ANALYSIS
# =====================================================================
doc.add_page_break()
h1("4", "Market Analysis")
bullet([("Egypt — ", True), ("the power cuts of 2023–24 and the national push for renewables (42% target by 2030) "
        "created steady demand for batteries from homes, shops, solar users and businesses with many branches.", False)])
bullet([("Who buys — ", True), ("multi-branch businesses (banks, chains, pharmacies, telecom sites), villas and homes in the new "
        "Cairo cities, solar installers and dealers, and commercial and industrial sites.", False)])
h2("Export upside (not in the base plan)")
para("NORCO holds Haier Energy distribution rights for Egypt and Africa. Earlier plans included Sudan (committed buyer, 50% advance + "
     "50% on delivery, 25% margin), Algeria (100% LC, 20%) and Libya (advance or LC, 25%). They are left out of the base plan. "
     f"If each took 2 containers every 3 months from 2028, five-year profit after tax would rise from {KM(sum(PA['group_np']))} to "
     f"{KM(sum(M.P_UP['group_np']))} (workbook sheet Export Upside), with no extra outside money needed because buyers pay in advance.", space_after=6)
h2("SWOT")
table(["Strengths", "Weaknesses"], [
    ["Haier Energy brand; installed, delivered and serviced; founders invested; showroom trading; first container of stock paid; own CRM; partner paid in shares",
     "Prices well above the Egyptian market (Section 5); one supplier; Year-1 orders prepaid; small sales volume in the first months"],
], widths=[3.3, 3.3], align_right_from=9, font_size=9)
table(["Opportunities", "Threats"], [
    ["Multi-branch clients (banks, chains, telecom sites) wanting one supplier; solar growth; service contracts; export rights for Africa",
     "Cheaper Chinese brands (Felicity, Dyness, MUST, Eastman); currency moves; customs changes; slow start in sales"],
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
     "1.5× will be hard to hold with homes and dealers. The new price list (about 7% lower per order than v11) narrows the gap but does not close it.", space_after=6)
h2("5.3 Actions before scaling")
for b in [
    "Negotiate Vestwoods FOB prices against Felicity and Dyness benchmarks, starting with the 5 kWh and 10 kWh batteries.",
    f"Review the UAE price layers on Egypt sales (15% mark-up + 10% investor allowance + 2.5% costs). With no order-finance investor, the 10% allowance (about USD 27,000 a container) could be cut from the Egypt price.",
    "Price in EGP at a planning rate closer to the bank rate (about 54 in November 2026) plus a smaller buffer than 65.",
    "Lead with cash clients and C&I/telecom projects, where installation, service and one supplier matter more than box price.",
    "Test real prices in Year 1: track win/loss against Felicity, Dyness and MUST quotes for every lead.",
]:
    bullet(b)

# =====================================================================
# 6. PRODUCTS & CHANNELS
# =====================================================================
h1("6", "Products, Pricing & Sales Channels")
para("NORCO's price list (founder, December 2026), in EGP including 14% VAT. Products marked * are in the current order mix "
     "(seven products, 372 units a container); the plan's revenue is calculated from these prices. Installed prices are assumed to "
     "include EGP 12,500 installation and EGP 1,500 delivery, as in v11.", space_after=6)
table(["Code", "Product", "Spec", "Cash clients", "Wholesale", "Retail"],
      [[c_ + (" *" if ino else ""), p_, s_, K(a), K(b), K(r__)] for c_, p_, s_, a, b, r__, ino in M.PRICE_LIST],
      widths=[0.8, 1.5, 1.45, 0.95, 0.95, 0.95], align_right_from=3, font_size=7.5)
table(["Channel", "Share of units", "NORCO margin", "Payment", "Who sells"], [
    ["Cash clients (multi-branch)", "65%", "8% of pre-VAT price", "On delivery", "Sales Manager & team; OjOMoney contracts"],
    ["Wholesale dealers", "10%", "12%", "Cheques within 60 days", "Sales team; OjOMoney partnerships"],
    ["NORCO retail (installed)", "25%", "35% above the higher channel price", "At the showroom", "Showroom teams"],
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
    ["Multi-branch clients (banks, chains, pharmacies, telecom sites)", "Same backup at every branch; one supplier; service", "Installed packages + maintenance contract; cash price", "Key-account sales (Sales Manager, OjOMoney contracts)"],
    ["Villas & homes in new Cairo cities", "Silent backup during power cuts; solar storage", "Installed systems; finance via partners", "Showrooms, Facebook/Instagram, WhatsApp"],
    ["Solar installers & dealers", "Reliable stock, margin, technical support", "Dealer price, training, certification, demo kits", "Installer programme, WhatsApp broadcast"],
    ["Commercial & industrial", "Larger storage, inverters, payback", "Project quotes, site surveys", "Key accounts, exhibitions"],
], widths=[1.6, 1.6, 1.8, 1.6], align_right_from=9, font_size=8)
h2("7.3 Channels and activities")
for t_, d in [
    ("Key accounts: ", "target list of 40 multi-branch companies; site surveys; pilot at 2–3 branches, then roll-out pricing per branch."),
    ("Installer & dealer programme: ", "monthly training days in Cairo, a NORCO-certified installer badge, demo kits and a referral fee; target 60 certified installers in Year 1."),
    ("Showroom: ", "6th October demo wall showing a live system, power-cut simulation and the Vestwoods app."),
    ("Digital & social: ", "Arabic-first posts on Facebook and Instagram (3–4 a week plus daily stories); Meta lead ads; Google Arabic search ads (بطارية ليثيوم مصر، انفرتر شمسي); Kling AI short videos; Canva brand kit."),
    ("WhatsApp Business API: ", "one number for enquiries with auto-reply; broadcast lists for installers, dealers and clients; monthly offers."),
    ("Exhibitions: ", "two Cairo energy exhibitions a year (solar and storage shows) with live demos and installer sign-ups."),
]:
    bullet([(t_, True), (d, False)])
h2("7.4 Year-1 launch calendar")
table(["When", "Activity"], [
    ["Jan–Feb 2027", "Brand kit, Arabic content, WhatsApp API, first installer training; key-account target list"],
    ["Mar–Apr 2027", "First exhibition; Meta and Google campaigns live; first pilots with multi-branch clients"],
    ["May–Aug 2027", "Summer power-cut campaign; case studies from first installations"],
    ["Sep–Oct 2027", "Sales step-up campaign; installer referral programme"],
    ["Nov–Dec 2027", "Second exhibition; maintenance-contract campaign to the installed base; Year-2 dealer agreements"],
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
h1("8", "Sales Plan, Operations & Supplier Terms")
h2("Sales and order plan")
table(["", *YH], [
    ["Containers sold", *[f"{v:.1f}" for v in PA["cont_sold"]]],
    ["Containers ordered", *[str(v) for v in PA["cont_ordered"]]],
    ["Units sold", *[K(v) for v in PA["units"]]],
], widths=W5, font_size=9)
para("Founder's plan: one container sold every two months for the first eight months (January–August 2027), then three "
     "containers every three months, growing 20% a year with market needs and marketing. Orders are placed every three months "
     "in whole containers; each arrives two months later and covers the next three months of sales. Year-1 orders: "
     + ", ".join(f"{M.month_label(t)} {c}" for t, c in enumerate(PA['orders'][:12]) if c) + " containers.", space_after=6)
table(["Step", "What happens", "Timing"], [
    ["1. Order", "NOR CO UAE orders from Vestwoods every 3 months", "Month 0"],
    ["2. Shipping", "China to Alexandria; USD 9,300 freight per container", "Months 0–2"],
    ["3. Customs", "Duty 8.77%, advance tax 1%, importer's commission 2.5%, handling EGP 100,000 per container", "Month 2"],
    ["4. Sales", "Installed and delivered to cash clients, dealers and retail customers", "Months 2–5"],
    ["5. Next order", "Money from sales pays for the next order", "Every 3 months"],
], widths=[1.1, 4.4, 1.1], align_right_from=9, font_size=9)
h2("Supplier terms")
table(["Period", "Terms", "Effect on cash"], [
    ["Year 1 (2027)", "100% paid at order", f"Funding need peaks in {M.month_label(M.NEED_A_MONTH-1)}"],
    ["From month 13", "10% at order + 90% three months later (Vestwoods / Sinosure) — expected, not yet signed", "Releases most order money for three months; growth funds itself"],
], widths=[1.3, 2.8, 2.5], align_right_from=9, font_size=9)
para(f"Of each container's USD {K(M.LANDED_PER_ORDER/3)} landed cost, USD {K(M.CASH_OUT_PER_ORDER/3)} leaves NORCO "
     "(Vestwoods, freight and Egypt import costs). The UAE mark-up, the 10% allowance and the UAE cost share stay with NOR CO UAE.", space_after=6)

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
para(f"Feasible: start-up costs are USD {K(sum(v for n, v, _ in M.SETUP if M._svc(n)))} (van, tools, spare parts), the running cost in Year 1 is about USD "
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
para("The core team starts in January 2027; a second sales executive, a receptionist for the office and a second office boy start in "
     "September 2027 when sales step up. There is no 5th Settlement showroom. Year-1 headcount counts from each start month. OjOMoney supports sales contracts, B2B and B2C for shares; "
     "there are no sales commissions. "
     "Management salaries are in USD and treated as total cost; Egypt salaries include 18.75% employer social insurance. Installation is "
     "subcontracted at EGP 12,500 per installed unit (included in the order economics).", 9, False, MUTED, italic=True)
h2("10.1 Monthly running costs: showrooms, warehouse, office and other costs")
para("These are the fixed monthly costs of running NORCO Egypt, apart from salaries and marketing. They were checked against "
     "the v11 cost model (Opex sheet) and Investor Model V4 (Monthly P&L). Where the two differ, the plan uses the v11 figure "
     "in Egyptian pounds, because V4 priced Cairo rents in US dollars at three to four times the current market.", space_after=6)
orows = [[n, f"{v:,}", K(v / M.FX), src, v4] for n, v, st, src, v4 in M.OPEX_LINES if st <= M.SEP]
orows.append(["Total a month (Year 1)", f"{M.OPEX_FULL_EGP:,}", K(M.OPEX_FULL_EGP / M.FX), "", ""])
table(["Cost", "EGP / month", "USD / month", "Source", "V4 had"], orows,
      widths=[2.3, 0.85, 0.75, 2.0, 0.7], align_right_from=1, total_row=True, font_size=8)
later = [l for l in M.OPEX_LINES if l[2] > M.SEP]
para("Added later: "
     + "; ".join(f"{n.split(' (')[0]} EGP {v:,} a month" for n, v, st, *_ in later) + ". "
     f"Monthly running costs with salaries: about USD {K(M.EGYPT_CORE_OPEX[0] / 12)} a month in Year 1 "
     f"(salaries USD {K(M.EGYPT_STAFF[0] / 12)}, running costs USD {K(M.EGYPT_PREMISES[0] / 12)}), before marketing "
     f"(USD {K(M.MARKETING[0] / 12)} a month) and the service team.", 9, False, MUTED, italic=True)
table(["One-time set-up costs", "USD"], [[n, K(v)] for n, v, _ in M.SETUP] + [["Total set-up", K(M.SETUP_TOTAL)]],
      widths=[5.2, 1.4], total_row=True, font_size=9)

# =====================================================================
# 11. FINANCIAL PLAN
# =====================================================================
doc.add_page_break()
h1("11", "Financial Plan")
h2("11.1 Profit per Egypt order")
add_chart("order_waterfall.png", 6.0, "One regular order (1,116 units) at the new price list; costs as in the founder's v11 cost model.")
h2("11.2 Five-year profit and loss (with the investment)")
pl = [
    ["Egypt containers sold", *[f"{v:.1f}" for v in PA["cont_sold"]]],
    ["Egypt net revenue", *[K(v) for v in PA["net_revenue"]]],
    ["Egypt gross contribution", *[K(v) for v in PA["gross_contrib"]]],
    ["After-sales service revenue", *[K(v) for v in PA["service_rev"]]],
    ["Egypt staff", *[f"({K(v)})" for v in PA["egypt_staff"]]],
    ["Showrooms, warehouse, office & running costs", *[f"({K(v)})" for v in PA["egypt_premises"]]],
    ["Marketing, service team, depreciation, one-off costs",
     *[f"({K(PA['marketing'][i] + PA['service_cost'][i] + PA['depreciation'][i] + PA['one_off'][i])})" for i in range(5)]],
    ["Egypt profit before tax", *[K(v) for v in PA["egypt_ebt"]]],
    ["Egypt net profit (22.5% tax)", *[K(v) for v in PA["egypt_np"]]],
    ["NOR CO UAE mark-up + 10% allowance on Egypt supply", *[K(PA["uae_markup"][i] + PA["uae_inv_allow"][i]) for i in range(5)]],
    ["NOR CO UAE net profit (9% tax)", *[K(v) for v in PA["uae_np"]]],
    ["Project revenue", *[K(v) for v in PA["group_revenue"]]],
    ["Project net profit after tax", *[K(v) for v in PA["group_np"]]],
]
table(["USD", *YH], pl, widths=W5, total_row=True, font_size=8.5)
add_chart("revenue_streams.png", 5.8)
add_chart("profit_trend.png", 5.8)
h2("11.3 Year-1 monthly cash flow (with the investment)")
def cf_rows(months):
    def s(cats, m): return sum(FA[c][m] for c in cats)
    groups = [("Egypt collections (incl. VAT recovered, service)", ["col_egypt", "vat_recovered", "service_rev"]),
              ("Investor capital (paid Dec 2026)", ["investor_in"]),
              ("Vestwoods, freight & UAE cost share", ["pay_supplier"]), ("Egypt import costs & VAT", ["pay_import"]),
              ("Installation, delivery, provision", ["pay_variable"]),
              ("Running costs (staff, premises, marketing, service)", ["opex_core", "opex_marketing", "opex_service"]),
              ("Set-up & equipment", ["capex"])]
    rows = [[lab, *[neg(s(c, m)) for m in months]] for lab, c in groups]
    rows.append(["Net cash flow", *[neg(sum(FA[c][m] for c in M.CATS)) for m in months]])
    rows.append(["Closing cash", *[neg(M.SIM_A["cash"][m]) for m in months]])
    return rows
for half in (range(0, 6), range(6, 12)):
    table(["USD", *[M.MONTHS_Y1[m] for m in half]], cf_rows(list(half)),
          widths=[2.0, 0.77, 0.77, 0.77, 0.77, 0.77, 0.77], total_row=True, font_size=7.5)
h2("11.4 Five-year cash flow (with the investment)")
def ys(cats, y): return sum(sum(FA[c][y*12:(y+1)*12]) for c in cats)
cf5 = [
    ("Egypt collections (incl. VAT recovered, service)", ["col_egypt", "vat_recovered", "service_rev"]),
    ("Investor capital (paid Dec 2026)", ["investor_in"]),
    ("Vestwoods, freight & UAE cost share", ["pay_supplier"]), ("Egypt import costs & VAT", ["pay_import"]),
    ("Installation, delivery, provision", ["pay_variable"]),
    ("Running costs", ["opex_core", "opex_marketing", "opex_service"]),
    ("Set-up & equipment", ["capex"]), ("Corporate taxes (prior year)", ["tax"]),
    ("Profit paid to owners (prior year)", ["dividends"]),
]
rows = [[lab, *[neg(ys(c, y)) for y in range(5)]] for lab, c in cf5]
rows.append(["Net cash flow", *[neg(ys(M.CATS, y)) for y in range(5)]])
rows.append(["Closing cash", *[neg(M.SIM_A["cash"][12*y+11]) for y in range(5)]])
table(["USD", *YH], rows, widths=W5, total_row=True, font_size=8.5)
para("Each year's profit is paid to the owners in May of the following year, keeping at least USD 250,000 in the bank. "
     "The investment is paid in December 2026 and shown in January 2027. Cash grows after Year 1 because of the Vestwoods credit from month 13.", 9, False, MUTED, italic=True)
h2("11.5 Sensitivity")
table(["Egypt prices", "Egypt net profit Year 2", "5-year project profit", "Lowest cash"],
      [[("Price list" if c_ == 0 else f"−{c_*100:.0f}%"), neg(e), neg(g), neg(lo)] for c_, e, g, lo in M.SENS_PRICE],
      widths=[1.4, 1.75, 1.75, 1.7], font_size=9)
table(["Egypt volume", "Egypt net profit Year 2", "5-year project profit", "Lowest cash"],
      [[f"{v*100:.0f}% of plan", neg(e), neg(g), neg(lo)] for v, e, g, lo in M.SENS_VOLUME], widths=[1.4, 1.75, 1.75, 1.7], font_size=9)
para("Lowest cash is after the investment. A 10% price cut would take cash below zero in Year 1 unless orders are slowed; "
     "prices are the main risk to watch.", 9, False, MUTED, italic=True)

# =====================================================================
# 12. THE INVESTMENT NEEDED
# =====================================================================
doc.add_page_break()
h1("12", "The Investment Needed")
add_chart("cash_curve.png", 6.2, "Group cash by month. Orange: with no outside money. Teal: with the investment, after profit payouts.")
table(["Use of the investment", "USD"], [[n, K(v)] for n, v in M.USE_OF_FUNDS] + [["Total investment", K(M.BUDGET_A)]],
      widths=[5.2, 1.4], total_row=True, font_size=9)
table(["How the amount was sized", "USD"], [
    [f"Lowest cash with no outside money ({M.month_label(M.NEED_A_MONTH-1)}, all of Year 1 prepaid)", K(M.NEED_A_RAW)],
    ["Plus 10% contingency", K(M.NEED_A_RAW * M.CONTINGENCY)],
    ["Plus cash cushion", K(M.BUFFER_A)],
    ["Investment, rounded up to USD 50,000", K(M.BUDGET_A)],
    [f"of which paid in as registered capital (EGP {M.CAPITAL_INCREASE_EGP:,})", K(M.CAPITAL_INCREASE_USD)],
], widths=[5.2, 1.4], total_row=False, font_size=9)
para(f"The investment is paid in December 2026 so the capital increase and import registration are done before trading "
     f"starts in January 2027. With it, cash never falls below USD {K(M.CASH_A_LOW)}. A 10% price cut or a slower sales start "
     "would use most of the cushion (Section 11.5).", 9, False, MUTED, italic=True)

# =====================================================================
# 13. THE INVESTOR'S SHARE AND OJOMONEY
# =====================================================================
doc.add_page_break()
h1("13", "The Investor's Share and OjOMoney")
h2(f"13.1 The investor: USD {K(M.BUDGET_A)} for new shares")
para("The investor's share depends on the company's value before the investment. The plan shows two ways to value it "
     f"and the agreed offer of {P0(M.SHARE_REC)} sits between them. The money the founders have already put in counts in that value, which "
     "protects their side.", space_after=6)
SR = M.SH
table(["Valuation method", "Company value before", "Investor share", "IRR", "Multiple"], [
    ["1. Cost — money already invested", K(M.PRE_COST), P0(SR['cost']['inv']), P0(M.RET_A['cost']['irr']), f"{M.RET_A['cost']['moic']:.1f}×"],
    ["2. Profit — 4 × Year-2 profit after tax", K(M.PRE_EARN), P0(SR['earn']['inv']), P0(M.RET_A['earn']['irr']), f"{M.RET_A['earn']['moic']:.1f}×"],
    [f"3. Agreed offer — {P0(M.SHARE_REC)} for the investment", K(round(M.PRE_REC, -4)), P0(SR['rec']['inv']), P0(RA['irr']), f"{RA['moic']:.1f}×"],
], widths=[2.6, 1.3, 1.0, 0.8, 0.9], total_row=True, font_size=9)
para(f"Method 1 is the investor's best case (most of the company for USD {K(M.BUDGET_A)}) and Method 2 the founders' "
     f"best case. NORCO offers {P0(M.SHARE_REC)}, between the two, which implies a company value of USD {K(round(M.PRE_REC, -4))} before the investment. OjOMoney's services are "
     "counted in that value.", 9, False, MUTED, italic=True)
add_chart("investor_returns.png", 6.0)
table([f"Investor at the agreed {P0(M.SHARE_REC)}", "Dec 2026", *YH], [
    ["Cash flow (profit share paid + Year-5 sale)", *[neg(v) for v in RA["cf"]]],
], widths=[2.0, 0.78, 0.76, 0.76, 0.76, 0.76, 0.78], font_size=8.5)
para("Assumes each year's profit is paid out in May of the following year, keeping USD 250,000 in the bank, and the "
     "investor's share is sold at 5 × Year-5 profit. For discussion; subject to a signed shareholders' agreement.", 9, False, MUTED, italic=True)
h2("13.2 OjOMoney: services for shares")
para("OjOMoney will provide product and quality registrations, sales contracts, B2B and B2C set-up in return for new "
     "shares, with no cash fees. This replaces its services contract of 15 December 2026 (EGP 2.75 million one-off less "
     "EGP 115,000, plus monthly fees). The services are priced from OjOMoney's own fee list:", space_after=6)
table(["Service", "Basis", "USD"],
      [[n, b, K(e / M.FX)] for n, b, e in M.OJO_SERVICES] +
      [["2% success fee on B2B partnership sales, 5 years", "OjOMoney contract", K(M.OJO_SUCCESS_USD)],
       ["Value of OjOMoney's services (V)", "", K(M.OJO_VALUE)]],
      widths=[3.0, 2.6, 1.0], align_right_from=2, total_row=True, font_size=8.5)
para(f"OjOMoney's own formula gives a share of V ÷ (company value + V), capped at 25% and earned 20% a year over five years. "
     f"At the agreed company value that is {P0(SR['rec']['ojo_raw'])}; at the cost value it reaches the 25% cap. "
     f"The 12–15% first discussed would match a company value of only USD {K(M.OJO_PRE_FOR_15)} – {K(M.OJO_PRE_FOR_12)}; the partners have set OjOMoney's share at {P0(M.OJO_MODEL)} after the investment.", space_after=6)
bullet([("Recommendation: ", True), (f"offer {P0(M.OJO_MODEL)}, earned 20% a year against agreed targets — registrations "
        "completed, partnership contracts signed, the B2C process running — with buy-back of unearned shares if the "
        "partnership ends early. The cap table in this plan uses this share.", False)])
add_chart("ownership.png", 6.0)

# =====================================================================
# 14. RISKS
# =====================================================================
h1("14", "Risks and How They Are Managed")
table(["Risk", "Impact", "How it is managed"], [
    ["Prices above the market (Section 5)", "High", f"Lead with cash clients and projects; negotiate FOB; review UAE price layers; Egypt still profitable with prices up to ~{P0(M.BREAKEVEN_PRICE_CUT)} lower"],
    ["Egyptian pound weakens", "High", "Planning rate 65 vs bank ~54; prices reviewed with each order"],
    ["Year-1 prepayment to Vestwoods", "Medium", "Budget sized on the monthly cash plan + 10% contingency; credit from month 13"],
    ["Sales slower than planned", "Medium", "Orders follow sales every 3 months; 10% contingency and cash cushion; extra staff only start when sales step up"],
    ["Capital increase or registration delayed", "Medium", "Investor pays in December 2026; OjOMoney handles registrations; first shipment already cleared"],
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
    ["December 2026", f"Investor signs and pays USD {K(M.BUDGET_A)}; capital increased to EGP 2,000,000; OjOMoney agreement (shares for services) signed; registrations filed"],
    ["Jan – Mar 2027", "Sales from the first shipment; second order (2 containers) placed in January; installer programme and digital campaigns live"],
    ["Apr – Aug 2027", "One container sold every two months; first exhibition; first multi-branch client roll-outs"],
    ["Sep – Dec 2027", f"Extra sales staff start; sales step up to 3 containers a quarter; lowest cash point ({M.month_label(M.NEED_A_MONTH-1)}); Vestwoods credit terms agreed"],
    ["2028", "About 14 containers sold (+20%); Vestwoods credit from month 13; first profit paid to shareholders in May"],
    ["2029–2031", "+20% a year to about 25 containers in 2031; Alexandria point of sale from 2029; exports to Sudan, Algeria and Libya when buyers commit"],
], widths=[1.5, 5.1], align_right_from=9, font_size=9)
h2("Points to confirm")
for n in [
    f"Prices: the market check shows most NORCO prices are still {M.MARKET_RANGE} comparable products. Agree the pricing and cost actions in Section 5.3 before scaling.",
    f"OjOMoney's share: {P0(M.OJO_MODEL)} in the cap table; its own formula gives {P0(M.SH['rec']['ojo_raw'])} at the agreed value. Registrations are not priced by OjOMoney (EGP 250,000 estimate).",
    "Vestwoods credit from month 13 is expected, not yet signed.",
    "The warehouse rent is an estimate until the lease is signed (Section 10.1).",
    "Installed prices are assumed to include installation and delivery as in v11; confirm for the new price list.",
    "Maintenance-contract price and take-up are assumptions to test with the first clients.",
    "Valuation and shares are for discussion and need a signed shareholders' agreement.",
]:
    bullet(n)
para(space_after=8)
para("Full figures: NORCO_Vestwoods_Investor_Model.xlsx (20 sheets, formula-driven).", 9, False, MUTED, WD_ALIGN_PARAGRAPH.CENTER, italic=True)

doc.save(OUT)
print("docx written:", OUT)
