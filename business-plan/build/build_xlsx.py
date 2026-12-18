# -*- coding: utf-8 -*-
"""
Build NORCO_Vestwoods_Investor_Model.xlsx (v9) from model.py.
Formula-driven where it adds value (totals, % of revenue). Investor-facing, USD.
"""
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
import model as M
from i18n import tr, AR

NAVY = "0F2942"; GOLD = "C8892A"; TEAL = "0F6E6A"; INK = "1A1A19"
BAND = "F5F3EE"; GREEN = "E7F1EC"; WHITE = "FFFFFF"; MUTED = "5C5B57"

wb = openpyxl.Workbook()

def F(sz=10, b=False, color=INK, italic=False):
    return Font(name="Arial" if AR else "Calibri", size=sz, bold=b, color=color, italic=italic)
def fill(hex_):
    return PatternFill("solid", fgColor=hex_)
thin = Side(style="thin", color="D9D7CF")
BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
L = Alignment(horizontal="right" if AR else "left", vertical="center", wrap_text=True)   # RTL sheets: text starts on the right
R = Alignment(horizontal="left" if AR else "right", vertical="center")
C = Alignment(horizontal="center", vertical="center", wrap_text=True)

USD = '#,##0;(#,##0)'
USD0 = '$#,##0'
PCT = '0.0%'
PCT0 = '0%'
MULT = '0.00"x"'
COLS5 = "BCDEF"

def cell(ws, ref, val, font=None, align=None, fmt=None, fillc=None, border=False):
    c = ws[ref]; c.value = tr(val) if isinstance(val, str) and not val.startswith("=") else val
    if font: c.font = font
    if align: c.alignment = align
    if fmt: c.number_format = fmt
    if fillc: c.fill = fill(fillc)
    if border: c.border = BOX
    return c

def title(ws, text, sub=""):
    ws.sheet_view.showGridLines = False
    ws.merge_cells("A1:H1"); cell(ws, "A1", text, F(15, True, NAVY), L)
    ws.row_dimensions[1].height = 26
    if sub:
        ws.merge_cells("A2:H2"); cell(ws, "A2", sub, F(9, False, MUTED, True), L)
        ws.row_dimensions[2].height = 28

def hdr(ws, row, labels, start=1):
    for i, lab in enumerate(labels):
        cell(ws, f"{get_column_letter(start+i)}{row}", lab, F(9, True, WHITE), C, fillc=NAVY, border=True)
    ws.row_dimensions[row].height = 30

def widths(ws, d):
    for k, v in d.items(): ws.column_dimensions[k].width = v

YRS = M.YEARS
YL = M.YEAR_LABELS
PA, FA = M.PA, M.SIM_A["f"]

def note_rows(ws, r, notes, width="H"):
    for n in notes:
        ws.merge_cells(f"A{r}:{width}{r}"); cell(ws, f"A{r}", "•  " + n, F(9, False, MUTED), L)
        ws.row_dimensions[r].height = 28; r += 1
    return r

def yrsum(cat, y, f=FA):
    return sum(f[cat][y * 12:(y + 1) * 12])

# ============================================================ 1. README
ws = wb.active; ws.title = "ReadMe"
title(ws, "NORCO — Haier Energy / Vestwoods Investor Model (v10)",
      "5-year plan, January 2027 – December 2031 · Egypt · USD at FX 65 EGP/USD · single source: build/model.py")
r = 4
for a, b in [
    ("Built on", "Founder's v11 pricing & cost model (01/12/2026) — prices, landed cost, channels, running costs"),
    ("Founder interview", "17 Dec 2026: capital already invested, capital increase to EGP 2M, sales plan, phased hiring, OjOMoney services for shares, shares-only offer to the investor, Egypt only"),
    ("The investment", f"USD {M.BUDGET_A:,} for new shares in NORCO Egypt, paid in December 2026 (it also pays in the EGP {M.CAPITAL_INCREASE_EGP:,} capital increase and the EGP {M.LAWYER_EGP:,} lawyer & paperwork)"),
    ("Already invested", f"USD {M.FOUNDERS_INVESTED:,} by the founders (see Invested Capital)"),
    ("OjOMoney", "Registrations, sales contracts, B2B and B2C services in return for new shares (no cash fees) — see OjOMoney sheet"),
    ("Supplier", f"NORCO Egypt buys at an agreed FOB price (USD {round(M.SUPPLY_PRICE_PO):,} a container; CIF USD {round(M.SUPPLY_PRICE_PO + M.FREIGHT_PO):,} with freight); 10% at order + 90% after 90 days from January 2027"),
]:
    cell(ws, f"A{r}", a, F(10, True, NAVY), L); ws.merge_cells(f"B{r}:H{r}"); cell(ws, f"B{r}", b, F(10), L)
    ws.row_dimensions[r].height = 30; r += 1
r += 1; cell(ws, f"A{r}", "Points to confirm", F(11, True, GOLD), L); r += 1
r = note_rows(ws, r, [
    f"Market check: NORCO's battery and 20 kW inverter prices (new price list) are about {M.MARKET_RANGE} comparable products sold in Egypt (see Market Prices); the Sensitivity sheet shows the effect of lower prices.",
    f"OjOMoney: by its own formula the services are worth {M.SH['rec']['ojo_raw']*100:.0f}% at the agreed company value; 12–15% matches a company value of USD {M.OJO_PRE_FOR_12/1e6:.2f}M–{M.OJO_PRE_FOR_15/1e6:.2f}M. The cap table uses {M.OJO_MODEL*100:.0f}% (founder's decision).",
    "The warehouse rent is an estimate until the lease is signed. Installed prices are assumed to include installation and delivery as in v11.",
    "Supplier credit (10% at order + 90% after 90 days from January 2027) must be in the signed supply agreement; without it the cash need rises to about USD 1.1M.",
    "Maintenance contracts (EGP 4,000 a year; 20% of cash-client and 10% of retail systems) are assumptions to test with clients.",
])
widths(ws, {"A": 22, **{c: 14 for c in "BCDEFGH"}})

# ============================================================ 2. KEY ASSUMPTIONS
ws = wb.create_sheet("Key Assumptions")
title(ws, "Key Assumptions", "Blue = founder inputs. Sources: v11 (Dec 2026), founder interview (17 Dec 2026), Investor Model V4 / Business Plan V4.")
hdr(ws, 4, ["Parameter", "Value", "Source / note"]); ws.merge_cells("C4:H4")
A = [
    ("Plan start", M.PLAN_START, "Founder: investor pays in December 2026; trading plan from January 2027", None),
    ("Planning exchange rate (EGP per USD)", M.FX, "v11 — includes a buffer over bank rate (~54)", "0.00"),
    ("Sales, Jan 2027 – Sep 2028", "1 container every 2 months", "Founder, 18 Dec 2026", None),
    ("Sales, Oct 2028 – Sep 2030", "2 containers every 2 months", "Founder, 18 Dec 2026", None),
    ("Sales, from Oct 2030", "3 containers every 2 months", "Founder, 18 Dec 2026", None),
    ("Orders", "Every 3 months, whole containers", "2 months' lead time; each order covers the 3 months of sales after it arrives", None),
    ("Units per container", 372, "v11 — same product mix in each container", "#,##0"),
    ("FOB cost per container (supplier price)", round(M.SUPPLY_PRICE_PO), "Paid 10% at order, 90% after 90 days", USD),
    ("Sea freight & insurance per container", round(M.FREIGHT_PO), "v11", USD),
    ("CIF cost per container", round(M.SUPPLY_PRICE_PO + M.FREIGHT_PO), "FOB cost + sea freight & insurance", USD),
    ("Egypt import costs per container", round(M.IMPORT_PC), "Duty, advance tax, importer commission, handling (v11 rates)", USD),
    ("Supplier terms", "10% at order + 90% after 90 days", "Founder 19 Dec 2026: from January 2027 — to be signed", None),
    ("Chains & showrooms (cash wholesale) / dealers / retail (share of units)", "65% / 10% / 25%", "v11 channel split; chains buy at the cash-wholesale price", None),
    ("Wholesale payment", "Within 60 days", "v11 — post-dated cheques", None),
    ("Raya share of chain & showroom sales (cash on delivery)", M.RAYA_SHARE, "Founder; B.TECH, I LOCK network and other showrooms pay within 60 days", PCT0),
    ("October 2027 order", "Full order (not cut)", "Founder 19 Dec 2026: supplier credit covers the cash", None),
    ("Registered capital now / required", f"EGP {M.CAPITAL_NOW_EGP:,} / {M.CAPITAL_NEW_EGP:,}", "Founder: needed to import in NORCO Egypt's own name, by end Dec 2026", None),
    ("Lawyer & paperwork for the capital increase", M.LAWYER_USD, f"EGP {M.LAWYER_EGP:,} (founder)", USD),
    ("Factory, product & quality registrations", 8000, "Founder: USD 5,000–8,000; top of range", USD),
    ("Monthly running costs, Year 1 average (EGP)", round(M.PREMISES_EGP[0]), "Operating Costs sheet; no 5th Settlement showroom", "#,##0"),
    ("Egypt corporate tax", M.TAX_EGYPT, "Losses carried forward", PCT),
    ("Maintenance contract price (per system a year)", M.AMC_EGP, "EGP; assumption", "#,##0"),
]
r = 5
for name, val, note, fmt in A:
    cell(ws, f"A{r}", name, F(10), L, border=True)
    cell(ws, f"B{r}", val, F(10, True, "1F4E9E"), R, fmt=fmt, border=True)
    ws.merge_cells(f"C{r}:H{r}"); cell(ws, f"C{r}", note, F(9, False, MUTED), L, border=True); r += 1
