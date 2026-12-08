# -*- coding: utf-8 -*-
"""
Build NORCO_Vestwoods_Investor_Model.xlsx from model.py (v12, v11 economics).
Formula-driven where it adds value (totals, % of revenue). Investor-facing, USD.
"""
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
import model as M

NAVY = "0F2942"; GOLD = "C8892A"; TEAL = "0F6E6A"; INK = "1A1A19"
BAND = "F5F3EE"; GREEN = "E7F1EC"; WHITE = "FFFFFF"; MUTED = "5C5B57"

wb = openpyxl.Workbook()

def F(sz=10, b=False, color=INK, italic=False):
    return Font(name="Calibri", size=sz, bold=b, color=color, italic=italic)
def fill(hex_):
    return PatternFill("solid", fgColor=hex_)
thin = Side(style="thin", color="D9D7CF")
BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
L = Alignment(horizontal="left", vertical="center", wrap_text=True)
R = Alignment(horizontal="right", vertical="center")
C = Alignment(horizontal="center", vertical="center", wrap_text=True)

USD = '#,##0;(#,##0)'
USD0 = '$#,##0'
PCT = '0.0%'
PCT0 = '0%'
MULT = '0.00"x"'
COLS5 = "BCDEF"

def cell(ws, ref, val, font=None, align=None, fmt=None, fillc=None, border=False):
    c = ws[ref]; c.value = val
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

# ============================================================ 1. README
ws = wb.active; ws.title = "ReadMe"
title(ws, "NORCO — Vestwoods (Haier Energy) Investor Model",
      "5-year plan built on the founder's v11 pricing & cost model (01/12/2026) · FX 65 EGP/USD · USD unless noted")
info = [
    ("Company", "NORCO General Trading L.L.C. (UAE, Meydan Free Zone) + NORCO Egypt"),
    ("Product", "Vestwoods / Haier Energy lithium battery energy-storage systems"),
    ("Channels", "Cash clients, multi-branch (65% of units) · Wholesale (10%) · NORCO retail, installed (25%)"),
    ("Status", f"First order placed & paid — PO NORCO-IC-2026-001, ~USD {M.FIRST_ORDER_USD:,}"),
]
r = 4
for a, b in info:
    cell(ws, f"A{r}", a, F(10, True, NAVY), L)
    ws.merge_cells(f"B{r}:H{r}"); cell(ws, f"B{r}", b, F(10), L); r += 1
r += 1; cell(ws, f"A{r}", "Sheet guide", F(11, True, GOLD), L); r += 1
guide = [
    ("Key Assumptions", "All v11 inputs: FX, duty, VAT, UAE markup, channel margins, tax"),
    ("Price List", "Vestwoods EGP price list (incl. 14% VAT), three channels"),
    ("Unit Economics", "Per-order build (1,116 units) — ties 1:1 to the v11 Annual Plan"),
    ("5-Year P&L", "Egypt + UAE + group, after Egypt corporate tax 22.5%"),
    ("Working Capital", "Month-by-month cash, funding need (base and slow-sales), the USD 1.0M raise"),
    ("Investor A - Equity", "Permanent ownership: valuation, tickets, IRR / MOIC"),
    ("Investor B - Trade Finance", "Rashed Al Yafi style: 10% at 6 months / 20% at 12 months"),
    ("Ownership", "Partner profit-shares (OjOMoney 15%) and the cap table"),
    ("Dashboard", "Headline numbers for the investment committee"),
]
for a, b in guide:
    cell(ws, f"A{r}", a, F(10, True, TEAL), L)
    ws.merge_cells(f"B{r}:H{r}"); cell(ws, f"B{r}", b, F(10), L); r += 1
