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
from i18n import tr, AR

ASSETS = os.path.join(os.path.dirname(__file__), "..", "assets_ar" if AR else "assets")
OUT = os.path.join(os.path.dirname(__file__), "..", "NORCO_Vestwoods_Business_Plan_AR.docx" if AR else "NORCO_Vestwoods_Business_Plan.docx")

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
    r = p.add_run(tr(text))
    r.font.size = Pt(size); r.font.bold = bold; r.font.italic = italic
    r.font.color.rgb = color; r.font.name = "Arial" if AR else "Calibri"
    return r

AR_BODY_PT = 14            # founder 18 Dec 2026: Arabic body paragraphs at 14 pt (headings, tables, cover, captions unchanged)
_in_body = False           # becomes True at the first section heading, so the cover keeps its sizes

def para(text="", size=10.5, bold=False, color=INK, align=None, space_after=6, space_before=0, italic=False, caption=False):
    if AR and _in_body and not caption and text and size <= 10.5:
        size = AR_BODY_PT
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.space_before = Pt(space_before)
    if align: p.alignment = align
    if text: run(p, text, size, bold, color, italic)
    return p

def h1(num, text):
    global _in_body
    _in_body = True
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
    bsz = AR_BODY_PT if AR else 10.5
    run(p, "▪  ", bsz, True, GOLD)
    if isinstance(text_runs, str): text_runs = [(text_runs, False)]
    for t, b in text_runs: run(p, t, bsz, b, INK)
    return p

def add_chart(name, width=6.4, caption=None):
    doc.add_picture(os.path.join(ASSETS, name), width=Inches(width))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    if caption:
        para(caption, 8.5, False, MUTED, WD_ALIGN_PARAGRAPH.CENTER, space_after=10, italic=True, caption=True)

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
run(p2, "EGYPT", 13, True, GOLD)
p3 = c.add_paragraph(); p3.alignment = WD_ALIGN_PARAGRAPH.CENTER; p3.paragraph_format.space_before = Pt(6)
p3.paragraph_format.space_after = Pt(0)
run(p3, "Vestwoods (Haier Energy) battery storage — installed and delivered", 10.5, False, RGBColor(0xC7, 0xD3, 0xDE))
para(space_after=18)
para("BUSINESS PLAN & INVESTMENT PROPOSAL", 20, True, NAVY, WD_ALIGN_PARAGRAPH.CENTER, space_after=4)
para("Egypt   |   Five years, January 2027 – December 2031", 12.5, False, TEAL, WD_ALIGN_PARAGRAPH.CENTER, space_after=18, italic=True)
t = doc.add_table(rows=1, cols=1); t.alignment = WD_TABLE_ALIGNMENT.CENTER; no_borders(t)
c = t.rows[0].cells[0]; shade(c, "C8892A"); cell_margins(c, 140, 140, 200, 200)
p = c.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after = Pt(3)
run(p, "The investment", 15, True, WHITE)
for line in (f"USD {K(M.BUDGET_A)} (December 2026 – February 2027) for {P0(M.SHARE_REC)} of NORCO Egypt (new shares)",
             f"Founders have already invested USD {K(M.FOUNDERS_INVESTED)}",
             f"Investor repaid in full from the 30% profit share by {2027 + M.INV_PAYBACK_YEAR} (Year 4), then in profit"):
    pp = c.add_paragraph(); pp.alignment = WD_ALIGN_PARAGRAPH.CENTER; pp.paragraph_format.space_after = Pt(0)
    run(pp, line, 10.5, False, RGBColor(0xFF, 0xF4, 0xDF))