widths(ws, {"A": 44, "B": 26, **{c: 12 for c in "CDEFGH"}})

# ============================================================ 3. INVESTED CAPITAL
ws = wb.create_sheet("Invested Capital")
title(ws, "Money Already Invested by the Founders",
      "Pre-operation costs (V4) plus the first shipment, its customs and handling, the CRM, other one-time costs and Aug–Dec 2026 costs (founder, 17 and 20 Dec 2026).")
hdr(ws, 4, ["Item", "Date", "Original amount", "USD", "Category"])
r = 5; first = r
for d, dt, orig, usd, cat in M.PRE_OP:
    cell(ws, f"A{r}", d, F(10), L, border=True); cell(ws, f"B{r}", dt, F(10), C, border=True)
    cell(ws, f"C{r}", orig, F(10), C, border=True); cell(ws, f"D{r}", usd, F(10), R, fmt=USD, border=True)
    cell(ws, f"E{r}", cat, F(9, False, MUTED), L, border=True); r += 1
cell(ws, f"A{r}", "Subtotal — pre-operation spending", F(10, True, NAVY), L, border=True, fillc=BAND)
cell(ws, f"D{r}", f"=SUM(D{first}:D{r-1})", F(10, True, NAVY), R, fmt=USD, border=True, fillc=BAND); sub = r; r += 1
s0 = r
_cap_meta = [
        ("Nov 2026", "FOB cost", "Stock"), ("Nov 2026", "1 container", "Freight"), ("Dec 2026", "incl. VAT", "Import costs"),
        ("Dec 2026", "", "Import costs"), ("2026", "one-time", "Other"),
        ("2026", "", "Software"), ("Aug–Dec 2026", "EGP 50,000", "Rent"),
        ("Aug–Dec 2026", "5 × USD 4,000", "Salaries"), ("2026", "EGP 20,000", "Legal — Egypt")]
assert len(_cap_meta) == len(M.FOUNDERS_CAPITAL) - 1, "one date/category row per founders' capital item"
for (name, v), (dt, orig, cat) in zip(M.FOUNDERS_CAPITAL[1:], _cap_meta):
    cell(ws, f"A{r}", name, F(10), L, border=True); cell(ws, f"B{r}", dt, F(10), C, border=True)
    cell(ws, f"C{r}", orig, F(10), C, border=True); cell(ws, f"D{r}", v, F(10), R, fmt=USD, border=True, fillc="FFF6E0")
    cell(ws, f"E{r}", cat, F(9, False, MUTED), L, border=True); r += 1
cell(ws, f"A{r}", "TOTAL ALREADY INVESTED", F(11, True, WHITE), L, border=True, fillc=NAVY)
cell(ws, f"D{r}", f"=D{sub}+SUM(D{s0}:D{r-1})", F(11, True, WHITE), R, fmt=USD, border=True, fillc=NAVY)
for col in "BCE": cell(ws, f"{col}{r}", None, fillc=NAVY, border=True)
INV_TOTAL_REF = f"'Invested Capital'!D{r}"
r += 2
cell(ws, f"A{r}", "Already invested compared with the investment needed", F(11, True, GOLD), L); r += 1
for a, v in [("Already invested by the founders", f"={INV_TOTAL_REF}"), ("New investment needed", M.BUDGET_A),
             ("Total capital behind the plan", f"=B{r}+B{r+1}")]:
    cell(ws, f"A{r}", a, F(10, a.startswith("Total")), L, border=True); cell(ws, f"B{r}", v, F(10, a.startswith("Total")), R, fmt=USD, border=True); r += 1
cell(ws, f"A{r}", "Founders' part of the total", F(10), L, border=True); cell(ws, f"B{r}", f"=B{r-3}/B{r-1}", F(10), R, fmt=PCT, border=True); r += 2
cell(ws, f"A{r}", "Readiness", F(11, True, GOLD), L); r += 1
for a, b in [
    ("Showroom — 6th October City", "Renovated, furnished, operating; lease Jun 2026 – Jun 2028 at EGP 10,000/month"),
    ("Legal", f"Egypt company registered (capital EGP {M.CAPITAL_NOW_EGP:,}); capital increase to EGP {M.CAPITAL_NEW_EGP:,} by end Dec 2026 to import in its own name"),
    ("First shipment", f"Paid and customs cleared (USD {M.FIRST_ORDER_UAE_PRICE:,} FOB + USD {M.FIRST_ORDER_FREIGHT:,} freight = USD {M.FIRST_ORDER_UAE_PRICE + M.FIRST_ORDER_FREIGHT:,} CIF, + USD {M.FIRST_ORDER_CUSTOMS:,} customs + USD {M.FIRST_ORDER_HANDLING:,} handling) — about one container of stock"),
    ("CRM", "Full CRM software owned by NORCO Egypt"),
    ("Brand & web", "Logo, stationery and norcotrading.com live"),
]:
    cell(ws, f"A{r}", a, F(10, True), L, border=True); ws.merge_cells(f"B{r}:E{r}")
    cell(ws, f"B{r}", b, F(10), L, border=True); ws.row_dimensions[r].height = 28; r += 1
widths(ws, {"A": 60, "B": 14, "C": 18, "D": 14, "E": 18})

# ============================================================ 4. THE INVESTMENT & USE OF FUNDS
ws = wb.create_sheet("Investment & Use of Funds")
title(ws, "The Investment", "USD 650,000 for 30% (founder, 18 Dec 2026), checked against the month-by-month cash plan.")
hdr(ws, 4, ["Use of the investment", "USD", "Note"]); ws.merge_cells("C4:H4")
r = 5; first = r
for name, v in M.USE_OF_FUNDS:
    cell(ws, f"A{r}", name, F(10), L, border=True); cell(ws, f"B{r}", v, F(10), R, fmt=USD, border=True)
    ws.merge_cells(f"C{r}:H{r}"); cell(ws, f"C{r}", "", F(9), L, border=True); ws.row_dimensions[r].height = 28; r += 1