r += 1; cell(ws, f"A{r}", "Diligence notes", F(11, True, GOLD), L); r += 1
notes = [
    "Egypt corporate income tax (22.5%) is applied here; the v11 sheet quotes Egypt profit before this tax.",
    "The 10% investor allowance is inside the UAE price on every order; the investor is paid 20%/yr only on the USD 1.0M actually used, and the rest stays with NOR CO UAE.",
    "Funding need comes from a month-by-month cash model: sales money is reused for the next order, and the first order is already paid.",
    "5th Settlement showroom and warehouse rents are placeholders in v11; Egypt overhead is lean and should be re-checked.",
    "Orders build from 1 container (Year 1) to 3 a month-pair (Year 2) and grow; revenue is counted when units sell (over months 2-5 after ordering).",
    "Valuation and equity split are illustrative, for discussion, and subject to the final shareholders' agreement.",
]
for n in notes:
    ws.merge_cells(f"A{r}:H{r}"); cell(ws, f"A{r}", "•  " + n, F(9, False, MUTED), L)
    ws.row_dimensions[r].height = 26; r += 1
widths(ws, {"A": 26, **{c: 14 for c in "BCDEFGH"}})

# ============================================================ 2. KEY ASSUMPTIONS
ws = wb.create_sheet("Key Assumptions")
title(ws, "Key Assumptions (v11)", "Founder inputs from the v11 pricing & cost model, plus the tax assumptions added for this plan.")
hdr(ws, 4, ["Parameter", "Value", "Basis / note"])
ws.merge_cells("C4:H4")
A = [
    ("Exchange rate (EGP per USD)", M.FX, "Planning rate with FX buffer (banks ~53.7-53.9, Nov 2026)", '0.00'),
    ("Orders per year (run-rate)", M.ORDERS_PER_YEAR_SS, "One order every 2 months", "0"),
    ("Units per order", M.UNITS_PER_ORDER, "3 containers x 372 units, same mix", "#,##0"),
    ("FOB value per order (USD)", 756591, "Sum of qty x Vestwoods unit price", USD),
    ("Sea freight + insurance / order (USD)", 27900, "3 x USD 9,300 per container", USD),
    ("Landed value per order (USD)", round(M.LANDED_PER_ORDER), "Incl. UAE markup, 10% investor allowance, UAE costs", USD),
    ("  of which cash leaving the group", M.CASH_OUT_PER_ORDER, "Vestwoods + freight 784,491; Egypt duty & import costs 178,231", USD),
    ("Months to sell each container", M.SELL_MONTHS, "Sold over months 2-5 after ordering (v11: 100% within 6 months)", "0"),
    ("Wholesale payment delay (months)", M.WHOLESALE_LAG, "Post-dated cheques, last within 60 days", "0"),
    ("Outside money raised (USD)", M.RAISE, "750,000 at signing + 250,000 at month 6", USD),
    ("NOR CO UAE markup (% of CIF)", M.UAE_MARKUP, "Earned by the UAE entity", PCT0),
    ("Working-capital return (per 6 months)", M.UAE_INVESTOR_RETURN, "Inside the UAE price to Egypt", PCT0),
    ("UAE running costs (% of CIF)", 0.025, "Haier Energy's share of UAE overhead", PCT),
    ("UAE VAT on supply to Egypt", 0.05, "Not reclaimable in Egypt; a cost", PCT0),
    ("Customs duty (% of customs value)", 0.0877, "HS 8507 / 8504", PCT),
    ("Advance income tax (% of customs value)", 0.01, "Per founder", PCT0),
    ("Import company commission", 0.025, "Importer of record", PCT),
    ("Egypt VAT", 0.14, "Input VAT recoverable (cash-flow only)", PCT0),
    ("Installation per installed unit (EGP)", 12500, "Included in all three channel prices (flagged SKUs)", "#,##0"),
    ("Delivery per unit (EGP)", 1500, "All channels", "#,##0"),
    ("After-sales provision (% of net sales)", 0.015, "Parts & warranty handling", PCT),
    ("Cash-client margin", 0.08, "65% of units; cash on receipt", PCT0),
    ("Wholesale margin", 0.12, "10% of units; PDCs <=60 days", PCT0),
    ("Retail premium over higher channel price", 0.35, "25% of units; NORCO showrooms", PCT0),
    ("Egypt corporate income tax", M.TAX_EGYPT, "Added in this plan (not in v11)", PCT),
    ("UAE corporate tax", M.TAX_UAE, "Conservative; Meydan FZ qualifying income may be 0%", PCT0),
]
r = 5
for name, val, note, fmt in A:
    cell(ws, f"A{r}", name, F(10), L, border=True)
    cell(ws, f"B{r}", val, F(10, True, "1F4E9E"), R, fmt=fmt, border=True)
    ws.merge_cells(f"C{r}:H{r}"); cell(ws, f"C{r}", note, F(9, False, MUTED), L, border=True)
    r += 1