para(space_after=18)
para("NORCO Egypt (Norco Trade and Export)  ·  Prepared by Fadi Jannan", 10.5, True, INK, WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
para("6th October City, Giza  ·  Cairo, Egypt   |   www.norcotrading.com", 9.5, False, MUTED, WD_ALIGN_PARAGRAPH.CENTER, space_after=12)
para("December 2026  ·  Version 12.0  ·  NORCO Egypt only  ·  Strictly Private & Confidential",
     9, True, MUTED, WD_ALIGN_PARAGRAPH.CENTER)
doc.add_page_break()
footer = sec.footer.paragraphs[0]; footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
run(footer, "NORCO  ·  Haier Energy / Vestwoods Business Plan & Investment Proposal v12  ·  Strictly Private & Confidential", 7.5, False, MUTED)

# =====================================================================
# INVESTOR PITCH (one page)
# =====================================================================
h1("", "The Investor Pitch")
para("Haier-group batteries for Egypt's homes and shops — sold through Egypt's biggest electronics chains, installed and delivered.",
     12, True, TEAL, space_after=8)
kpi_band([(KK(M.BUDGET_A), "INVESTMENT (DEC 2026 – FEB 2027)"), (P0(M.SHARE_REC), "SHARE OF NORCO EGYPT"),
          (f"{RA['irr']*100:.0f}%", "EXPECTED RETURN A YEAR"), (f"{RA['moic']:.1f}×", "MONEY BACK IN 5 YEARS"),
          (str(2027 + M.INV_PAYBACK_YEAR), "INVESTOR REPAID FROM PROFIT SHARE")])
for t_, d in [
    ("The problem. ", "Power cuts and rising electricity prices leave Egyptian homes and shops without reliable power. Most "
                     "backup on sale is unbranded, sold as a box, with no installation and no one to call."),
    ("The solution. ", "Vestwoods (Haier Energy) lithium batteries and inverters, delivered and installed, with warranty "
                      "handled with Vestwoods, and paid for in instalments through the retailer."),
    ("The market. ", f"Egypt's battery market is about USD {M.MARKET[0]['tam']/1e6:,.0f} million in 2027 and growing about 18% a year; "
                    f"solar capacity is set to nearly triple to 10 GW by 2031. NORCO targets {P(M.MARKET[0]['share_sam'])} of home and "
                    f"business storage in 2027 and {P(M.MARKET[4]['share_sam'])} by 2031."),
    ("How NORCO sells. ", "70% of units through Raya (62 branches, cash on delivery); 20% wholesale to dealers, electrical showrooms and "
                         "B2B clients on 60-day credit; 10% retail at NORCO's 6th October showroom. Eight staff; installation by a contractor per job."),
    ("What is already done. ", f"USD {K(M.FOUNDERS_INVESTED)} invested by the founders: the first container of stock is paid and "
                               "on its way (arriving mid-January 2027), the showroom is trading, the CRM and social media are set up and the company is licensed."),
    ("The numbers. ", f"Sales of USD {PA['group_revenue'][0]/1e6:.1f} million in 2027 rising to USD {PA['group_revenue'][4]/1e6:.1f} million "
                     f"in 2031; profit after tax of USD {sum(PA['group_np'])/1e6:.1f} million over five years, positive from Year 1."),
    ("The ask. ", f"USD {K(M.BUDGET_A)} for {P0(M.SHARE_REC)} of NORCO Egypt: " + f"USD {K(M.INVEST_SCHEDULE[0][1])} in December 2026 and USD {K(M.INVEST_SCHEDULE[1][1])} in early February 2027" + ". It pays in the capital increase to "
                 f"EGP 2,000,000 needed to import directly, covers set-up and stock paid in full on delivery in 2027, and keeps "
                 f"cash above USD {K(M.CASH_A_LOW)} in every month."),
    ("Investor repaid by Year 4. ", f"The investor's {P0(M.SHARE_REC)} share of profit after tax, paid out each December, adds up to "
                  f"USD {K(M.INV_CUM_PROFIT_SHARE[3])} by the end of 2030: the full USD {K(M.BUDGET_A)} is returned in Year 4 and the investor "
                  f"is USD {K(M.INV_CUM_PROFIT_SHARE[3] - M.BUDGET_A)} in profit before the stake is sold."),
    ("The return. ", f"A {P0(M.SHARE_REC)} share of profits paid each year, plus the value of the stake: about {RA['irr']*100:.0f}% a year "
                    f"and {RA['moic']:.1f}× the money over five years if the plan is met."),
]:
    bullet([(t_, True), (d, False)])
para("Main risks: prices above cheaper Chinese brands (prices cannot be negotiated with the supplier), a tight January 2027, and Raya's volume (Section 14).",
     9, False, MUTED, italic=True)
doc.add_page_break()

# =====================================================================
# 1. EXECUTIVE SUMMARY
# =====================================================================
h1("1", "Executive Summary")
para("NORCO imports Vestwoods (Haier Energy) lithium batteries, hybrid inverters and all-in-one power units. "
     "NORCO Egypt (Norco Trade and Export) buys them from its supplier at an agreed FOB price and sells them "
     "installed and delivered: 70% through Raya, 20% wholesale to dealers, electrical showrooms and B2B clients, and 10% retail. The plan covers Egypt "
     "from January 2027 to December 2031. The investment is in NORCO Egypt only.", space_after=6)
para(f"The founders have already put USD {K(M.FOUNDERS_INVESTED)} into the business: the first shipment (USD "
     f"{K(M.FIRST_ORDER_UAE_PRICE)} FOB plus USD {K(M.FIRST_ORDER_FREIGHT)} freight, USD {K(M.FIRST_ORDER_UAE_PRICE + M.FIRST_ORDER_FREIGHT)} CIF; USD {K(M.FIRST_ORDER_CUSTOMS)} customs and USD {K(M.FIRST_ORDER_HANDLING)} handling), the CRM (USD {K(M.CRM_COST)}), social media set-up (USD {K(M.SOCIAL_SETUP)}), the after-sales system (USD {K(M.AFTERSALES_SYSTEM)}), the "
     f"6th October showroom, licences, other one-time costs (USD {K(M.OTHER_ONE_TIME_PAID)}) and the costs of August–December 2026. A month-by-month cash plan shows that "
     f"each container sells within two months and pays for the next, so without outside money cash would dip only about USD {K(M.NEED_A_RAW)} below zero ({M.month_label(M.NEED_A_MONTH-1).replace('-27', ' 2027')}, when set-up and the two cars are paid). "
     f"NORCO asks for USD {K(M.BUDGET_A)} for new shares: " + f"USD {K(M.INVEST_SCHEDULE[0][1])} in December 2026 and USD {K(M.INVEST_SCHEDULE[1][1])} in early February 2027" + f". It pays in the capital increase to EGP {M.CAPITAL_NEW_EGP:,} that NORCO Egypt needs to import in its own name, "
     f"pays every 2027 container in full on delivery, and keeps cash above USD {K(M.CASH_A_LOW)} in every month.", space_after=8)
kpi_band([(KK(M.FOUNDERS_INVESTED), "ALREADY INVESTED BY FOUNDERS"), (KK(M.BUDGET_A), "INVESTMENT (DEC 2026 – FEB 2027)"),
          (KM(sum(PA["group_revenue"])), "5-YEAR REVENUE"), (KM(sum(PA["group_np"])), "5-YEAR NET PROFIT")])
h2("Why invest")
bullet([("The founders invested first. ", True), (f"USD {K(M.FOUNDERS_INVESTED)} is already in, {P0(M.FOUNDERS_INVESTED/(M.FOUNDERS_INVESTED+M.BUDGET_A))} "
        "of all the money behind this plan. The first container of stock is paid for and arrives in mid-January 2027.", False)])
bullet([("A lean team. ", True), ("Eight people (CEO, CFO, COO, a sales executive, an accountant, an administrative assistant, a driver and an office boy). Installation and delivery "
        "are done by a contractor paid per job, and the products need no after-sales service contract. A container arrives every two months: "
        "one at a time in 2027, two from November 2028 and three from November 2030.", False)])
bullet([("Investor repaid within four years. ", True), (f"Profit is paid out every December. The investor's {P0(M.SHARE_REC)} share comes to "
        + ", ".join(f"USD {K(M.SHARE_REC * M.PA['dividends_paid'][y])} in {2027 + y}" for y in range(4))
        + f": USD {K(M.INV_CUM_PROFIT_SHARE[3])} by the end of 2030, more than the USD {K(M.BUDGET_A)} invested.", False)])
bullet([("Profit on every container. ", True), (f"Each container sold earns about USD {K(M.PC['gross_contrib'])} after installation, "
        "delivery and import costs; Year 1 is profitable after all running costs.", False)])
bullet([("Paid quickly. ", True), ("70% of units go to Raya at the cash-wholesale price, paid on delivery; 10% are retail sales paid in cash; only the 20% sold wholesale is on 60-day credit.", False)])
bullet([("Low import costs. ", True), (f"NORCO imports in its own name from the second container: customs {P0(M.DUTY_BATTERY)} on batteries and 0% on inverters, "
        f"handling {P(M.HANDLING_RATE)}, VAT {P0(M.VAT_RATE)} (recovered against sales VAT).", False)])
h2("An important finding from the market check")
para(f"We compared NORCO's new price list (December 2026) with prices advertised in Egypt in November–December 2026 (Section 5). "
     f"NORCO's 5–16 kWh batteries and 20 kW inverter are {M.MARKET_RANGE} the price of comparable products, even after "
     "removing installation and delivery; the 6 kW hybrid inverter is in line with the market. Egypt profit disappears if prices "
     f"must fall by about {P0(M.BREAKEVEN_PRICE_CUT)}. Supplier prices cannot be negotiated, so the plan keeps them as they are and Section 5.3 sets out how NORCO competes. Investors will "
     "check these prices, so the plan addresses them openly.", space_after=6)
h2("The offer at a glance")
table(["", "The investment"], [
    ["Amount and timing", f"USD {K(M.BUDGET_A)}: " + f"USD {K(M.INVEST_SCHEDULE[0][1])} in December 2026 and USD {K(M.INVEST_SCHEDULE[1][1])} in early February 2027"],
    ["What the investor gets", f"{P0(M.SHARE_REC)} of NORCO Egypt (new shares); implied company value before the investment USD {K(round(M.PRE_REC, -4))}"],
    ["Expected return", f"{RA['irr']*100:.0f}% a year (IRR), {RA['moic']:.1f}× the money over five years"],
    ["What the money pays for", f"Capital increase to EGP {M.CAPITAL_NEW_EGP:,}, set-up, containers paid in full on delivery in 2027, cash reserve"],
], widths=[1.8, 4.8], align_right_from=9, font_size=9)

# =====================================================================
# 2. COMPANY, OWNERSHIP & READINESS
# =====================================================================
doc.add_page_break()
h1("2", "Company, Ownership & Readiness")
bullet([("NORCO Egypt (Norco Trade and Export) — ", True), ("imports into Egypt and sells through three channels with installation "
        "and delivery. Managing Director: Nour Al Agha.", False)])
h2("Capital increase")
para(f"NORCO Egypt's registered capital is EGP {M.CAPITAL_NOW_EGP:,}. To import directly in its own name it must rise to "
     f"EGP {M.CAPITAL_NEW_EGP:,} before the end of December 2026. The lawyer and all paperwork cost about EGP {M.LAWYER_EGP:,} "
     f"(USD {K(M.LAWYER_USD)}). The investor's first payment (USD {K(M.INVEST_SCHEDULE[0][1])}, December 2026) pays in the extra EGP {M.CAPITAL_INCREASE_EGP:,} (USD {K(M.CAPITAL_INCREASE_USD)}); "
     "this money stays in the company's bank and pays for stock.", space_after=6)
h2("Partners")
table(["Shareholder", "Today", "After the investor"],
      [[n, P0(w), P0(a)] for (n, w), (_, a) in zip(M.PARTNERS_NOW, M.CAP_TABLE)] +
      [["New investor", "—", P0(M.CAP_TABLE[3][1])]],
      widths=[3.0, 1.2, 2.4], align_right_from=1, font_size=9.5)
para("Today's shares are as registered (80 / 10 / 10). "
     "The investor receives new shares; the shares after the investment are as agreed by the partners. OjOMoney holds no shares: it is a service provider paid 2% of the B2B sales it signs.", 9, False, MUTED, italic=True)
h2("Ready to trade")
table(["Item", "Status"], [
    ["Showroom — 6th October City", "Renovated, furnished and trading; lease June 2026 – June 2028 at EGP 10,000 a month"],
    ["First shipment", f"Paid; on the way, arriving mid-January 2027: USD {K(M.FIRST_ORDER_UAE_PRICE)} FOB plus USD {K(M.FIRST_ORDER_FREIGHT)} freight (USD {K(M.FIRST_ORDER_UAE_PRICE + M.FIRST_ORDER_FREIGHT)} CIF), USD {K(M.FIRST_ORDER_CUSTOMS)} customs and USD {K(M.FIRST_ORDER_HANDLING)} handling; about one container of stock"],
    ["CRM", "Full CRM software, owned by NORCO Egypt"],
    ["Legal", "Egypt company registered and licences in place; capital increase and import registration by end December 2026"],
    ["Office — 5th Settlement", "Office for management and admin, about EGP 500,000 a year"],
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
    ["New investment (December 2026 – February 2027)", K(M.BUDGET_A)],
    ["Total money behind the plan", K(M.FOUNDERS_INVESTED + M.BUDGET_A)],
    ["Founders' part of the total", P0(M.FOUNDERS_INVESTED / (M.FOUNDERS_INVESTED + M.BUDGET_A))],
], widths=[5.2, 1.4], total_row=False, font_size=9)
para("The first shipment is counted at its FOB cost (the supplier's price) plus sea freight, which gives its CIF cost, as for every "
     f"later order. Customs of USD {K(M.FIRST_ORDER_CUSTOMS)} include VAT; clearance and handling were USD {K(M.FIRST_ORDER_HANDLING)}.", 9, False, MUTED, italic=True)

# =====================================================================
# 4. MARKET ANALYSIS
# =====================================================================
doc.add_page_break()
h1("4", "Market Analysis")
bullet([("Egypt — ", True), ("the power cuts of 2023–24 and the national push for renewables (42% target by 2030) "
        "created steady demand for batteries from homes, shops, solar users and businesses with many branches.", False)])
bullet([("Who buys — ", True), ("households buying through electronics chains and electrical showrooms, villas and homes in the new "
        "Cairo cities, companies with many branches, solar installers and dealers.", False)])
h2("4.1 Market size and NORCO's market share")
para("Egypt's battery market was worth about USD 728 million in 2025 and is forecast to grow about 18% a year, to USD 4.3 billion "
     "by 2035 (Next Move Strategy Consulting). Solar capacity is growing from 3.6 GW (2025) to about 10.3 GW by 2031 (Mordor "
     "Intelligence), and every new rooftop or commercial solar system is a potential battery sale. The retail chains NORCO sells "
     "through serve a major-home-appliance market of about USD 2.8 billion (2026).", space_after=6)
table(["", *YH], [
    ["Egypt battery market (USD M)", *[f"{m['tam']/1e6:,.0f}" for m in M.MARKET]],
    ["Lithium storage for homes & businesses (USD M, 15%)", *[f"{m['sam']/1e6:,.0f}" for m in M.MARKET]],
    ["NORCO sales (USD M)", *[f"{m['norco']/1e6:,.1f}" for m in M.MARKET]],
    ["NORCO share of home & business storage", *[P(m['share_sam']) for m in M.MARKET]],
    ["NORCO share of the whole battery market", *[P(m['share_tam']) for m in M.MARKET]],
], widths=[2.6, 0.8, 0.8, 0.8, 0.8, 0.8], font_size=8.5)
para("The 15% share of the battery market taken by lithium storage for homes and businesses is an assumption; the rest of the "
     "market is mostly car, industrial and small consumer batteries. NORCO aims for about 3% of its segment in 2027, rising to "
     "about 4.5% by 2031, through the retail chains and electrical showrooms in Section 7.", 9, False, MUTED, italic=True)
h2("4.2 Competitors")
para("The market is led by Chinese brands sold by solar distributors and online: Felicity, Dyness, MUST, Eastman, Deye, "
     "Growatt and Solis (Section 5). They compete on box price. NORCO competes on a Haier-group brand, installation "
     "included, availability in big retail chains, and instalment payments.", space_after=6)
h2("SWOT")
table(["Strengths", "Weaknesses"], [
    ["Haier Energy brand; installed and delivered; founders invested; showroom trading; first container of stock paid; own CRM; low import duty (0–5%)",
     "Prices well above the Egyptian market (Section 5); one supplier; small sales volume in the first months"],
], widths=[3.3, 3.3], align_right_from=9, font_size=9)
table(["Opportunities", "Threats"], [
    ["Multi-branch clients (banks, chains, telecom sites) wanting one supplier; solar growth; instalment buying through chains",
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
     "hybrid inverter is priced in line with the market. Installation, delivery, a Haier-group brand and warranty handled "
     "locally justify some premium, especially for buyers who want a complete, working system. A premium of about "
     "1.5× will be hard to hold with homes and dealers. The new price list (about 7% below v11) narrows the gap but does not close it.", space_after=6)
h2("5.3 Actions before scaling")
for b in [
    "Keep supplier prices as they are: they cannot be negotiated with the factory, so NORCO competes on brand, installation, availability and instalments.",
    f"Lower import costs help: from the second container duty is 5% on batteries and 0% on inverters, saving about USD {K(M.V17['landed'] - M.LANDED_PO)} a container against the earlier estimate.",
    "Price in EGP at a planning rate closer to the bank rate (about 54 in November 2026) plus a smaller buffer than 65.",
    "Lead with Raya, showrooms and projects, where installation, availability and one supplier matter more than box price.",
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
table(["Code", "Product", "Spec", "Cash wholesale", "Wholesale", "Retail"],
      [[c_ + (" *" if ino else ""), p_, s_, K(a), K(b), K(r__)] for c_, p_, s_, a, b, r__, ino in M.PRICE_LIST],
      widths=[0.8, 1.5, 1.45, 0.95, 0.95, 0.95], align_right_from=3, font_size=7.5)
table(["Channel", "Share of units", "NORCO margin", "Payment", "Who sells"], [
    ["Raya (cash-wholesale price)", "70%", "8% of pre-VAT price", "Cash on delivery", "COO and sales executive"],
    ["Wholesale: dealers, electrical showrooms, B2B clients", "20%", "12%", "60-day credit", "Sales executive; B2B contracts signed through OjOMoney (2% fee)"],
    ["NORCO retail (6th October showroom, online)", "10%", "35% above the higher channel price", "Cash at sale", "Sales executive"],
], widths=[1.8, 1.0, 1.4, 1.3, 1.1], align_right_from=9, font_size=8.5)

# =====================================================================
# 7. MARKETING PLAN
# =====================================================================
h1("7", "Marketing Strategy & Plan: Selling Through Retail Chains and Electrical Showrooms")
h2("7.1 Strategy")
para("NORCO sells mainly through Egypt's established electronics and electrical retail networks instead of building its own "
     "showroom chain. The retailer owns the customer, the shop floor and the instalment offer; NORCO supplies the stock at the "
     "cash-wholesale price, delivers and installs every system through its installation contractor, and handles warranty with "
     "Vestwoods. This keeps NORCO's team to eight people and puts Haier Energy batteries in front of buyers in malls and high "
     "streets across Egypt from the first months.", space_after=4)
para("“Power your home. Own your energy.”  —  «احمِ بيتك من انقطاع الكهرباء»", 11, True, TEAL, space_after=6)
h2("7.2 Target partners")
table(["Partner", "Network", "Why it fits", "Target"], [
    ["Raya (Raya Shop / Raya Mega Store)", "62 branches in 15 governorates (Dec 2026), incl. Samsung brand stores; Cairo 25, Giza 14, Alexandria 8",
     "Electronics and appliance shoppers in malls and main streets; strong in Greater Cairo", "Listed in 10 Mega Stores by month 6, 30 by month 12"],
    ["B.TECH", "Nationwide electronics and home-appliance chain",
     "Sells big-ticket items on instalments (bank cards at 0% for 12–18 months; consumer finance such as TRU up to 60 months, Souhoola)",
     "Pilot in 5 branches (months 3–6); 20 branches by month 12"],
    ["I LOCK (contact: Mena)", "Egyptian electrical-accessories brand (power strips, sockets) sold through electrical shops and online",
     "Existing relationships and visits to electrical showrooms nationwide; joint offer with I LOCK surge protection",
     "Agreement by month 2; NORCO joins I LOCK dealer visits and catalogue"],
    ["Other electrical showrooms", "Independent electrical, lighting and solar shops in Cairo, Giza, Alexandria, the Delta and Upper Egypt",
     "Trusted locally; customers ask them for backup power", "80 showrooms stocking NORCO by month 12"],
], widths=[1.35, 1.85, 2.0, 1.4], align_right_from=9, font_size=7.5)
h2("7.3 What NORCO offers partners")
mg = (M.PRICE_LIST[1][5] / M.PRICE_LIST[1][3] - 1)
for t_, d in [
    ("Margin: ", f"partners buy at the cash-wholesale price and sell at NORCO's retail list price, about {P0(mg)} above it "
                 "(e.g. VE51100L 5.12 kWh: EGP 94,750 to EGP 125,000)."),
    ("No technicians needed: ", "every system sold in a partner branch is delivered and installed by NORCO's installation contractor; "
                                "warranty claims go through NORCO."),
    ("Display and training: ", "a demo unit and point-of-sale material in each partner branch; training for branch sales staff with a "
                               "simple sizing guide (which battery for which home)."),
    ("Fast stock: ", "replenishment from the 6th October warehouse within 48 hours in Greater Cairo."),
    ("Instalments: ", "NORCO systems included in partners' instalment campaigns (banks and consumer-finance companies), so a "
                      "EGP 95,000–280,000 system costs a few thousand pounds a month."),
    ("Co-marketing: ", "shared catalogue pages, social posts and launch days funded from NORCO's marketing budget."),
]:
    bullet([(t_, True), (d, False)])
h2("7.4 Bringing buyers to the partners")
for t_, d in [
    ("Digital: ", "Arabic Facebook, Instagram and Google search ads (بطارية ليثيوم، انفرتر شمسي) that say where to buy: "
                  "“available at Raya and B.TECH” with a branch finder on WhatsApp."),
    ("WhatsApp Business: ", "one number for enquiries; each lead is sent to the nearest partner branch and followed up in NORCO's CRM."),
    ("Showroom: ", "the 6th October showroom stays as the demo and training centre for partner staff and installers."),
    ("Projects: ", "the sales executive also sells directly to companies with many branches and to solar installers (wholesale, 60-day credit); B2B contracts can be signed through OjOMoney for a 2% fee."),
]:
    bullet([(t_, True), (d, False)])
h2("7.5 Year-1 calendar")
table(["When", "Activity"], [
    ["Jan–Feb 2027", "Agreement with I LOCK (Mena); proposals to Raya and B.TECH category managers; partner price list, sizing guide, POS kit"],
    ["Mar–Apr 2027", "First Raya Mega Store displays; B.TECH 5-branch pilot; branch staff training; digital ads pointing to partners"],
    ["May–Aug 2027", "Summer power-cut campaign in partner branches; first electrical showrooms from the I LOCK network; instalment offers"],
    ["Sep–Oct 2027", "Roll-out to 20 Raya and 10 B.TECH branches; exhibition"],
    ["Nov–Dec 2027", "Partner review (sales per branch, returns, warranty); Year-2 listings with other electrical chains"],
], widths=[1.3, 5.3], align_right_from=9, font_size=9)
h2("7.6 Budget and targets")
table(["Year-1 activity", "USD"], [[a, K(v)] for a, v in M.MARKETING_Y1] + [["Total Year 1", K(M.MARKETING[0])]],
      widths=[5.4, 1.2], total_row=True, font_size=8.5)
para("Year-1 budget by month (USD). Spending follows the calendar in 7.5: the I LOCK launch in January–March, the first "
     "Raya and B.TECH displays from March, the summer power-cut campaign in May–August, the roll-out in September–October "
     "and the Cairo exhibition in October.", 9.5, space_after=4)
_mh = ["Displays", "Co-op ads", "Digital", "Training", "POS", "Exhibition", "I LOCK"]
_mrows = []
for _m in range(12):
    _mrows.append([M.month_label(_m), *[K(r_[_m]) if r_[_m] else "–" for r_ in M.MARKETING_MONTHLY_Y1], K(M.MARKETING_MONTH_TOTAL_Y1[_m])])
_mrows.append(["Total 2027", *[K(sum(r_)) for r_ in M.MARKETING_MONTHLY_Y1], K(M.MARKETING[0])])
table(["Month", *_mh, "Total"], _mrows, widths=[0.75, 0.72, 0.72, 0.62, 0.68, 0.6, 0.78, 0.6, 0.7],
      total_row=True, font_size=8)
para("Years 2–5: the budget is spread evenly by month, " + ", ".join(
     f"USD {K(M.MARKETING[y] / 12)} a month in {2027 + y}" for y in range(1, 5))
     + ". From 2028 the larger budget adds TV advertising (a summer power-cut campaign with a 30-second ad), promotional products "
     "and outdoor, print and radio to the 2027 activities; each year's exhibition and summer campaign are planned in the same months.",
     9.5, space_after=4)
table(["", *YH], [["Marketing budget (USD)", *[K(v) for v in M.MARKETING]],
                  ["Average a month (USD)", *[K(v / 12) for v in M.MARKETING]],
                  ["% of revenue", *[P(M.MARKETING[i] / PA["group_revenue"][i]) for i in range(5)]]],
      widths=W5, font_size=9)
table(["KPI", "Month 3", "Month 6", "Month 12"], [list(r_) for r_ in M.MARKETING_KPI],
      widths=[3.4, 1.05, 1.05, 1.1], font_size=8.5)
para(f"Sales mix (founder, December 2026): Raya takes {P0(M.MIX[0])} of units and pays cash on delivery; wholesale buyers "
     f"(B.TECH, the I LOCK network, other showrooms, dealers and B2B clients) take {P0(M.MIX[1])} and pay within 60 days; retail sales "
     f"({P0(M.MIX[2])}) are paid in cash. If Raya takes less, or credit is longer, more money is needed (Section 12).", 9, False, MUTED, italic=True)

# =====================================================================
# 8. OPERATIONS & SUPPLIER TERMS
# =====================================================================
doc.add_page_break()
h1("8", "Sales Plan, Operations & Supplier Terms")
h2("Sales and container plan")
table(["", *YH], [
    ["Containers received and sold", *[f"{v:g}" for v in PA["cont_sold"]]],
    ["Units sold", *[K(v) for v in PA["units"]]],
], widths=W5, font_size=9)
para("Founder's plan: the first container (already paid) is on its way and arrives in mid-January 2027. After that a container "
     "arrives every two months — March, May, July, September and November 2027, then January, March and so on. Each is sold over "
     "its two months. One container arrives at a time until September 2028, two from November 2028 and three from November 2030. "
     "Containers a year: " + ", ".join(f"{v:g} in {2027 + i}" for i, v in enumerate(PA["cont_sold"])) + ".", space_after=6)
table(["Step", "What happens", "Timing"], [
    ["1. Order", "NORCO Egypt orders from its supplier at the FOB price (prices kept as they are)", "Every two months"],
    ["2. Shipping", f"China to Alexandria; USD {K(M.FREIGHT_PO)} freight and insurance per container", "About two months"],
    ["3. Customs", f"Duty {P0(M.DUTY_BATTERY)} on batteries, 0% on inverters; handling {P(M.HANDLING_RATE)}; VAT {P0(M.VAT_RATE)} (recovered); NORCO imports in its own name", "On arrival"],
    ["4. Sales", f"{P0(M.MIX[0])} Raya (cash), {P0(M.MIX[1])} wholesale (60 days), {P0(M.MIX[2])} retail (cash); installed and delivered by the contractor", "Two months"],
    ["5. Next container", "Money from sales pays for the next container", "Every two months"],
], widths=[1.1, 4.4, 1.1], align_right_from=9, font_size=9)
h2("Supplier terms")
table(["Period", "Terms", "Effect on cash"], [
    ["2027 (Year 1)", "Each container paid in full on delivery — no credit", "Paid from the investment and from sales of the previous container"],
    ["From 2028 (Year 2)", f"{P0(M.CREDIT_DOWN)} down payment at order, {P0(1 - M.CREDIT_DOWN)} 60 days later, on arrival", "Smaller payment on arrival"],
    ["Freight and Egypt import costs", "Paid when the goods ship and clear customs", "Included in the cash plan"],
], widths=[1.3, 2.8, 2.5], align_right_from=9, font_size=9)
para(f"Each container costs USD {K(M.LANDED_PER_ORDER)} landed: FOB cost USD {K(M.SUPPLY_PRICE_PO)} plus freight USD {K(M.FREIGHT_PO)} "
     f"gives a CIF cost of USD {K(M.SUPPLY_PRICE_PO + M.FREIGHT_PO)}; customs duty USD {K(M.DUTY_PO)} and handling USD {K(M.HANDLING_PO)} "
     f"add USD {K(M.IMPORT_PO)}. Import VAT of USD {K(M.IMPORT_VAT_PC)} is paid on arrival and recovered against sales VAT. "
     f"An importing company would add {P0(M.IMPORTER_FEE)}; it is not needed after the first container. The first container's "
     f"customs (USD {K(M.FIRST_ORDER_CUSTOMS)}) and handling (USD {K(M.FIRST_ORDER_HANDLING)}) are already paid.", space_after=6)

# =====================================================================
# 9. INSTALLATION & WARRANTY
# =====================================================================
h1("9", "Installation & Warranty")
para("The products do not need an after-sales service contract, so the plan has no service team, no maintenance contracts and no "
     "service revenue. Installation and delivery are done by a contractor and paid per job; warranty claims are handled with Vestwoods.", space_after=6)
table(["Cost", "Basis"], [
    ["Installation", "EGP 12,500 per system (inverter + battery), paid per job — inside the cost of every container"],
    ["Delivery", "EGP 1,500 per unit — inside the cost of every container"],
    ["Social media & after-sales operations", "USD 5,000 a month: social media, customer support and warranty claims (running costs, Section 10.1)"],
    ["After-sales system", f"Set up and paid by the founders (USD {K(M.AFTERSALES_SYSTEM)}, Section 3)"],
], widths=[2.6, 4.0], align_right_from=9, font_size=8.5)
para(f"Installation and delivery cost USD {K(M.PC['installation'] + M.PC['delivery'])} a container.", 9, False, MUTED, italic=True)

# =====================================================================
# 10. STAFFING
# =====================================================================
h1("10", "Staffing Plan")
table(["Role", "Start", "Monthly gross", "Y1", "Y2", "Y3", "Y4", "Y5"],
      [[r_[0], r_[1], r_[2], *[str(x) for x in r_[3]]] for r_ in M.STAFF_PLAN] +
      [["Total headcount", "", "", *[str(sum(r_[3][i] for r_ in M.STAFF_PLAN)) for i in range(5)]],
       ["Annual staff cost (USD 000)", "", "", *[f"{v/1000:,.0f}" for v in M.STAFF_COST_TOTAL]]],
      widths=[2.6, 0.6, 0.95, 0.49, 0.49, 0.49, 0.49, 0.49], align_right_from=3, total_row=True, font_size=8.5)
para("Eight people from January 2027 (founder, 18 December 2026: five, plus an administrative assistant, a driver and an office boy). The company has two cars, a Toyota Land Cruiser and a Toyota Corolla (Section 10.1). Raya and the other retailers provide the shop floor, an installation "
     "contractor installs and delivers, and the office boy keeps the premises clean (no cleaning company). OjOMoney is a service "
     "provider paid 2% of the B2B sales it signs; there are no other sales commissions. "
     "Management salaries are in USD and treated as total cost; Egypt salaries include 18.75% employer social insurance. Installation is "
     "paid per job (Section 9).", 9, False, MUTED, italic=True)
h2("10.1 Monthly running costs: showrooms, warehouse, office and other costs")
para("These are the fixed monthly costs of running NORCO Egypt, apart from salaries and marketing. They follow the founder's v17 "
     "cost model (Opex sheet, 17 December 2026); the office rent, the company cars and the social media & after-sales operations were set by the founder. The column "
     "'V4 had' shows the earlier plan for comparison.", space_after=6)
orows = [[n, f"{v:,}", K(v / M.FX), src, v4] for n, v, st, src, v4 in M.OPEX_LINES if st <= M.SEP]
orows.append(["Total a month (Year 1)", f"{M.OPEX_FULL_EGP:,}", K(M.OPEX_FULL_EGP / M.FX), "", ""])
table(["Cost", "EGP / month", "USD / month", "Source", "V4 had"], orows,
      widths=[2.3, 0.85, 0.75, 2.0, 0.7], align_right_from=1, total_row=True, font_size=8)
later = [l for l in M.OPEX_LINES if l[2] > M.SEP]
para("Added later: "
     + "; ".join(f"{n.split(' (')[0]} EGP {v:,} a month" for n, v, st, *_ in later) + ". "
     f"Monthly running costs with salaries: about USD {K(M.EGYPT_CORE_OPEX[0] / 12)} a month in Year 1 "
     f"(salaries USD {K(M.EGYPT_STAFF[0] / 12)}, running costs USD {K(M.EGYPT_PREMISES[0] / 12)}), before marketing "
     f"(USD {K(M.MARKETING[0] / 12)} a month).", 9, False, MUTED, italic=True)
table(["One-time set-up costs", "USD"], [[n, K(v)] for n, v, _ in M.SETUP] + [["Total set-up", K(M.SETUP_TOTAL)]],
      widths=[5.2, 1.4], total_row=True, font_size=9)

# =====================================================================
# 11. FINANCIAL PLAN
# =====================================================================
doc.add_page_break()
h1("11", "Financial Plan")
h2("11.1 Profit per container")
add_chart("order_waterfall.png", 6.0, "One container (372 units) at the new price list; costs from the founder's v17 cost model.")
h2("11.2 Five-year profit and loss (with the investment)")
pl = [
    ["Egypt containers sold", *[f"{v:g}" for v in PA["cont_sold"]]],
    ["Egypt net revenue", *[K(v) for v in PA["net_revenue"]]],
    ["Egypt gross contribution", *[K(v) for v in PA["gross_contrib"]]],
    ["Egypt staff", *[f"({K(v)})" for v in PA["egypt_staff"]]],
    ["Showrooms, warehouse, office & running costs", *[f"({K(v)})" for v in PA["egypt_premises"]]],
    ["Marketing, depreciation, one-off costs",
     *[f"({K(PA['marketing'][i] + PA['depreciation'][i] + PA['one_off'][i])})" for i in range(5)]],
    ["Egypt profit before tax", *[K(v) for v in PA["egypt_ebt"]]],
    ["Egypt net profit (22.5% tax)", *[K(v) for v in PA["egypt_np"]]],
    ["Cash at year end", *[K(M.SIM_A["cash"][12*y+11]) for y in range(5)]],
]
table(["USD", *YH], pl, widths=W5, total_row=True, font_size=8.5)
add_chart("revenue_streams.png", 5.8)
add_chart("profit_trend.png", 5.8)
h2("11.3 Year-1 monthly cash flow (with the investment)")
def cf_rows(months):
    def s(cats, m): return sum(FA[c][m] for c in cats)
    groups = [("Egypt collections (incl. VAT recovered)", ["col_egypt", "vat_recovered", "service_rev"]),
              ("Investor capital (Dec 2026 – Feb 2027)", ["investor_in"]),
              ("Supplier: FOB cost & freight (CIF)", ["pay_supplier"]), ("Egypt import costs & VAT", ["pay_import"]),
              ("Installation, delivery, OjOMoney fee", ["pay_variable"]),
              ("Running costs (staff, premises, marketing)", ["opex_core", "opex_marketing", "opex_service"]),
              ("Set-up & equipment", ["capex"]), ("Profit paid to owners (December)", ["dividends"])]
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
    ("Egypt collections (incl. VAT recovered)", ["col_egypt", "vat_recovered", "service_rev"]),
    ("Investor capital (Dec 2026 – Feb 2027)", ["investor_in"]),
    ("Supplier: FOB cost & freight (CIF)", ["pay_supplier"]), ("Egypt import costs & VAT", ["pay_import"]),
    ("Installation, delivery, OjOMoney fee", ["pay_variable"]),
    ("Running costs", ["opex_core", "opex_marketing", "opex_service"]),
    ("Set-up & equipment", ["capex"]), ("Corporate tax (previous year, paid in April)", ["tax"]),
    ("Profit paid to owners (December, same year)", ["dividends"]),
]
rows = [[lab, *[neg(ys(c, y)) for y in range(5)]] for lab, c in cf5]
rows.append(["Net cash flow", *[neg(ys(M.CATS, y)) for y in range(5)]])
rows.append(["Closing cash", *[neg(M.SIM_A["cash"][12*y+11]) for y in range(5)]])
table(["USD", *YH], rows, widths=W5, total_row=True, font_size=8.5)
para("Each year's profit after tax is paid to the owners in December of the same year, keeping USD 250,000 in the bank plus the tax "
     "due the following April. "
     f"The investment arrives as USD {K(M.INVEST_SCHEDULE[0][1])} in December 2026 (shown in January 2027) and USD {K(M.INVEST_SCHEDULE[1][1])} in early February 2027. "
     f"2027 containers are paid in full on delivery; from 2028 {P0(M.CREDIT_DOWN)} is paid at order and {P0(1 - M.CREDIT_DOWN)} 60 days later.", 9, False, MUTED, italic=True)
h2("11.5 Sensitivity")
table(["Egypt prices", "Egypt net profit Year 2", "5-year net profit", "Lowest cash"],
      [[("Price list" if c_ == 0 else f"−{c_*100:.0f}%"), neg(e), neg(g), neg(lo)] for c_, e, g, lo in M.SENS_PRICE],
      widths=[1.4, 1.75, 1.75, 1.7], font_size=9)
table(["Egypt volume", "Egypt net profit Year 2", "5-year net profit", "Lowest cash"],
      [[f"{v*100:.0f}% of plan", neg(e), neg(g), neg(lo)] for v, e, g, lo in M.SENS_VOLUME], widths=[1.4, 1.75, 1.75, 1.7], font_size=9)
para("Lowest cash is after the investment and over all five years. Cash stays positive with prices 10% lower or volume 10% lower; "
     "a 20% price cut would need more money or slower growth. Prices are the main risk to watch.", 9, False, MUTED, italic=True)

# =====================================================================
# 12. THE INVESTMENT NEEDED
# =====================================================================
doc.add_page_break()
h1("12", "The Investment Needed")
add_chart("cash_curve.png", 6.2, "Group cash by month. Orange: with no outside money. Teal: with the investment, after profit payouts.")
table(["Use of the investment", "USD"], [[n, K(v)] for n, v in M.USE_OF_FUNDS] + [["Total investment", K(M.BUDGET_A)]],
      widths=[5.2, 1.4], total_row=True, font_size=9)
table(["How the amount was sized", "USD"], [
    [f"Lowest cash with no outside money ({M.month_label(M.NEED_A_MONTH-1)}: set-up and the two cars)", K(M.NEED_A_RAW)],
    ["Investment agreed (December 2026 – February 2027)", K(M.BUDGET_A)],
    [f"Lowest cash with the investment ({M.month_label(M.CASH_A_LOW_M-1)})", K(M.CASH_A_LOW)],
    [f"of which paid in as registered capital (EGP {M.CAPITAL_INCREASE_EGP:,})", K(M.CAPITAL_INCREASE_USD)],
], widths=[5.2, 1.4], total_row=False, font_size=9)
para(f"USD {K(M.INVEST_SCHEDULE[0][1])} arrives in December 2026 to pay in the capital increase and the lawyer before trading starts; "
     f"the remaining USD {K(M.INVEST_SCHEDULE[1][1])} arrives in early February 2027. January 2027 is the tightest month: set-up, the two "
     f"cars and running costs are paid before the February payment, and cash falls to about USD {K(M.CASH_A_LOW)}. If the first container "
     "sells slowly in January, the car purchase should wait until February. From March each container is paid in full on delivery "
     "from the investment and from sales of the previous container.", 9, False, MUTED, italic=True)

# =====================================================================
# 13. THE INVESTOR'S SHARE AND OJOMONEY
# =====================================================================
doc.add_page_break()
h1("13", "The Investor's Share")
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
para(f"Method 1 is the investor's best case (more than half the company for USD {K(M.BUDGET_A)}) and Method 2 the founders' "
     f"best case. NORCO offers {P0(M.SHARE_REC)}, between the two, which implies a company value of USD {K(round(M.PRE_REC, -4))} before the investment.", 9, False, MUTED, italic=True)
add_chart("investor_returns.png", 6.0)
table([f"Investor at the agreed {P0(M.SHARE_REC)}", "Dec–Feb", *YH], [
    ["Cash flow (profit share paid + Year-5 sale)", *[neg(v) for v in RA["cf"]]],
], widths=[2.0, 0.78, 0.76, 0.76, 0.76, 0.76, 0.78], font_size=8.5)
para("Assumes each year's profit after tax is paid out in December of the same year, keeping USD 250,000 plus the next April's tax in the bank, and the "
     "investor's share is sold at 5 × Year-5 profit. For discussion; subject to a signed shareholders' agreement.", 9, False, MUTED, italic=True)
h2("13.2 OjOMoney: a service provider, not a shareholder")
para("OjOMoney holds no shares in NORCO Egypt. It is a service provider for B2B sales and is paid 2% of the sales made on the "
     f"contracts it signs. The plan counts the 2% on all wholesale (B2B) sales, about USD {K(M.OJO_FEE_TOTAL)} over five years. "
     "Its earlier share (5%) has gone to Nour Al Agha.", space_after=6)
add_chart("ownership.png", 6.0)

# =====================================================================
# 14. RISKS
# =====================================================================
h1("14", "Risks and How They Are Managed")
table(["Risk", "Impact", "How it is managed"], [
    ["Prices above the market (Section 5)", "High", f"Supplier prices cannot be negotiated; sell through Raya with instalments; Egypt still profitable with prices up to ~{P0(M.BREAKEVEN_PRICE_CUT)} lower"],
    ["Egyptian pound weakens", "High", "Planning rate 65 vs bank ~54; prices reviewed with each order"],
    ["Tight cash in January 2027", "High", f"Only USD {K(M.INVEST_SCHEDULE[0][1])} arrives before February; delay the car purchase to February if January sales are slow"],
    ["Raya takes less than 70% or asks for credit", "High", f"Raya ({P0(M.MIX[0])} of units) pays cash on delivery; others 60 days; longer terms only within the cash plan"],
    ["Sales slower than planned", "Medium", "A container every two months, each paid from the last one's sales; lean fixed costs (8 staff)"],
    ["Capital increase or import certificate delayed", "Medium", f"First investor payment in December 2026; an importing company would add {P0(M.IMPORTER_FEE)} until the certificate is issued"],
    ["Late payment by wholesale buyers", "Medium", f"Wholesale only {P0(M.MIX[1])} of units; 60-day credit"],
    ["Supplier or quality problems", "Medium", "Haier Energy group supplier; warranty claims to Vestwoods; after-sales system and USD 5,000 a month for support"],
    ["Customs or tax changes", "Medium", f"Duty {P0(M.DUTY_BATTERY)} on batteries and 0% on inverters checked per product code"],
    ["Partner disagreements", "Medium", "Shares and roles in a signed shareholders' agreement before investment"],
], widths=[1.9, 0.7, 4.0], align_right_from=9, font_size=8.5)

# =====================================================================
# 15. ROADMAP & NEXT STEPS
# =====================================================================
h1("15", "Roadmap & Next Steps")
table(["When", "Milestone"], [
    ["December 2026", f"Investor signs and pays USD {K(M.INVEST_SCHEDULE[0][1])}; capital increased to EGP 2,000,000; import certificate filed"],
    ["Jan – Feb 2027", f"First container arrives mid-January and is sold; investor pays the remaining USD {K(M.INVEST_SCHEDULE[1][1])} in early February"],
    ["Mar – Nov 2027", "A container every two months (March, May, July, September, November), each paid in full on delivery; Raya listings"],
    ["Dec 2027", "First profit paid out; supplier credit from 2028: 20% at order, 80% 60 days later"],
    ["2028", "One container every two months, two from November (7 in the year)"],
    ["2029", "Two containers every two months (12 in the year)"],
    [f"{2027 + M.INV_PAYBACK_YEAR}", f"The investor's profit share passes the USD {K(M.BUDGET_A)} invested (repaid in Year 4); three containers from November (13 in the year)"],
    ["2031", "Three containers every two months (18 in the year)"],
], widths=[1.5, 5.1], align_right_from=9, font_size=9)
h2("Points to confirm")
for n in [
    f"Prices: the market check shows most NORCO prices are still {M.MARKET_RANGE} comparable products; supplier prices stay as they are (Section 5.3).",
    "OjOMoney's 2% is counted on all wholesale (B2B) sales; it only applies to contracts OjOMoney signs.",
    f"Supply terms: FOB price USD {K(M.SUPPLY_PRICE_PO)} a container (CIF USD {K(M.SUPPLY_PRICE_PO + M.FREIGHT_PO)} with freight); paid in full on delivery in 2027, then 20% at order and 80% 60 days later — to be signed.",
    "The warehouse rent is an estimate until the lease is signed (Section 10.1).",
    "Installed prices are assumed to include installation and delivery as in v11; confirm for the new price list.",
    "Customs duty of 5% on batteries assumes the all-in-one units are classed as batteries; inverters at 0%.",
    "Valuation and shares are for discussion and need a signed shareholders' agreement.",
]:
    bullet(n)
para(space_after=8)
para("Full figures: NORCO_Vestwoods_Investor_Model.xlsx (formula-driven).", 9, False, MUTED, WD_ALIGN_PARAGRAPH.CENTER, italic=True)

if AR:
    from rtl_docx import make_rtl
    make_rtl(doc)
doc.save(OUT)
print("docx written:", OUT)