cell(ws, f"A{r}", "TOTAL INVESTMENT", F(11, True, WHITE), L, border=True, fillc=NAVY)
cell(ws, f"B{r}", f"=SUM(B{first}:B{r-1})", F(11, True, WHITE), R, fmt=USD, border=True, fillc=NAVY); r += 2
hdr(ws, r, ["How the amount was sized", "USD", "Note"]); ws.merge_cells(f"C{r}:H{r}"); r += 1
for a, v, n in [
    ("Lowest cash with no outside money", round(M.NEED_A_RAW), f"Month {M.NEED_A_MONTH} ({M.month_label(M.NEED_A_MONTH-1)}); supplier credit from day one"),
    ("Investment agreed", M.BUDGET_A, f"Lowest cash after investing: USD {M.CASH_A_LOW:,.0f}"),
    ("Cushion above the lowest cash point", round(M.BUDGET_A - M.NEED_A_RAW), "Thin: a 10% price cut or credit to chains would use it"),
    ("For comparison: lowest point + 10% + USD 150,000", M.BUDGET_SIZED, "What a fully cushioned budget would be"),
    ("of which paid in as registered capital", M.CAPITAL_INCREASE_USD, f"EGP {M.CAPITAL_INCREASE_EGP:,}: stays in NORCO Egypt's bank and funds stock"),
]:
    b_ = a.startswith("Investment")
    cell(ws, f"A{r}", a, F(10, b_), L, border=True); cell(ws, f"B{r}", v, F(10, b_), R, fmt=USD, border=True)
    ws.merge_cells(f"C{r}:H{r}"); cell(ws, f"C{r}", n, F(9, False, MUTED), L, border=True); r += 1
r += 1
hdr(ws, r, ["One-time set-up items", "USD", "Month"]); r += 1; first = r
for name, v, mth in M.SETUP:
    cell(ws, f"A{r}", name, F(10), L, border=True); cell(ws, f"B{r}", v, F(10), R, fmt=USD, border=True)
    cell(ws, f"C{r}", "Dec-26" if "lawyer" in name.lower() else M.month_label(mth), F(10), C, border=True); r += 1
cell(ws, f"A{r}", "Total set-up", F(10, True, NAVY), L, border=True, fillc=BAND)
cell(ws, f"B{r}", f"=SUM(B{first}:B{r-1})", F(10, True, NAVY), R, fmt=USD, border=True, fillc=BAND)
widths(ws, {"A": 66, "B": 14, **{c: 11 for c in "CDEFGH"}})

# ============================================================ 4b. SALES & ORDER PLAN
ws = wb.create_sheet("Sales & Orders")
title(ws, "Egypt Sales and Order Plan (containers)", "Founder: 1 container every 2 months to Sep 2028, 2 every 2 months from Oct 2028, 3 every 2 months from Oct 2030 (6, 7.5, 12, 13.5, 18 a year). Orders every 3 months, whole containers.")
hdr(ws, 4, ["Month", "Containers sold", "Containers ordered", "Stock at month end", "Units sold"])
r = 5; stock = M.FIRST_CONT; orders = M.PA["orders"]
for mth in range(24):
    if mth >= 2: stock += orders[mth - 2]
    stock -= M.EGY_SALES[mth]
    cell(ws, f"A{r}", M.month_label(mth), F(10), C, border=True)
    cell(ws, f"B{r}", M.EGY_SALES[mth], F(10), R, fmt="0.00", border=True)
    cell(ws, f"C{r}", orders[mth], F(10), R, fmt="0", border=True)
    cell(ws, f"D{r}", round(stock, 2), F(10), R, fmt="0.00", border=True)
    cell(ws, f"E{r}", f"=B{r}*{M.UNITS_PER_CONTAINER}", F(10), R, fmt="#,##0", border=True); r += 1
r += 1
hdr(ws, r, ["Year", "Containers sold", "Containers ordered", "", "Units sold"]); r += 1
for y in range(5):
    cell(ws, f"A{r}", M.YEAR_LABELS[y], F(10), L, border=True)
    cell(ws, f"B{r}", M.PA["cont_sold"][y], F(10), R, fmt="General", border=True)
    cell(ws, f"C{r}", M.PA["cont_ordered"][y], F(10), R, fmt="0", border=True)
    cell(ws, f"E{r}", M.PA["units"][y], F(10), R, fmt="#,##0", border=True); r += 1
r += 1
r = note_rows(ws, r, [f"Stock at launch: the first shipment, about {M.FIRST_CONT} container, already paid by the founders.",
                      "Each order arrives 2 months after it is placed and covers the following 3 months of sales; a small stock is carried."], width="E")
widths(ws, {"A": 22, "B": 16, "C": 18, "D": 18, "E": 14})

# ============================================================ 5. PRICE LIST
ws = wb.create_sheet("Price List")
title(ws, "Vestwoods Price List — Egypt (EGP, incl. 14% VAT)", "Founder's new price list (Dec 2026). Installed prices assumed to include EGP 12,500 installation and EGP 1,500 delivery, as in v11.")
hdr(ws, 4, ["Code", "Product", "Spec", "Cash wholesale", "Wholesale", "Retail", "In current order", "USD cash"])
r = 5
for code, prod, spec, cash, whole, retail, ino in M.PRICE_LIST:
    for col, v, fm in (("A", code, None), ("B", prod, None), ("C", spec, None), ("D", cash, "#,##0"),
                       ("E", whole, "#,##0"), ("F", retail, "#,##0"), ("G", "Yes" if ino else "", None)):
        cell(ws, f"{col}{r}", v, F(9, col == "B"), R if fm else L, fmt=fm, border=True)
    cell(ws, f"H{r}", f"=D{r}/{M.FX}", F(9), R, fmt=USD0, border=True); r += 1
widths(ws, {"A": 11, "B": 17, "C": 20, "D": 13, "E": 13, "F": 13, "G": 10, "H": 12})

# ============================================================ 6. MARKET PRICES
ws = wb.create_sheet("Market Prices")
title(ws, "Market Price Study — Egypt (box prices, Nov–Dec 2026)",
      "Prices found online and on social media. Sources: Ultra Solar Egypt official list (27 Nov 2026), Solar Market Egypt, Power Shop EG.")
hdr(ws, 4, ["Class", "Product", "Capacity", "Price (EGP)", "Seller", "Date", "USD @65", ""])
r = 5
for cls, prod, cap, egp, seller, dt in M.MARKET_PRICES:
    for col, v in zip("ABC", (cls, prod, cap)): cell(ws, f"{col}{r}", v, F(9), L, border=True)
    cell(ws, f"D{r}", egp, F(9, True), R, fmt="#,##0", border=True)
    cell(ws, f"E{r}", seller, F(9), L, border=True); cell(ws, f"F{r}", dt, F(9), C, border=True)
    cell(ws, f"G{r}", f"=D{r}/{M.FX}", F(9), R, fmt=USD0, border=True); r += 1
r += 1
cell(ws, f"A{r}", "NORCO vs market", F(11, True, NAVY), L); r += 1
hdr(ws, r, ["NORCO model", "Market class", "NORCO cash (EGP)", "Less install & delivery", "Market low", "Market high", "NORCO ÷ market mid", ""]); r += 1
for row in M.PRICE_COMPARE:
    norco, ratio = M.compare_ratio(row)
    cell(ws, f"A{r}", row[0], F(9, True), L, border=True); cell(ws, f"B{r}", row[1], F(9), L, border=True)
    cell(ws, f"C{r}", row[2], F(9), R, fmt="#,##0", border=True)
    cell(ws, f"D{r}", f"=C{r}-{M.INSTALL_DELIVERY_EGP if row[3] else 0}", F(9), R, fmt="#,##0", border=True)
    cell(ws, f"E{r}", row[4], F(9), R, fmt="#,##0", border=True); cell(ws, f"F{r}", row[5], F(9), R, fmt="#,##0", border=True)
    cell(ws, f"G{r}", f"=D{r}/AVERAGE(E{r}:F{r})", F(9, True, "B4441A" if ratio > 1.3 else TEAL), R, fmt='0.0"×"', border=True); r += 1
r += 1
r = note_rows(ws, r, [
    "Market prices are for the box only; NORCO prices include installation, delivery and service. Even after removing EGP 14,000 for installation and delivery, most NORCO battery prices are well above the market.",
    "NORCO's landed cost for the 5.12 kWh battery (USD 1,122 ≈ EGP 72,900) is already above the market selling price (~EGP 50,000). Lower prices need lower costs: the factory price, the FOB price and the planning exchange rate.",
    "The 6 kW hybrid inverter is priced in line with the market.",
])
widths(ws, {"A": 24, "B": 26, "C": 15, "D": 16, "E": 18, "F": 13, "G": 14, "H": 4})