widths(ws, {"A": 36, "B": 13, **{c: 12 for c in "CDEFGH"}})

# ============================================================ 3. PRICE LIST
ws = wb.create_sheet("Price List")
title(ws, "Vestwoods Price List — Egypt (EGP, incl. 14% VAT)",
      "SKUs in the current order. Cash = cash on receipt · Wholesale = PDCs <=60 days · Retail = NORCO showrooms, installed.")
hdr(ws, 4, ["Code", "Product", "Spec", "Cash clients", "Wholesale", "Retail", "Installed", "USD retail"])
r = 5
for code, prod, spec, cash, whole, retail, inst, ino in M.PRICE_LIST:
    cell(ws, f"A{r}", code, F(9), L, border=True)
    cell(ws, f"B{r}", prod, F(9, True), L, border=True)
    cell(ws, f"C{r}", spec, F(9), L, border=True)
    cell(ws, f"D{r}", cash, F(9), R, fmt="#,##0", border=True, fillc=BAND)
    cell(ws, f"E{r}", whole, F(9), R, fmt="#,##0", border=True)
    cell(ws, f"F{r}", retail, F(9), R, fmt="#,##0", border=True, fillc=GREEN)
    cell(ws, f"G{r}", inst, F(9), C, border=True)
    cell(ws, f"H{r}", f"=F{r}/{M.FX}", F(9), R, fmt=USD0, border=True)
    r += 1
ws.merge_cells(f"A{r+1}:H{r+1}")
cell(ws, f"A{r+1}", "FX 1 USD = 65.00 EGP. The full 35-SKU list (incl. C&I systems up to 261 kWh) is in the founder's pricing workbook.",
     F(9, False, MUTED, True), L)
widths(ws, {"A": 11, "B": 17, "C": 20, "D": 13, "E": 13, "F": 13, "G": 10, "H": 12})

# ============================================================ 4. UNIT ECONOMICS
ws = wb.create_sheet("Unit Economics")
title(ws, "Per-Order Economics (1,116 units, 2-month cycle)", "Ties 1:1 to the v11 Annual Plan. USD at FX 65.")
hdr(ws, 4, ["Line", "Per order (USD)", "Per unit (USD)", "% of net revenue"])
O = M.ORD; unit = O["units"]
lines = [
    ("Revenue — cash clients (65% of units)", O["rev_cash"], 0),
    ("Revenue — wholesale (10%)", O["rev_wholesale"], 0),
    ("Revenue — retail, installed (25%)", O["rev_retail"], 0),
    ("NET REVENUE (ex-VAT)", O["net_revenue"], 1),
    ("Landed cost of goods (incl. UAE markup, 10% WC return, duty)", -O["landed_cogs"], 0),
    ("Installation", -O["installation"], 0),
    ("Delivery", -O["delivery"], 0),
    ("After-sales provision (1.5%)", -O["aftersales"], 0),
    ("GROSS CONTRIBUTION", O["gross_contrib"], 1),
    ("Egypt opex (2 months)", -O["egypt_opex_2mo"], 0),
    ("EGYPT PROFIT BEFORE TAX", O["egypt_np_pretax"], 1),
    ("NOR CO UAE markup earned (15%)", O["uae_markup"], 0),
    ("GROUP PROFIT BEFORE TAX", O["group_pretax"], 2),
]
r = 5; rev_row = None
for name, val, lvl in lines:
    if name.startswith("NET REVENUE"): rev_row = r
    fillc = NAVY if lvl == 2 else (BAND if lvl == 1 else None)
    fcol = WHITE if lvl == 2 else (NAVY if lvl == 1 else INK)
    cell(ws, f"A{r}", name, F(10, lvl > 0, fcol), L, border=True, fillc=fillc)
    cell(ws, f"B{r}", round(val, 2), F(10, lvl > 0, fcol), R, fmt=USD, border=True, fillc=fillc)
    cell(ws, f"C{r}", f"=B{r}/{unit}", F(10, lvl > 0, fcol), R, fmt=USD, border=True, fillc=fillc)
    cell(ws, f"D{r}", f"=B{r}/$B${rev_row or 8}", F(10, lvl > 0, fcol), R, fmt=PCT, border=True, fillc=fillc)
    r += 1