# ============================================================ 7. UNIT ECONOMICS
ws = wb.create_sheet("Unit Economics")
title(ws, "Economics per Container — Egypt (372 units)", "Founder's v17 cost model and December 2026 price list. USD at FX 65.")
hdr(ws, 4, ["Line", "Per container (USD)", "Per unit (USD)", "% of net revenue"])
O = M.ORD; unit = O["units"]
lines = [("Revenue — cash wholesale: chains & showrooms (65% of units)", O["rev_cash"], 0), ("Revenue — wholesale (10%)", O["rev_wholesale"], 0),
         ("Revenue — retail, installed (25%)", O["rev_retail"], 0), ("NET REVENUE (ex-VAT)", O["net_revenue"], 1),
         ("Landed cost (CIF cost + Egypt import costs)", -O["landed_cogs"], 0), ("Installation", -O["installation"], 0),
         ("Delivery", -O["delivery"], 0), ("After-sales provision (1.5%)", -O["aftersales"], 0),
         ("GROSS CONTRIBUTION", O["gross_contrib"], 1), ("Egypt running costs (2 months, v17)", -O["egypt_opex_2mo"], 0),
         ("EGYPT PROFIT BEFORE TAX", O["egypt_np_pretax"], 2)]
r = 5
for name, val, lvl in lines:
    fc = NAVY if lvl == 2 else (BAND if lvl == 1 else None); col = WHITE if lvl == 2 else (NAVY if lvl else INK)
    cell(ws, f"A{r}", name, F(10, lvl > 0, col), L, border=True, fillc=fc)
    cell(ws, f"B{r}", round(val, 2), F(10, lvl > 0, col), R, fmt=USD, border=True, fillc=fc)
    cell(ws, f"C{r}", f"=B{r}/{unit}", F(10, lvl > 0, col), R, fmt=USD, border=True, fillc=fc)
    cell(ws, f"D{r}", f"=B{r}/$B$8", F(10, lvl > 0, col), R, fmt=PCT, border=True, fillc=fc); r += 1
r += 1
cell(ws, f"A{r}", "Landed cost per container", F(10, True, NAVY), L); r += 1
for a, v in [("FOB cost (supplier price)", round(M.SUPPLY_PRICE_PO)), ("Sea freight & insurance", M.FREIGHT_PO),
             ("CIF cost", round(M.SUPPLY_PRICE_PO + M.FREIGHT_PO)), ("Egypt import costs", round(M.IMPORT_PO)), ("Landed cost", round(M.LANDED_PO))]:
    cell(ws, f"A{r}", a, F(10), L, border=True); cell(ws, f"B{r}", v, F(10), R, fmt=USD, border=True); r += 1
widths(ws, {"A": 60, "B": 17, "C": 16, "D": 16})

# ============================================================ 8. MARKET SIZE & SHARE
ws = wb.create_sheet("Market Size & Share")
title(ws, "Market Size and NORCO's Market Share — Egypt",
      "Egypt battery market USD 728M (2025), +18.4% a year (Next Move Strategy Consulting). Lithium storage for homes & businesses assumed at 15%.")
hdr(ws, 4, ["USD", *YL])
cell(ws, "A5", "Egypt battery market", F(10), L, border=True)
cell(ws, "A6", "Storage share (assumption)", F(10), L, border=True)
cell(ws, "A7", "Lithium storage for homes & businesses", F(10, True, NAVY), L, border=True, fillc=BAND)
cell(ws, "A8", "NORCO sales", F(10), L, border=True)
cell(ws, "A9", "NORCO share of home & business storage", F(10, True, TEAL), L, border=True)
cell(ws, "A10", "NORCO share of the whole battery market", F(10), L, border=True)
for i, c_ in enumerate(COLS5):
    cell(ws, f"{c_}5", f"={M.BATTERY_MKT_2025}*(1+{M.BATTERY_CAGR})^{2+i}", F(10), R, fmt=USD, border=True)
    cell(ws, f"{c_}6", M.STORAGE_SHARE, F(10, True, "1F4E9E"), R, fmt=PCT0, border=True, fillc="FFF6E0")
    cell(ws, f"{c_}7", f"={c_}5*{c_}6", F(10, True, NAVY), R, fmt=USD, border=True, fillc=BAND)
    cell(ws, f"{c_}8", round(PA["net_revenue"][i]), F(10), R, fmt=USD, border=True)
    cell(ws, f"{c_}9", f"={c_}8/{c_}7", F(10, True, TEAL), R, fmt=PCT, border=True)
    cell(ws, f"{c_}10", f"={c_}8/{c_}5", F(10), R, fmt="0.00%", border=True)
r = 12
r = note_rows(ws, r, ["Solar capacity in Egypt: 3.59 GW (2025), 4.28 GW (2026), 10.28 GW forecast for 2031 (Mordor Intelligence) — each new solar system is a potential battery sale.",
                      "Major home appliances in Egypt: about USD 2.83 billion in 2026 (Mordor Intelligence) — the market served by Raya, B.TECH and electrical showrooms.",
                      "Egypt targets 42% renewable power by 2030; frequent power cuts in 2023–24 created lasting demand for home backup.",
                      "The 15% storage share is an assumption; change the yellow cells to test it."])
widths(ws, {"A": 44, **{c: 15 for c in "BCDEF"}})

# ============================================================ 9. STAFF PLAN
ws = wb.create_sheet("Staff Plan")
title(ws, "Staffing Plan", "Per founder (18 Dec 2026): eight people from January 2027 (five, plus an assistant, a driver and an office boy). Management in USD (total cost); Egypt salaries in EGP plus 18.75% social insurance.")
hdr(ws, 4, ["Role", "Start", "Monthly gross", *[f"Y{i+1}" for i in range(5)]])
r = 5; first = r
for role, start, sal, hc in M.STAFF_PLAN:
    cell(ws, f"A{r}", role, F(10), L, border=True); cell(ws, f"B{r}", start, F(10), C, border=True)
    cell(ws, f"C{r}", sal, F(10), R, border=True)
    for i, col in enumerate("DEFGH"): cell(ws, f"{col}{r}", hc[i], F(10), C, border=True)
    r += 1
cell(ws, f"A{r}", "Total headcount", F(10, True, NAVY), L, border=True, fillc=BAND)
for col in "DEFGH": cell(ws, f"{col}{r}", f"=SUM({col}{first}:{col}{r-1})", F(10, True, NAVY), C, border=True, fillc=BAND)
r += 1
cell(ws, f"A{r}", "Annual staff cost (USD, incl. social insurance)", F(10, True, NAVY), L, border=True)
for i, col in enumerate("DEFGH"): cell(ws, f"{col}{r}", M.STAFF_COST_TOTAL[i], F(10, True, NAVY), R, fmt=USD, border=True)
r += 2
r = note_rows(ws, r, ["Installation and after-sales are outsourced (After-Sales sheet); cleaning by a cleaning company (Operating Costs). OjOMoney supports registrations, sales contracts, B2B and B2C in return for shares — no sales commissions.",
                      "Installation is subcontracted at EGP 12,500 per installed unit (inside the per-order economics)."])
widths(ws, {"A": 48, "B": 10, "C": 14, **{c: 8 for c in "DEFGH"}})

# ============================================================ 9b. OPERATING COSTS (monthly running costs)
ws = wb.create_sheet("Operating Costs")
title(ws, "Monthly Running Costs — showrooms, warehouse, office and other costs (NORCO Egypt)",
      "Checked against v11 'Opex' and Investor Model V4 'Monthly P&L Year 1'. EGP a month; USD at FX 65. Salaries are on the Staff Plan sheet.")
hdr(ws, 4, ["Cost line", "EGP / month", "Starts month (1 = Jan 2027)", "USD / month", *[f"Y{i+1} USD" for i in range(5)], "Source", "V4 had (a month)"])
r = 5; first = r
for name, egp, st, src, v4 in M.OPEX_LINES:
    cell(ws, f"A{r}", name, F(10), L, border=True)
    cell(ws, f"B{r}", egp, F(10), R, fmt=USD, border=True, fillc="FFF6E0")
    cell(ws, f"C{r}", st + 1, F(10), C, border=True, fillc="FFF6E0")
    cell(ws, f"D{r}", f"=B{r}/{M.FX}", F(10), R, fmt=USD, border=True)
    for i, col in enumerate("EFGHI"):
        cell(ws, f"{col}{r}", f"=B{r}*MAX(0,MIN(12,{12*(i+1)}-C{r}+1))/{M.FX}", F(10), R, fmt=USD, border=True)
    cell(ws, f"J{r}", src, F(9, False, MUTED), L, border=True); cell(ws, f"K{r}", v4, F(9, False, MUTED), C, border=True)
    r += 1
OPX_TOT = r
cell(ws, f"A{r}", "TOTAL RUNNING COSTS", F(10, True, WHITE), L, border=True, fillc=NAVY)
cell(ws, f"B{r}", f"=SUMIF(C{first}:C{r-1},\"<=9\",B{first}:B{r-1})", F(10, True, WHITE), R, fmt=USD, border=True, fillc=NAVY)
cell(ws, f"C{r}", "from Sep 2027", F(9, True, WHITE), C, border=True, fillc=NAVY)
cell(ws, f"D{r}", f"=B{r}/{M.FX}", F(10, True, WHITE), R, fmt=USD, border=True, fillc=NAVY)
for col in "EFGHI": cell(ws, f"{col}{r}", f"=SUM({col}{first}:{col}{r-1})", F(10, True, WHITE), R, fmt=USD, border=True, fillc=NAVY)
OPX_COL = dict(zip(COLS5, "EFGHI"))
r += 1
cell(ws, f"A{r}", "Egypt staff (Staff Plan sheet)", F(10), L, border=True)
for i, col in enumerate("EFGHI"): cell(ws, f"{col}{r}", M.EGYPT_STAFF[i], F(10), R, fmt=USD, border=True)
r += 1
cell(ws, f"A{r}", "Marketing (Marketing Plan sheet)", F(10), L, border=True)
for i, col in enumerate("EFGHI"): cell(ws, f"{col}{r}", M.MARKETING[i], F(10), R, fmt=USD, border=True)
r += 1
cell(ws, f"A{r}", "Fixed costs of NORCO Egypt before service team", F(10, True, NAVY), L, border=True, fillc=BAND)
for col in "EFGHI": cell(ws, f"{col}{r}", f"=SUM({col}{OPX_TOT}:{col}{r-1})", F(10, True, NAVY), R, fmt=USD, border=True, fillc=BAND)
cell(ws, f"D{r}", f"=E{r}/12", F(10, True, NAVY), R, fmt=USD, border=True, fillc=BAND)
r += 2
cell(ws, f"A{r}", "ONE-TIME SET-UP COSTS (Year 1)", F(10, True, GOLD), L); r += 1
hdr(ws, r, ["Item", "USD", "Month"]); r += 1; s0 = r
for name, usd, mm in M.SETUP:
    cell(ws, f"A{r}", name, F(10), L, border=True); cell(ws, f"B{r}", usd, F(10), R, fmt=USD, border=True)
    cell(ws, f"C{r}", "Dec-26" if "lawyer" in name.lower() else M.month_label(mm), F(10), C, border=True); r += 1
cell(ws, f"A{r}", "Total set-up", F(10, True, NAVY), L, border=True, fillc=BAND)
cell(ws, f"B{r}", f"=SUM(B{s0}:B{r-1})", F(10, True, NAVY), R, fmt=USD, border=True, fillc=BAND); r += 2
r = note_rows(ws, r, ["Yellow cells are inputs. The warehouse rent is an estimate until the lease is signed; no 5th Settlement showroom; office rent about EGP 500,000 a year (founder).",
                      "V4 priced Cairo rents in USD (showroom USD 2,500, office USD 3,000, warehouse USD 3,000 a month), three to four times current EGP market rates; v11 EGP figures are used instead.",
                      "Delivery to clients (EGP 1,500 a unit) and installation are inside the per-order economics, not here."], width="K")
widths(ws, {"A": 50, "B": 13, "C": 14, "D": 12, **{c: 11 for c in "EFGHI"}, "J": 40, "K": 14})

# ============================================================ 10. 5-YEAR P&L (Scenario A)
ws = wb.create_sheet("5-Year P&L")
title(ws, "5-Year P&L — NORCO Egypt, with the investment",
      "USD. Egypt revenue counted when units sell. Subtotals and taxes are live formulas.")
hdr(ws, 4, ["USD", *YL, "5-yr total"])
ROW = {}
def put(r, key, label, vals=None, formula=None, fmt=USD, lvl=0, total=True):
    ROW[key] = r
    fc = NAVY if lvl == 2 else (BAND if lvl == 1 else None); col = WHITE if lvl == 2 else (NAVY if lvl else INK)
    cell(ws, f"A{r}", label, F(10, lvl > 0, col), L, border=True, fillc=fc)
    for i, c_ in enumerate(COLS5):
        v = formula(c_) if formula else (round(vals[i]) if fmt not in (PCT, "0.0") else vals[i])
        cell(ws, f"{c_}{r}", v, F(10, lvl > 0, col), R, fmt=fmt, border=True, fillc=fc)
    cell(ws, f"G{r}", f"=SUM(B{r}:F{r})" if total else None, F(10, lvl > 0, col), R, fmt=fmt, border=True, fillc=fc)
r = 5
cell(ws, f"A{r}", "NORCO EGYPT", F(10, True, GOLD), L); r += 1
put(r, "cs", "Containers sold", PA["cont_sold"], fmt="General"); r += 1
put(r, "u", "Units sold", PA["units"], fmt="#,##0"); r += 1
put(r, "rc", "  Cash wholesale (chains & showrooms)", PA["rev_cash"]); r += 1
put(r, "rw", "  Wholesale", PA["rev_wholesale"]); r += 1
put(r, "rr", "  Retail, installed", PA["rev_retail"]); r += 1
put(r, "rev", "Egypt net revenue", formula=lambda c: f"=SUM({c}{ROW['rc']}:{c}{ROW['rr']})", lvl=1); r += 1
put(r, "cogs", "Landed cost of goods", [-x for x in PA["landed_cogs"]]); r += 1
put(r, "inst", "Installation & delivery", [-x for x in PA["install_delivery"]]); r += 1
put(r, "afs", "After-sales provision (1.5%)", [-x for x in PA["aftersales_prov"]]); r += 1
put(r, "gc", "Gross contribution", formula=lambda c: f"={c}{ROW['rev']}+SUM({c}{ROW['cogs']}:{c}{ROW['afs']})", lvl=1); r += 1
put(r, "svr", "After-sales service revenue (maintenance contracts, call-outs)", PA["service_rev"]); r += 1
put(r, "ox", "Egypt staff (incl. social insurance)", [-x for x in M.EGYPT_STAFF]); r += 1
put(r, "ox2", "Showrooms, warehouse, office & running costs", formula=lambda c: f"=-'Operating Costs'!{OPX_COL[c]}{OPX_TOT}"); r += 1
put(r, "mk", "Marketing", [-x for x in PA["marketing"]]); r += 1
put(r, "svc", "Service contract (retainer + visits)", [-x for x in PA["service_cost"]]); r += 1
put(r, "one", "One-off: capital-increase lawyer & paperwork, registrations", [-x for x in PA["one_off"]]); r += 1
put(r, "dep", "Depreciation", [-x for x in PA["depreciation"]]); r += 1
put(r, "ebt", "Egypt profit before tax", formula=lambda c: f"=SUM({c}{ROW['gc']}:{c}{ROW['dep']})", lvl=1); r += 1
put(r, "tax", "Egypt corporate tax (22.5%)", formula=lambda c: f"=-MAX({c}{ROW['ebt']},0)*{M.TAX_EGYPT}"); r += 1
put(r, "np", "EGYPT NET PROFIT", formula=lambda c: f"={c}{ROW['ebt']}+{c}{ROW['tax']}", lvl=2); r += 2
put(r, "grev", "TOTAL REVENUE (sales + service)", formula=lambda c: f"={c}{ROW['rev']}+{c}{ROW['svr']}", lvl=1); r += 1
put(r, "gnp", "NET PROFIT AFTER TAX", formula=lambda c: f"={c}{ROW['np']}", lvl=2); r += 1
put(r, "gm", "Net margin", formula=lambda c: f"={c}{ROW['gnp']}/{c}{ROW['grev']}", fmt=PCT, total=False); r += 1
widths(ws, {"A": 56, **{c: 14 for c in "BCDEFG"}}); ws.freeze_panes = "B5"
PNL_ROW = dict(ROW)