widths(ws, {"A": 52, "B": 17, "C": 16, "D": 16})

# ============================================================ 5. 5-YEAR P&L
ws = wb.create_sheet("5-Year P&L")
title(ws, "5-Year P&L — Egypt + UAE (Haier Energy line)",
      "USD. Revenue counted when units sell. Containers ordered 12 -> 18 -> 21 -> 24 -> 27 a year; per-container economics from v11. Subtotals are live formulas.")
hdr(ws, 4, ["USD", *YRS, "5-yr total"])

ROW = {}
def put(r, key, label, vals=None, formula=None, fmt=USD, lvl=0, total=True):
    ROW[key] = r
    fillc = NAVY if lvl == 2 else (BAND if lvl == 1 else None)
    fcol = WHITE if lvl == 2 else (NAVY if lvl == 1 else INK)
    cell(ws, f"A{r}", label, F(10, lvl > 0, fcol), L, border=True, fillc=fillc)
    for i, col in enumerate(COLS5):
        v = formula(col) if formula else (round(vals[i]) if fmt != PCT else vals[i])
        cell(ws, f"{col}{r}", v, F(10, lvl > 0, fcol), R, fmt=fmt, border=True, fillc=fillc)
    g = f"=SUM(B{r}:F{r})" if total else None
    cell(ws, f"G{r}", g, F(10, lvl > 0, fcol), R, fmt=fmt, border=True, fillc=fillc)

r = 5
put(r, "cord", "Containers ordered", M.CONT_ORDERED, fmt="0"); r += 1
put(r, "csold", "Containers sold", M.CONT_SOLD, fmt="0.0"); r += 1
put(r, "units", "Units sold", M.UNITS, fmt="#,##0"); r += 1
put(r, "rc", "  Revenue — cash clients", M.REV_CASH); r += 1
put(r, "rw", "  Revenue — wholesale", M.REV_WHOLESALE); r += 1
put(r, "rr", "  Revenue — retail installed", M.REV_RETAIL); r += 1
put(r, "rev", "Net revenue (ex-VAT)", formula=lambda c: f"=SUM({c}{ROW['rc']}:{c}{ROW['rr']})", lvl=1); r += 1
put(r, "cogs", "Landed cost of goods", [-x for x in M.COGS]); r += 1
put(r, "inst", "Installation", [-x for x in M.INSTALL]); r += 1
put(r, "dlv", "Delivery", [-x for x in M.DELIVERY]); r += 1
put(r, "afs", "After-sales provision", [-x for x in M.AFTERSALES]); r += 1
put(r, "gc", "Gross contribution", formula=lambda c: f"={c}{ROW['rev']}+SUM({c}{ROW['cogs']}:{c}{ROW['afs']})", lvl=1); r += 1
put(r, "gcm", "Gross contribution margin", formula=lambda c: f"={c}{ROW['gc']}/{c}{ROW['rev']}", fmt=PCT, total=False); r += 1
put(r, "opex", "Egypt opex (staff, showrooms, warehouse)", [-x for x in M.EGYPT_OPEX]); r += 1
put(r, "ebt", "Egypt profit before tax", formula=lambda c: f"={c}{ROW['gc']}+{c}{ROW['opex']}", lvl=1); r += 1
put(r, "tax", "Egypt corporate tax (22.5%)", formula=lambda c: f"=-ROUND({c}{ROW['ebt']}*{M.TAX_EGYPT},0)"); r += 1
put(r, "np", "EGYPT NET PROFIT (after tax)", formula=lambda c: f"={c}{ROW['ebt']}+{c}{ROW['tax']}", lvl=2); r += 1
put(r, "npm", "Egypt net margin", formula=lambda c: f"={c}{ROW['np']}/{c}{ROW['rev']}", fmt=PCT, total=False); r += 1
r += 1
cell(ws, f"A{r}", "NOR CO UAE — Haier Energy line", F(10, True, GOLD), L); r += 1
put(r, "um", "UAE markup earned (15%)", M.UAE_MARKUP_EARNED); r += 1
put(r, "ia", "10% investor allowance collected in price", M.UAE_INV_ALLOW); r += 1
put(r, "fc", "Paid to trade-finance investor (20%/yr on USD 1.0M)", [-x for x in M.FIN_COST]); r += 1
put(r, "ut", "UAE corporate tax (9%)", formula=lambda c: f"=-ROUND(MAX({c}{ROW['um']}+{c}{ROW['ia']}+{c}{ROW['fc']},0)*{M.TAX_UAE},0)"); r += 1
put(r, "unp", "UAE net profit (after tax)", formula=lambda c: f"={c}{ROW['um']}+{c}{ROW['ia']}+{c}{ROW['fc']}+{c}{ROW['ut']}", lvl=1); r += 1
cell(ws, f"A{r}", "UAE running costs for this line (2.5% of CIF) are recovered in the price and net to zero.", F(9, False, MUTED, True), L); r += 1
r += 1
put(r, "gnp", "GROUP NET PROFIT (after tax)", formula=lambda c: f"={c}{ROW['np']}+{c}{ROW['unp']}", lvl=2); r += 1
widths(ws, {"A": 40, **{c: 14 for c in "BCDEFG"}})
ws.freeze_panes = "B5"