# ============================================================ 11 & 12. CASH FLOWS (Scenario A)
CF_LINES = [
    ("CASH IN", None),
    ("Egypt customer collections", ["col_egypt"]),
    ("Import VAT recovered", ["vat_recovered"]),
    ("After-sales service revenue", ["service_rev"]),
    ("Investor capital (paid Dec 2026; incl. EGP 1.9M capital increase)", ["investor_in"]),
    ("CASH OUT", None),
    ("Supplier: FOB cost & sea freight (CIF)", ["pay_supplier"]),
    ("Egypt duties, import costs & import VAT", ["pay_import"]),
    ("Installation, delivery, after-sales provision", ["pay_variable"]),
    ("Egypt staff, showrooms, warehouse, office & running costs", ["opex_core"]),
    ("Marketing", ["opex_marketing"]),
    ("Installation & after-sales service contract", ["opex_service"]),
    ("Set-up & equipment", ["capex"]),
    ("Corporate taxes (prior year)", ["tax"]),
    ("Profit paid to owners (prior year)", ["dividends"]),
]
def cash_sheet(ws, f, periods, colfn, start_cash_label):
    r = 5; first_line = None; rows_in = []; rows_out = []; section = None
    for lab, cats in CF_LINES:
        if cats is None:
            cell(ws, f"A{r}", lab, F(10, True, GOLD), L); section = lab; r += 1; continue
        cell(ws, f"A{r}", lab, F(10), L, border=True)
        for i, p in enumerate(periods):
            v = sum(colfn(cat, p) for cat in cats)
            cell(ws, f"{get_column_letter(2+i)}{r}", round(v), F(10), R, fmt=USD, border=True)
        (rows_in if section == "CASH IN" else rows_out).append(r); r += 1
    n = len(periods); last = get_column_letter(1 + n)
    cell(ws, f"A{r}", "NET CASH FLOW", F(10, True, NAVY), L, border=True, fillc=BAND)
    for i in range(n):
        col = get_column_letter(2 + i)
        cell(ws, f"{col}{r}", "=" + "+".join(f"{col}{x}" for x in rows_in + rows_out), F(10, True, NAVY), R, fmt=USD, border=True, fillc=BAND)
    net = r; r += 1
    cell(ws, f"A{r}", start_cash_label, F(10, True, WHITE), L, border=True, fillc=NAVY)
    for i in range(n):
        col = get_column_letter(2 + i); prev = get_column_letter(1 + i)
        cell(ws, f"{col}{r}", f"={col}{net}" if i == 0 else f"={prev}{r}+{col}{net}", F(10, True, WHITE), R, fmt=USD, border=True, fillc=NAVY)
    return r

ws = wb.create_sheet("Cash Flow Year 1")
title(ws, "Monthly Cash Flow — Year 1 (Jan – Dec 2027), with the investment",
      f"Investment USD {M.BUDGET_A:,} paid in December 2026 (shown in January). Supplier credit: 10% at order, 90% after 90 days. First shipment already paid by the founders.")
hdr(ws, 4, ["USD", *M.MONTHS_Y1])
cash_sheet(ws, FA, list(range(12)), lambda cat, m: FA[cat][m], "CLOSING CASH")
widths(ws, {"A": 42, **{get_column_letter(i): 11 for i in range(2, 14)}}); ws.freeze_panes = "B5"

ws = wb.create_sheet("5Y Cash Flow")
title(ws, "Five-Year Cash Flow — with the investment", "Annual. From Month 13 Vestwoods is paid 10% at order and 90% three months later.")
hdr(ws, 4, ["USD", *YL])
cash_sheet(ws, FA, list(range(5)), lambda cat, y: yrsum(cat, y), "CLOSING CASH")
widths(ws, {"A": 42, **{c: 15 for c in "BCDEF"}}); ws.freeze_panes = "B5"

# ============================================================ 13. AFTER-SALES SERVICE
ws = wb.create_sheet("After-Sales Service")
title(ws, "Installation & After-Sales — One Service Contract",
      "Outsourced to a service company: installation per unit (in the order cost), monthly retainer, maintenance visits and call-outs at 70% of the client price.")
hdr(ws, 4, ["Line", *YL, "5-yr total"])
r = 5
for lab, vals, fmt in [("Installed base at start of year (systems)", PA["installed_base"], "#,##0"),
                       ("Maintenance contracts (20% chain & showroom, 10% retail)", PA["amc_contracts"], "#,##0"),
                       ("Service-partner retainer (EGP a month)", M.SERVICE_RETAINER_EGP, "#,##0")]:
    cell(ws, f"A{r}", lab, F(10), L, border=True)
    for i, c_ in enumerate(COLS5): cell(ws, f"{c_}{r}", vals[i], F(10), R, fmt=fmt, border=True)
    r += 1
cell(ws, f"A{r}", "Service revenue (USD)", F(10), L, border=True)
for i, c_ in enumerate(COLS5): cell(ws, f"{c_}{r}", round(PA["service_rev"][i]), F(10), R, fmt=USD, border=True)
cell(ws, f"G{r}", f"=SUM(B{r}:F{r})", F(10, True), R, fmt=USD, border=True); rv = r; r += 1
cell(ws, f"A{r}", "Service contract cost: retainer + 70% of visits and call-outs (USD)", F(10), L, border=True)
for i, c_ in enumerate(COLS5): cell(ws, f"{c_}{r}", -PA["service_cost"][i], F(10), R, fmt=USD, border=True)
cell(ws, f"G{r}", f"=SUM(B{r}:F{r})", F(10, True), R, fmt=USD, border=True); ct = r; r += 1
cell(ws, f"A{r}", "Service result", F(10, True, NAVY), L, border=True, fillc=BAND)
for c_ in COLS5 + "G": cell(ws, f"{c_}{r}", f"={c_}{rv}+{c_}{ct}", F(10, True, NAVY), R, fmt=USD, border=True, fillc=BAND)
r += 2
r = note_rows(ws, r, [f"Installation EGP 12,500 and delivery EGP 1,500 per unit are paid to the service partner per job and are inside the per-order cost (USD {M.PC['installation']:,.0f} installation a container).",
                      f"Contract price EGP {M.AMC_EGP:,} a year per system (two visits); call-outs EGP {M.CALLOUT_EGP:,} on 5% of systems a year.",
                      "No in-house technicians, vans or tools. The retainer and the 70% share are estimates to replace with quotes from licensed service companies."])
widths(ws, {"A": 50, **{c: 13 for c in "BCDEFG"}})

# ============================================================ 15. OJOMONEY
ws = wb.create_sheet("OjOMoney")
title(ws, "OjOMoney — Services for Shares",
      "Services requested by NORCO: product & quality registrations, sales contracts, B2B, B2C. Priced from OjOMoney's own fee list (contract 15 Dec 2026, scenarios v26.1).")
hdr(ws, 4, ["Service", "Value (USD)", "Basis"]); ws.merge_cells("C4:H4")
r = 5; first = r
for name, basis, egp in M.OJO_SERVICES:
    cell(ws, f"A{r}", name, F(10), L, border=True); cell(ws, f"B{r}", f"={egp}/{M.FX}", F(10), R, fmt=USD, border=True)
    ws.merge_cells(f"C{r}:H{r}"); cell(ws, f"C{r}", f"{basis} (EGP {egp:,})", F(9, False, MUTED), L, border=True); r += 1