# ============================================================ 6. WORKING CAPITAL
ws = wb.create_sheet("Working Capital")
title(ws, "Funding Need & Cash — month by month",
      "Only cash leaving the group counts (Vestwoods, freight, Egypt duty & import costs). Sales money is reused for the next order.")
hdr(ws, 4, ["Funding need", "USD", "Note"]); ws.merge_cells("C4:H4")
rows_ = [
    ("Base case — lowest cash with no outside money", M.FUNDING_NEED_BASE, f"Month {M.FUNDING_NEED_MONTH+1}; each container sells over 4 months"),
    ("Slow case — lowest cash with no outside money", M.FUNDING_NEED_STRESS, "6 months to sell, wholesale pays at 90 days, smaller Year-1 orders"),
    ("Outside money raised", M.RAISE, "USD 750,000 at signing + USD 250,000 at month 6"),
    ("Lowest cash after the raise (base case)", M.CASH_LOW, f"Month {M.CASH_LOW_MONTH}; after paying the investor 10% every 6 months"),
    ("Previous plan's figure (for comparison)", 3550081, "3 full orders at landed value, no reuse of sales money — overstated"),
]
r = 5
for a, v, n in rows_:
    cell(ws, f"A{r}", a, F(10, a.startswith("Outside")), L, border=True, fillc=BAND if a.startswith("Outside") else None)
    cell(ws, f"B{r}", v, F(10, True, NAVY), R, fmt=USD, border=True)
    ws.merge_cells(f"C{r}:H{r}"); cell(ws, f"C{r}", n, F(9, False, MUTED), L, border=True)
    r += 1
r += 1
hdr(ws, r, ["USD", *YRS, ""]); r += 1
def wc(r, label, vals, fmt=USD):
    cell(ws, f"A{r}", label, F(10), L, border=True)
    for i, col in enumerate(COLS5):
        cell(ws, f"{col}{r}", vals[i], F(10), R, fmt=fmt, border=True)