cell(ws, f"A{r}", "2% success fee on B2B partnership sales (wholesale), 5 years", F(10), L, border=True)
cell(ws, f"B{r}", round(M.OJO_SUCCESS_USD), F(10), R, fmt=USD, border=True)
ws.merge_cells(f"C{r}:H{r}"); cell(ws, f"C{r}", "OjOMoney contract: 2% of net sales through partnerships", F(9, False, MUTED), L, border=True); r += 1
cell(ws, f"A{r}", "VALUE OF OJOMONEY'S SERVICES (V)", F(11, True, WHITE), L, border=True, fillc=NAVY)
cell(ws, f"B{r}", f"=SUM(B{first}:B{r-1})", F(11, True, WHITE), R, fmt=USD, border=True, fillc=NAVY); OJO_TOT = r; r += 2
cell(ws, f"A{r}", "OjOMoney's formula: share = V ÷ (company value before + V), capped at 25%, earned 20% a year over 5 years", F(10, True, NAVY), L); r += 1
hdr(ws, r, ["Company value before", "USD", "OjOMoney share"]); r += 1
for lab, pre in [("Cost basis (money already invested)", M.PRE_COST), ("Agreed offer value", M.PRE_REC), ("Profit basis", M.PRE_EARN)]:
    cell(ws, f"A{r}", lab, F(10), L, border=True); cell(ws, f"B{r}", pre, F(10), R, fmt=USD, border=True)
    cell(ws, f"C{r}", f"=MIN($B${OJO_TOT}/(B{r}+$B${OJO_TOT}),{M.OJO_CAP})", F(10, True, TEAL), R, fmt=PCT0, border=True); r += 1
for pct in (0.12, 0.15):
    cell(ws, f"A{r}", f"Company value at which the formula gives {pct*100:.0f}%", F(10), L, border=True)
    cell(ws, f"B{r}", f"=$B${OJO_TOT}/{pct}-$B${OJO_TOT}", F(10), R, fmt=USD, border=True)
    cell(ws, f"C{r}", pct, F(10), R, fmt=PCT0, border=True); r += 1
r += 1
r = note_rows(ws, r, ["Not counted: the CRM (NORCO's own), digital marketing and accounting — NORCO covers these itself.",
                      "Registrations are not priced in OjOMoney's documents; EGP 250,000 is a NORCO estimate.",
                      "Replaces the cash services contract of 15 Dec 2026 (EGP 2.75M one-off less EGP 115,000, plus monthly fees): no cash fees in this plan.",
                      "Suggested terms: shares earned 20% a year against agreed targets (registrations done, partnership contracts signed, B2C process live), with buy-back of unearned shares if the partnership ends early."])
widths(ws, {"A": 60, **{c: 15 for c in "BCDEFGH"}})

# ============================================================ 14. INVESTOR SHARES
ws = wb.create_sheet("Investor Shares")
title(ws, "The Investor's Share — new shares in NORCO Egypt",
      f"The investor pays USD {M.BUDGET_A:,} in December 2026 for new shares. OjOMoney also receives new shares for its services. Shares after the investment: Nour Al Agha 55%, Mahmoud Sherif 5%, Mohamad Higazi 5%, OjOMoney 5%, investor 30%.")
hdr(ws, 4, ["Item", "USD", "Note"]); ws.merge_cells("C4:H4")
r = 5
for a, v, n in [("New investment", M.BUDGET_A, "Paid December 2026; includes the EGP 1.9M capital increase"),
                ("Already invested by the founders", f"={INV_TOTAL_REF}", "Invested Capital sheet"),
                ("Value of OjOMoney's services (5 years)", f"='OjOMoney'!B{OJO_TOT}", "OjOMoney sheet — priced from OjOMoney's own fee list"),
                ("Net profit, Year 2 (after tax)", round(PA["group_np"][1]), "One container every two months")]:
    cell(ws, f"A{r}", a, F(10, True), L, border=True); cell(ws, f"B{r}", v, F(10, True, NAVY), R, fmt=USD, border=True)
    ws.merge_cells(f"C{r}:H{r}"); cell(ws, f"C{r}", n, F(9, False, MUTED), L, border=True); r += 1
inv_r, fnd_r, ojo_r, np_r = 5, 6, 7, 8
r += 1
hdr(ws, r, ["Valuation method", "Company value before (USD)", "OjOMoney (own formula)", "Investor share", "Founders after", "5-yr IRR", "Multiple", ""]); r += 1
mrow = {}
for lab, pre, key in [("1. Cost basis — money already invested", f"=B{fnd_r}", "cost"),
                      ("2. Profit basis — 4 × Year-2 profit after tax", f"=ROUND(4*B{np_r},-4)", "earn"),
                      (f"3. Agreed offer — {M.SHARE_REC*100:.0f}% for the investment", None, "rec")]:
    mrow[key] = r
    cell(ws, f"A{r}", lab, F(10, key == "rec"), L, border=True, fillc=BAND if key == "rec" else None)
    cell(ws, f"B{r}", pre if pre else f"=B{inv_r}/{M.SHARE_REC}-B{inv_r}-B{ojo_r}", F(10, key == "rec"), R, fmt=USD, border=True)
    cell(ws, f"C{r}", f"=MIN(B{ojo_r}/(B{r}+B{ojo_r}),{M.OJO_CAP})", F(10), R, fmt=PCT0, border=True)
    cell(ws, f"D{r}", f"=ROUND(B{inv_r}/(B{r}+B{ojo_r}+B{inv_r}),2)", F(10, True, TEAL), R, fmt=PCT0, border=True)
    cell(ws, f"E{r}", f"=ROUND((1-C{r})*(1-D{r}),2)" if key != "rec" else 1 - M.OJO_MODEL - M.SHARE_REC, F(10), R, fmt=PCT0, border=True)
    cell(ws, f"F{r}", M.RET_A[key]["irr"], F(10), R, fmt=PCT, border=True)
    cell(ws, f"G{r}", M.RET_A[key]["moic"], F(10), R, fmt=MULT, border=True); r += 1
rec_row = mrow["rec"]
r += 1
cell(ws, f"A{r}", f"Investor cash flows at the agreed {M.SHARE_REC*100:.0f}%", F(10, True, NAVY), L); r += 1
hdr(ws, r, ["", "Dec 2026", *YL, ""]); r += 1
cell(ws, f"A{r}", "Investor cash flow (share of profit paid + Year-5 sale)", F(10), L, border=True)
for i, v in enumerate(M.RET_A["rec"]["cf"]):
    cell(ws, f"{get_column_letter(2+i)}{r}", round(v), F(10), R, fmt=USD, border=True)
cf_row = r; r += 1
cell(ws, f"A{r}", "IRR (live formula)", F(10, True, NAVY), L, border=True)
cell(ws, f"B{r}", f"=IRR(B{cf_row}:G{cf_row})", F(10, True, TEAL), R, fmt=PCT, border=True); r += 2
hdr(ws, r, ["Shareholder", "Today", "After OjOMoney & investor", "", "", "", "", ""]); r += 1
first = r
today = dict(M.PARTNERS_NOW)
for name, after in M.CAP_TABLE:
    inv_ = name == "New investor"
    cell(ws, f"A{r}", name, F(10, inv_, TEAL if inv_ else INK), L, border=True)
    cell(ws, f"B{r}", today.get(name, 0), F(10), R, fmt=PCT0, border=True)
    cell(ws, f"C{r}", after, F(10, True, "1F4E9E"), R, fmt=PCT0, border=True, fillc="FFF6E0"); r += 1
cell(ws, f"A{r}", "Total", F(10, True, NAVY), L, border=True, fillc=BAND)
cell(ws, f"B{r}", f"=SUM(B{first}:B{r-1})", F(10, True), R, fmt=PCT0, border=True, fillc=BAND)
cell(ws, f"C{r}", f"=SUM(C{first}:C{r-1})", F(10, True), R, fmt=PCT0, border=True, fillc=BAND); r += 2
r = note_rows(ws, r, ["Profit paid out: each year's profit after tax is paid in December of the same year, keeping USD 250,000 plus the next April's tax in the bank.",
                      "Exit: the investor's share sold at 5 × Year-5 profit. Illustrative, for discussion; subject to the shareholders' agreement.",
                      "Today's split is as registered: Nour Al Agha 80%, Mahmoud Sherif 10%, Mohamad Higazi 10%.",
                      f"Shares after the investment are as agreed by the founder (18 Dec 2026); {M.SHARE_REC*100:.0f}% for the investment implies the company value in method 3."])