wc(r, "Containers ordered", M.CONT_ORDERED, "0"); r += 1
wc(r, "Cash paid for goods & import", [-round(c * (M.CIF_PC + M.IMPORT_PC)) for c in M.CONT_ORDERED]); r += 1
wc(r, "Paid to investor (20%/yr)", [-x for x in M.FIN_COST]); r += 1
wc(r, "Profit paid out to owners (prior year)", [0] + [-M.DIVIDENDS_PAID[i] for i in range(4)]); r += 1
wc(r, "Cash at year end", M.CASH_YEAR_END); r += 1
r += 1
cell(ws, f"A{r}", "Month-by-month group cash, first 24 months (with the raise, after taxes and payouts)", F(11, True, NAVY), L); r += 1
hdr(ws, r, ["Month", "Cash (USD)", "Month", "Cash (USD)", "Month", "Cash (USD)", "", ""]); r += 1
for i in range(8):
    for j in range(3):
        mth = i + 8 * j
        cell(ws, f"{get_column_letter(1 + 2*j)}{r}", mth + 1, F(10), C, border=True)
        cell(ws, f"{get_column_letter(2 + 2*j)}{r}", round(M.CASH_M[mth]), F(10), R, fmt=USD, border=True)
    r += 1
widths(ws, {"A": 44, **{c: 13 for c in "BCDEFGH"}})

# ============================================================ 7. INVESTOR A — EQUITY
ws = wb.create_sheet("Investor A - Equity")
title(ws, "Investor Option A — Equity",
      "A permanent ownership share of NORCO Egypt: a share of every year's net profit plus a Year-5 exit.")
cell(ws, "A4", "Illustrative post-money valuation", F(10, True, NAVY), L)
cell(ws, "B4", M.VALUATION_POST, F(12, True, GOLD), R, fmt=USD0)
ws.merge_cells("C4:H4")
cell(ws, "C4", "~5x NORCO Egypt's Year-2 net profit after tax. Equity % = ticket / valuation.", F(9, False, MUTED), L)
hdr(ws, 6, ["Ticket (USD)", "Equity %", "5-yr profit share", "Exit value (5x Yr-5)", "Total back", "5-yr IRR", "MOIC", ""])
r = 7
for amt in M.EQUITY_TICKETS:
    res = M.equity_return(amt)
    cell(ws, f"A{r}", amt, F(10, True), R, fmt=USD0, border=True, fillc=BAND)
    cell(ws, f"B{r}", f"=A{r}/$B$4", F(10), R, fmt=PCT, border=True)
    cell(ws, f"C{r}", round(sum(res["div"])), F(10), R, fmt=USD, border=True)
    cell(ws, f"D{r}", round(res["terminal"]), F(10), R, fmt=USD, border=True)
    cell(ws, f"E{r}", f"=C{r}+D{r}", F(10), R, fmt=USD, border=True)
    cell(ws, f"F{r}", res["irr"], F(10, True, TEAL), R, fmt=PCT, border=True)
    cell(ws, f"G{r}", f"=E{r}/A{r}", F(10, True, TEAL), R, fmt=MULT, border=True)
    r += 1
r += 1
cell(ws, f"A{r}", "Cash flows — USD 1.0M ticket", F(10, True, NAVY), L); r += 1
hdr(ws, r, ["", "Year 0", *YRS[:5], ""]); r += 1
res = M.equity_return(M.RAISE)
cell(ws, f"A{r}", "Investor cash flow", F(10), L, border=True)
for i, v in enumerate(res["cf"]):
    cell(ws, f"{get_column_letter(2+i)}{r}", v, F(10), R, fmt=USD, border=True)
cf_row = r; r += 1
cell(ws, f"A{r}", "IRR (live formula)", F(10, True, NAVY), L, border=True)
cell(ws, f"B{r}", f"=IRR(B{cf_row}:G{cf_row})", F(10, True, TEAL), R, fmt=PCT, border=True)
r += 2
cell(ws, f"A{r}", "Valuation sensitivity", F(10, True, NAVY), L); r += 1
hdr(ws, r, ["Entry multiple", "Post-money", "% for USD 1.0M", "", "", "", "", ""]); r += 1
for mult in M.VAL_MULTIPLES:
    val = round(mult * M.GROUP_NP_SS, -5)
    cell(ws, f"A{r}", f"{mult}x run-rate profit", F(10), L, border=True)
    cell(ws, f"B{r}", val, F(10), R, fmt=USD0, border=True)
    cell(ws, f"C{r}", f"={M.RAISE}/B{r}", F(10), R, fmt=PCT, border=True)
    r += 1