widths(ws, {"A": 54, **{c: 16 for c in "BCDEFGH"}})


# ============================================================ 16. SENSITIVITY
ws = wb.create_sheet("Sensitivity")
title(ws, "Sensitivity — Egypt prices and volumes (with the investment)", "All other assumptions unchanged.")
hdr(ws, 4, ["Egypt price change", "Egypt net profit Y2", "5-yr net profit", "Lowest cash", "", "", "", ""])
r = 5
for cut, e, g, lo in M.SENS_PRICE:
    cell(ws, f"A{r}", f"−{cut*100:.0f}%" if cut else "Price list", F(10, True), C, border=True)
    for col, v in (("B", e), ("C", g), ("D", lo)): cell(ws, f"{col}{r}", round(v), F(10), R, fmt=USD, border=True)
    r += 1
cell(ws, f"A{r+1}", f"Egypt stops making a profit at a price cut of about {M.BREAKEVEN_PRICE_CUT*100:.0f}%. The market check suggests prices may need to fall further — costs must come down too.", F(9, False, MUTED, True), L)
ws.merge_cells(f"A{r+1}:H{r+1}"); ws.row_dimensions[r+1].height = 28
r += 3
hdr(ws, r, ["Egypt volume", "Egypt net profit Y2", "5-yr net profit", "Lowest cash", "", "", "", ""]); r += 1
for v, e, g, lo in M.SENS_VOLUME:
    cell(ws, f"A{r}", f"{v*100:.0f}% of plan", F(10, True), C, border=True)
    for col, x in (("B", e), ("C", g), ("D", lo)): cell(ws, f"{col}{r}", round(x), F(10), R, fmt=USD, border=True)
    r += 1
widths(ws, {"A": 20, **{c: 18 for c in "BCDEFGH"}})

# ============================================================ 17. MARKETING BUDGET
ws = wb.create_sheet("Marketing Plan")
title(ws, "Marketing Budget & KPIs", "Year-1 budget by activity and by month; budget by year (Years 2–5 spread evenly by month); targets.")
hdr(ws, 4, ["Year-1 activity", "USD", "", "", "", "", "", ""])
r = 5; first = r
for a, v in M.MARKETING_Y1:
    cell(ws, f"A{r}", a, F(10), L, border=True); cell(ws, f"B{r}", v, F(10), R, fmt=USD, border=True); r += 1
cell(ws, f"A{r}", "Total Year 1", F(10, True, NAVY), L, border=True, fillc=BAND)
cell(ws, f"B{r}", f"=SUM(B{first}:B{r-1})", F(10, True, NAVY), R, fmt=USD, border=True, fillc=BAND); r += 2
hdr(ws, r, ["Year-1 budget by month (USD)", *M.MARKETING_SHORT, "Total"]); r += 1
mfirst = r; mcols = [get_column_letter(2 + j) for j in range(len(M.MARKETING_SHORT))]; tcol = get_column_letter(2 + len(mcols))
for m_ in range(12):
    cell(ws, f"A{r}", M.month_label(m_), F(10), L, border=True)
    for j, c_ in enumerate(mcols): cell(ws, f"{c_}{r}", M.MARKETING_MONTHLY_Y1[j][m_], F(10), R, fmt=USD, border=True)
    cell(ws, f"{tcol}{r}", f"=SUM({mcols[0]}{r}:{mcols[-1]}{r})", F(10, True), R, fmt=USD, border=True); r += 1
cell(ws, f"A{r}", "Total 2027", F(10, True, NAVY), L, border=True, fillc=BAND)
for c_ in mcols + [tcol]:
    cell(ws, f"{c_}{r}", f"=SUM({c_}{mfirst}:{c_}{r-1})", F(10, True, NAVY), R, fmt=USD, border=True, fillc=BAND)
r += 1
cell(ws, f"A{r}", "Check: matches the Year-1 activity total", F(9, False, MUTED), L)
cell(ws, f"{tcol}{r}", f'=IF({tcol}{r-1}=B{first + len(M.MARKETING_Y1)},"OK","CHECK")', F(9, True), C); r += 2
hdr(ws, r, ["Budget by year", *YL, ""]); r += 1
cell(ws, f"A{r}", "Marketing (USD)", F(10), L, border=True)
for i, c_ in enumerate(COLS5): cell(ws, f"{c_}{r}", M.MARKETING[i], F(10), R, fmt=USD, border=True)
yrow = r
r += 1; cell(ws, f"A{r}", "Average a month (USD)", F(10), L, border=True)
for c_ in COLS5: cell(ws, f"{c_}{r}", f"={c_}{yrow}/12", F(10), R, fmt=USD, border=True)
r += 1; cell(ws, f"A{r}", "% of revenue", F(10), L, border=True)
for i, c_ in enumerate(COLS5): cell(ws, f"{c_}{r}", M.MARKETING[i] / PA["group_revenue"][i], F(10), R, fmt=PCT, border=True)
r += 2
hdr(ws, r, ["KPI", "Month 3", "Month 6", "Month 12", "", "", "", ""]); r += 1
for k_, a, b, c_ in M.MARKETING_KPI:
    cell(ws, f"A{r}", k_, F(10), L, border=True)
    for col, v in zip("BCD", (a, b, c_)): cell(ws, f"{col}{r}", v, F(10), C, border=True)
    r += 1
widths(ws, {"A": 70, **{c: 15 for c in "BCDEFGHIJKL"}})

# ============================================================ 18. DASHBOARD
ws = wb.create_sheet("Dashboard")
title(ws, "Dashboard — Investment Committee", "Headline numbers with the investment. USD at FX 65.")
kpis = [
    ("5-year revenue (Egypt)", f"${sum(PA['group_revenue'])/1e6:,.1f}M"),
    ("5-year net profit after tax", f"${sum(PA['group_np'])/1e6:,.1f}M"),
    ("Founders already invested", f"${M.FOUNDERS_INVESTED/1e3:,.0f}K"),
    ("Funding need (lowest cash)", f"${M.NEED_A_RAW/1e3:,.0f}K in {M.month_label(M.NEED_A_MONTH-1)}"),
    ("Investment (Dec 2026)", f"${M.BUDGET_A/1e3:,.0f}K → {M.SHARE_REC*100:.0f}%"),
    ("Investor return", f"{M.RET_A['rec']['irr']*100:.0f}% IRR · {M.RET_A['rec']['moic']:.1f}×"),
    ("OjOMoney (services for shares)", f"{M.OJO_MODEL*100:.0f}% in cap table · formula {M.SH['rec']['ojo_raw']*100:.0f}%"),
    ("Market check (batteries)", f"{M.MARKET_RANGE} market"),
]
r = 4
for i, (label, val) in enumerate(kpis):
    c0, c1 = ("A", "D") if i % 2 == 0 else ("E", "H"); row = r + (i // 2) * 3
    ws.merge_cells(f"{c0}{row}:{c1}{row}"); cell(ws, f"{c0}{row}", label, F(9, True, MUTED), L, fillc=BAND)
    ws.merge_cells(f"{c0}{row+1}:{c1}{row+1}"); cell(ws, f"{c0}{row+1}", val, F(15, True, NAVY), L, fillc=BAND)
    ws.row_dimensions[row+1].height = 28
widths(ws, {c: 13 for c in "ABCDEFGH"})

if AR:
    from rtl_xlsx import make_rtl
    make_rtl(wb, tr)
wb.save("../NORCO_Vestwoods_Investor_Model_AR.xlsx" if AR else "../NORCO_Vestwoods_Investor_Model.xlsx")
print("xlsx written:", len(wb.sheetnames), "sheets")