r += 1
ws.merge_cells(f"A{r}:H{r}")
cell(ws, f"A{r}", "Illustrative, for discussion. Dividends assume 100% payout of Egypt net profit each year; exit assumes a "
     "trade sale or recapitalisation at 5x Year-5 after-tax profit. Subject to the shareholders' agreement.",
     F(9, False, MUTED, True), L); ws.row_dimensions[r].height = 30
widths(ws, {"A": 24, **{c: 15 for c in "BCDEFGH"}})

# ============================================================ 8. INVESTOR B — TRADE FINANCE
ws = wb.create_sheet("Investor B - Trade Finance")
title(ws, "Investor Option B — Trade Finance / Profit-Share (Rashed Al Yafi model)",
      "Fund the import orders. Earn 10% on capital at 6 months, or 20% at 12 months. Capital returned each cycle.")
cell(ws, "A4", "Return at 6 months", F(10, True, NAVY), L); cell(ws, "B4", M.TF_RATE_6MO, F(12, True, GOLD), R, fmt=PCT0)
cell(ws, "A5", "Return at 12 months", F(10, True, NAVY), L); cell(ws, "B5", M.TF_RATE_12MO, F(12, True, GOLD), R, fmt=PCT0)
hdr(ws, 7, ["Capital (USD)", "Profit at 6 months", "Repaid at 6 months", "Profit at 12 months", "Repaid at 12 months", "Funds", "", ""])
ws.merge_cells("F7:H7")
r = 8
what = {250000: "Part of tranche 1", 500000: "Two-thirds of tranche 1", 750000: "Tranche 1 (at signing)",
        1000000: "The full raise (both tranches)"}
for amt in M.TF_TICKETS:
    cell(ws, f"A{r}", amt, F(10, True), R, fmt=USD0, border=True, fillc=BAND)
    cell(ws, f"B{r}", f"=A{r}*$B$4", F(10, True, TEAL), R, fmt=USD, border=True)
    cell(ws, f"C{r}", f"=A{r}+B{r}", F(10), R, fmt=USD, border=True)
    cell(ws, f"D{r}", f"=A{r}*$B$5", F(10, True, TEAL), R, fmt=USD, border=True)
    cell(ws, f"E{r}", f"=A{r}+D{r}", F(10), R, fmt=USD, border=True)
    ws.merge_cells(f"F{r}:H{r}"); cell(ws, f"F{r}", what[amt], F(9, False, MUTED), L, border=True)
    r += 1
r += 1
cell(ws, f"A{r}", "Why it is low-risk", F(11, True, NAVY), L); r += 1
for p in [
    "Capital is tied 1:1 to a specific purchase order from Vestwoods (Haier Energy) — not general working capital.",
    "The 10% return is already priced into the goods (inside the UAE price to Egypt): it is a cost of the deal, not a hoped-for margin.",
    "Self-liquidating: capital + return repaid at month 6 from channel receipts; cash clients (65% of units) pay on receipt.",
    "Secured against the goods in transit, the stock and the cash-client receivables.",
    "No equity, no dilution, no board seat needed — a clean, repeatable line the investor can roll or exit each cycle.",
    "Same structure already used with Mr. Rashed Al Yafi.",
]:
    ws.merge_cells(f"A{r}:H{r}"); cell(ws, f"A{r}", "•  " + p, F(9), L); ws.row_dimensions[r].height = 22; r += 1
widths(ws, {"A": 18, **{c: 16 for c in "BCDEFGH"}})

# ============================================================ 9. OWNERSHIP
ws = wb.create_sheet("Ownership")
title(ws, "Ownership & Partner Shares — NORCO Egypt (Haier Energy)",
      "OjOMoney revised to 15% (runs all sales). Shares apply to Egypt net profit after tax.")
hdr(ws, 4, ["Holder", "Share", *[f"{y}" for y in YRS], "5-yr total"])
r = 5; first = r
for name, share in M.PARTNERS:
    cell(ws, f"A{r}", name, F(10, share >= 0.5), L, border=True)
    cell(ws, f"B{r}", share, F(10, True, NAVY), R, fmt=PCT0, border=True, fillc=BAND)
    for i, col in enumerate("CDEFG"):
        cell(ws, f"{col}{r}", f"=$B{r}*{round(M.EGYPT_NP[i])}", F(10), R, fmt=USD, border=True)
    cell(ws, f"H{r}", f"=SUM(C{r}:G{r})", F(10, True), R, fmt=USD, border=True)
    r += 1
cell(ws, f"A{r}", "Total — Egypt net profit", F(10, True, NAVY), L, border=True, fillc=BAND)
cell(ws, f"B{r}", f"=SUM(B{first}:B{r-1})", F(10, True, NAVY), R, fmt=PCT0, border=True, fillc=BAND)
for col in "CDEFGH":
    cell(ws, f"{col}{r}", f"=SUM({col}{first}:{col}{r-1})", F(10, True, NAVY), R, fmt=USD, border=True, fillc=BAND)
r += 2
cell(ws, f"A{r}", "Illustrative cap table after an Option A equity investment (USD 1.0M)", F(10, True, NAVY), L); r += 1
hdr(ws, r, ["Holder", "Before", "After", "", "", "", "", ""]); r += 1
pct_new = M.RAISE / M.VALUATION_POST
for name, share in M.PARTNERS:
    cell(ws, f"A{r}", name, F(10), L, border=True)
    cell(ws, f"B{r}", share, F(10), R, fmt=PCT, border=True)
    cell(ws, f"C{r}", share * (1 - pct_new), F(10), R, fmt=PCT, border=True)
    r += 1
cell(ws, f"A{r}", "New equity investor", F(10, True, TEAL), L, border=True)
cell(ws, f"B{r}", 0, F(10), R, fmt=PCT, border=True)
cell(ws, f"C{r}", pct_new, F(10, True, TEAL), R, fmt=PCT, border=True); r += 2
ws.merge_cells(f"A{r}:H{r}")
cell(ws, f"A{r}", "Option A dilutes existing holders pro-rata; Option B (trade finance) takes no equity. NOR CO UAE earns "
     "the separate 15% import markup. Illustrative, subject to the shareholders' agreement.", F(9, False, MUTED, True), L)
ws.row_dimensions[r].height = 28
widths(ws, {"A": 40, "B": 10, **{c: 13 for c in "CDEFGH"}})

# ============================================================ 10. DASHBOARD
ws = wb.create_sheet("Dashboard")
title(ws, "Dashboard — Investment Committee", "Headline numbers. USD at FX 65. Detail in the other sheets.")
eq = M.equity_return(M.RAISE)
kpis = [
    ("5-year net revenue", f"${M.REV_5YR/1e6:,.1f}M"),
    ("Run-rate revenue (Year 2)", f"${M.REV[1]/1e6:,.1f}M"),
    ("Gross contribution margin", f"{M.GROSS_CONTRIB[1]/M.REV[1]*100:,.1f}%"),
    ("Egypt net margin (after tax)", f"{M.EGYPT_NET_MARGIN[1]*100:,.1f}%"),
    ("5-year group net profit", f"${M.GROUP_5YR/1e6:,.1f}M"),
    ("Outside money needed", f"${M.RAISE/1e6:,.2f}M (0.75 + 0.25)"),
    ("Option B — trade finance", "10% / 6 months · 20% / year"),
    ("Option A — equity (illustrative)", f"{eq['irr']*100:,.0f}% IRR · {eq['moic']:.1f}x"),
]
r = 4
for i, (label, val) in enumerate(kpis):
    c0, c1 = ("A", "D") if i % 2 == 0 else ("E", "H")
    row = r + (i // 2) * 3
    ws.merge_cells(f"{c0}{row}:{c1}{row}"); cell(ws, f"{c0}{row}", label, F(9, True, MUTED), L, fillc=BAND)
    ws.merge_cells(f"{c0}{row+1}:{c1}{row+1}"); cell(ws, f"{c0}{row+1}", val, F(16, True, NAVY), L, fillc=BAND)
    ws.row_dimensions[row+1].height = 28
widths(ws, {c: 13 for c in "ABCDEFGH"})

wb.save("../NORCO_Vestwoods_Investor_Model.xlsx")
print("xlsx written:", wb.sheetnames)
