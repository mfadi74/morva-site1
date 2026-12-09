# -*- coding: utf-8 -*-
"""
Build NORCO_Vestwoods_Investor_Model.xlsx (v9) from model.py.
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
YL = M.YEAR_LABELS
PA, PB, FA = M.PA, M.PB, M.SIM_A["f"]

def note_rows(ws, r, notes, width="H"):
    for n in notes:
        ws.merge_cells(f"A{r}:{width}{r}"); cell(ws, f"A{r}", "•  " + n, F(9, False, MUTED), L)
        ws.row_dimensions[r].height = 28; r += 1
    return r

def yrsum(cat, y, f=FA):
    return sum(f[cat][y * 12:(y + 1) * 12])

# ============================================================ 1. README
ws = wb.active; ws.title = "ReadMe"
title(ws, "NORCO — Haier Energy / Vestwoods Investor Model (v9)",
      "5-year plan, February 2027 – January 2032 (plan years run Feb–Jan) · USD at FX 65 EGP/USD · single source: build/model.py")
r = 4
for a, b in [
    ("Built on", "Founder's v11 pricing & cost model (01/12/2026) — prices, landed cost, channels, running costs"),
    ("Restored from V4", "Pre-operation investment, export markets & terms, supplier credit from Month 13, monthly & 5-year cash flow, staff plan, SWOT, sensitivity"),
    ("New in v9", "Founders' invested capital (pre-op + first shipment at UAE price + customs & handling), monthly running costs (Operating Costs sheet), market price study, marketing plan, after-sales unit, Scenarios A & B"),
    ("Scenario A", f"Full budget USD {M.BUDGET_A:,} for an equity share in the Haier Energy project (Egypt + Sudan + Algeria + Libya + after-sales)"),
    ("Scenario B", f"Order finance USD {M.FACILITY_B:,}: 10% every 6 months (20% a year) on the cost of orders; capital returned month {M.REPAY_B}"),
]:
    cell(ws, f"A{r}", a, F(10, True, NAVY), L); ws.merge_cells(f"B{r}:H{r}"); cell(ws, f"B{r}", b, F(10), L)
    ws.row_dimensions[r].height = 30; r += 1
r += 1; cell(ws, f"A{r}", "Points to confirm", F(11, True, GOLD), L); r += 1
r = note_rows(ws, r, [
    "Market check: NORCO's v11 battery and 20 kW inverter prices are about 1.6–2.2× comparable products sold in Egypt (see Market Prices). The plan keeps v11 prices; the Sensitivity sheet shows the effect of lower prices.",
    f"First shipment: USD {M.FIRST_ORDER_CIF:,} CIF Egypt; at the UAE price (+35% incl. UAE operating cost) it is USD {M.FIRST_ORDER_UAE_PRICE:,}. About {M.FIRST_CONT} containers at current costs.",
    "Export container numbers (Sudan 4/5/6/8/10, Algeria 3/4/6/7/8, Libya 0/4/5/6/8) and margins (25/20/25%) come from the founder's earlier plans.",
    "Vestwoods credit (10% at order + 90% at 3 months from Month 13) is expected after a year of prepaid trading; Year 1 is fully prepaid.",
    "After-sales maintenance contracts (EGP 4,000 a year; 20% of cash-client and 10% of retail systems) are assumptions to test with clients.",
    "Valuation and share split are illustrative and need a signed shareholders' agreement. OjOMoney is modelled at 15% (range 12–15%).",
])
widths(ws, {"A": 22, **{c: 14 for c in "BCDEFGH"}})

# ============================================================ 2. KEY ASSUMPTIONS
ws = wb.create_sheet("Key Assumptions")
title(ws, "Key Assumptions", "Blue = founder inputs. Sources: v11 (Dec 2026), Investor Model V4 / Business Plan V4 (Jul 2026), founder instructions.")
hdr(ws, 4, ["Parameter", "Value", "Source / note"]); ws.merge_cells("C4:H4")
A = [
    ("Planning exchange rate (EGP per USD)", M.FX, "v11 — includes a buffer over bank rate (~54)", "0.00"),
    ("Units per container / per order", "372 / 1,116", "v11 — 3 containers an order, same mix", None),
    ("Egypt orders", "Every 3 months", "Founder: 2 containers an order in Year 1, rising to 4 by Year 4", None),
    ("Shipped cost (CIF) per container", round(M.CIF_PC), "v11 Price Build", USD),
    ("Egypt import costs per container", round(M.IMPORT_PC), "Duty 8.77%, advance tax 1%, importer 2.5%, handling, UAE VAT 5%", USD),
    ("Landed cost per order (UAE price + Egypt costs)", round(M.LANDED_PER_ORDER), "v11", USD),
    ("UAE price factor on CIF", M.UAE_PRICE_FACTOR, "× 1.025 (UAE costs) × 1.25 (15% mark-up + 10% investor allowance)", "0.0000"),
    ("Months to sell a container", M.SELL_MONTHS, "Sold over months 2–5 after ordering", "0"),
    ("Supplier terms Year 1", "100% at order", "V4", None),
    ("Supplier terms from Month 13", "10% + 90% at 3 months", "V4 (Vestwoods / Sinosure credit)", None),
    ("Cash clients / wholesale / retail (share of units)", "65% / 10% / 25%", "v11", None),
    ("Wholesale payment", "Within 60 days", "v11 — post-dated cheques", None),
    ("Sudan terms / gross margin", "50% advance + 50% delivery / 25%", "V4", None),
    ("Algeria terms / gross margin", "100% LC before shipment / 20%", "V4", None),
    ("Libya terms / gross margin", "Advance or confirmed LC / 25%", "V4", None),
    ("Egypt corporate tax", M.TAX_EGYPT, "Applied from Year 1", PCT),
    ("UAE corporate tax", M.TAX_UAE, "Conservative; Meydan FZ qualifying income may be 0%", PCT0),
    ("Plan start", "February 2027", "Founder: investment not expected before February; plan years run Feb–Jan", None),
    ("First shipment purchase price (CIF Egypt)", M.FIRST_ORDER_USD, "Founder (PO NORCO-IC-2026-001); +35% = UAE price", USD),
    ("Monthly running costs, Year 1 (EGP)", M.PREMISES_EGP[0], "Showrooms, warehouse, office, utilities, insurance, audit, car, travel — Operating Costs sheet", "#,##0"),
    ("Factory registration in Egypt (GOEIC)", 8000, "Founder: USD 5,000–8,000; top of range used", USD),
    ("Customs & handling, first shipment", M.FIRST_ORDER_CUSTOMS, "Founder", USD),
    ("Maintenance contract price (per system a year)", M.AMC_EGP, "EGP; assumption", "#,##0"),
]
r = 5
for name, val, note, fmt in A:
    cell(ws, f"A{r}", name, F(10), L, border=True)
    cell(ws, f"B{r}", val, F(10, True, "1F4E9E"), R, fmt=fmt, border=True)
    ws.merge_cells(f"C{r}:H{r}"); cell(ws, f"C{r}", note, F(9, False, MUTED), L, border=True); r += 1
widths(ws, {"A": 42, "B": 20, **{c: 12 for c in "CDEFGH"}})

# ============================================================ 3. PRE-OP INVESTMENT & FOUNDERS' CAPITAL
ws = wb.create_sheet("Pre-Op Investment")
title(ws, "Pre-Operation Investment & Founders' Invested Capital",
      "Already spent before launch. This capital counts towards the founders' share in Scenario A.")
hdr(ws, 4, ["Item", "Date", "Original amount", "USD", "Category"])
r = 5; first = r
for d, dt, orig, usd, cat in M.PRE_OP:
    cell(ws, f"A{r}", d, F(10), L, border=True); cell(ws, f"B{r}", dt, F(10), C, border=True)
    cell(ws, f"C{r}", orig, F(10), C, border=True); cell(ws, f"D{r}", usd, F(10), R, fmt=USD, border=True)
    cell(ws, f"E{r}", cat, F(9, False, MUTED), L, border=True); r += 1
cell(ws, f"A{r}", "Subtotal — pre-operation spending", F(10, True, NAVY), L, border=True, fillc=BAND)
cell(ws, f"D{r}", f"=SUM(D{first}:D{r-1})", F(10, True, NAVY), R, fmt=USD, border=True, fillc=BAND); sub = r; r += 1
cell(ws, f"A{r}", f"First shipment at UAE price (USD {M.FIRST_ORDER_CIF:,} CIF + 35%)", F(10), L, border=True)
cell(ws, f"B{r}", "Nov 2026", F(10), C, border=True); cell(ws, f"C{r}", f"USD {M.FIRST_ORDER_CIF:,} CIF", F(10), C, border=True)
cell(ws, f"D{r}", f"=ROUND({M.FIRST_ORDER_CIF}*1.35,0)", F(10), R, fmt=USD, border=True)
cell(ws, f"E{r}", "Stock", F(9, False, MUTED), L, border=True); fo = r; r += 1
cell(ws, f"A{r}", "Customs & handling, first shipment", F(10), L, border=True)
cell(ws, f"D{r}", M.FIRST_ORDER_CUSTOMS, F(10), R, fmt=USD, border=True)
cell(ws, f"E{r}", "Import costs", F(9, False, MUTED), L, border=True); cu = r; r += 1
cell(ws, f"A{r}", "TOTAL FOUNDERS' INVESTED CAPITAL", F(11, True, WHITE), L, border=True, fillc=NAVY)
cell(ws, f"D{r}", f"=D{sub}+D{fo}+D{cu}", F(11, True, WHITE), R, fmt=USD, border=True, fillc=NAVY)
for col in "BCE": cell(ws, f"{col}{r}", None, fillc=NAVY, border=True)
r += 2
cell(ws, f"A{r}", "Readiness summary", F(11, True, GOLD), L); r += 1
for a, b in [
    ("Showroom — 6th October City", "Renovated, furnished, operating; 2-year lease Jun 2026 – Jun 2028 at EGP 10,000/month"),
    ("Legal", "Egypt company registered; import permits; UAE licence (Meydan Free Zone) active"),
    ("First shipment", f"Purchased (USD {M.FIRST_ORDER_CIF:,} CIF Egypt) — stock for the first months of sales"),
    ("Sales partner", "OjOMoney offered to join as partner (12–15%) and run all sales"),
    ("Brand & web", "Logo, stationery and norcotrading.com live"),
]:
    cell(ws, f"A{r}", a, F(10, True), L, border=True); ws.merge_cells(f"B{r}:E{r}")
    cell(ws, f"B{r}", b, F(10), L, border=True); ws.row_dimensions[r].height = 28; r += 1
widths(ws, {"A": 52, "B": 13, "C": 18, "D": 14, "E": 30})

# ============================================================ 4. BUDGET & USE OF FUNDS
ws = wb.create_sheet("Budget & Use of Funds")
title(ws, "Budget Needed for the Work", "Funding need from the month-by-month cash plan (Budget A) and the order-finance need (Budget B).")
hdr(ws, 4, ["Scenario A — full budget", "USD", "Note"]); ws.merge_cells("C4:H4")
r = 5; first = r
for name, v in M.USE_OF_FUNDS:
    cell(ws, f"A{r}", name, F(10), L, border=True); cell(ws, f"B{r}", v, F(10), R, fmt=USD, border=True)
    ws.merge_cells(f"C{r}:H{r}"); cell(ws, f"C{r}", "", F(9), L, border=True); r += 1
cell(ws, f"A{r}", "TOTAL BUDGET — SCENARIO A", F(11, True, WHITE), L, border=True, fillc=NAVY)
cell(ws, f"B{r}", f"=SUM(B{first}:B{r-1})", F(11, True, WHITE), R, fmt=USD, border=True, fillc=NAVY); r += 2
hdr(ws, r, ["How the budget was sized", "USD", "Note"]); ws.merge_cells(f"C{r}:H{r}"); r += 1
for a, v, n in [
    ("Lowest cash with no outside money (full project)", round(M.NEED_A_RAW), f"Month {M.NEED_A_MONTH} ({M.MONTHS_Y1[M.NEED_A_MONTH-1]}); all Year-1 orders prepaid"),
    ("Plus 10% contingency", round(M.NEED_A_RAW * M.CONTINGENCY), "Delays, FX, price changes"),
    ("Plus safety cushion", M.BUFFER_A, "Minimum cash kept in the bank"),
    ("Budget A (rounded up to USD 50,000)", M.BUDGET_A, f"Lowest cash after investing: USD {M.CASH_A_LOW:,.0f}"),
    ("Scenario B: lowest cash, orders only (set-up paid by partners)", round(M.NEED_B_RAW), f"Month {M.NEED_B_MONTH}"),
    ("Order-finance facility B (incl. 10% + USD 100,000 cushion)", M.FACILITY_B, f"Partners fund the set-up: USD {M.SETUP_TOTAL:,}"),
]:
    cell(ws, f"A{r}", a, F(10, a.startswith(("Budget", "Order"))), L, border=True); cell(ws, f"B{r}", v, F(10, a.startswith(("Budget", "Order"))), R, fmt=USD, border=True)
    ws.merge_cells(f"C{r}:H{r}"); cell(ws, f"C{r}", n, F(9, False, MUTED), L, border=True); r += 1
r += 1
hdr(ws, r, ["One-time set-up items (Year 1)", "USD", "Month"]); r += 1; first = r
for name, v, mth in M.SETUP:
    cell(ws, f"A{r}", name, F(10), L, border=True); cell(ws, f"B{r}", v, F(10), R, fmt=USD, border=True)
    cell(ws, f"C{r}", M.MONTHS_Y1[mth], F(10), C, border=True); r += 1
cell(ws, f"A{r}", "Total set-up", F(10, True, NAVY), L, border=True, fillc=BAND)
cell(ws, f"B{r}", f"=SUM(B{first}:B{r-1})", F(10, True, NAVY), R, fmt=USD, border=True, fillc=BAND)
widths(ws, {"A": 62, "B": 14, **{c: 11 for c in "CDEFGH"}})

# ============================================================ 5. PRICE LIST
ws = wb.create_sheet("Price List")
title(ws, "Vestwoods Price List — Egypt (EGP, incl. 14% VAT)", "v11. Installed prices include EGP 12,500 installation and EGP 1,500 delivery.")
hdr(ws, 4, ["Code", "Product", "Spec", "Cash clients", "Wholesale", "Retail", "Installed", "USD cash"])
r = 5
for code, prod, spec, cash, whole, retail, inst, ino in M.PRICE_LIST:
    for col, v, fm in (("A", code, None), ("B", prod, None), ("C", spec, None), ("D", cash, "#,##0"),
                       ("E", whole, "#,##0"), ("F", retail, "#,##0"), ("G", inst, None)):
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
    "NORCO's landed cost for the 5.12 kWh battery (USD 1,122 ≈ EGP 72,900) is already above the market selling price (~EGP 50,000). Lower prices need lower costs: Vestwoods FOB, the UAE price layers on Egypt sales, and the planning exchange rate.",
    "The 6 kW hybrid inverter is priced in line with the market.",
])
widths(ws, {"A": 24, "B": 26, "C": 15, "D": 16, "E": 18, "F": 13, "G": 14, "H": 4})

# ============================================================ 7. UNIT ECONOMICS
ws = wb.create_sheet("Unit Economics")
title(ws, "Per-Order Economics — Egypt (1,116 units, 3 containers)", "Ties 1:1 to the v11 Annual Plan. USD at FX 65.")
hdr(ws, 4, ["Line", "Per order (USD)", "Per unit (USD)", "% of net revenue"])
O = M.ORD; unit = O["units"]
lines = [("Revenue — cash clients (65% of units)", O["rev_cash"], 0), ("Revenue — wholesale (10%)", O["rev_wholesale"], 0),
         ("Revenue — retail, installed (25%)", O["rev_retail"], 0), ("NET REVENUE (ex-VAT)", O["net_revenue"], 1),
         ("Landed cost (UAE price + Egypt import costs)", -O["landed_cogs"], 0), ("Installation", -O["installation"], 0),
         ("Delivery", -O["delivery"], 0), ("After-sales provision (1.5%)", -O["aftersales"], 0),
         ("GROSS CONTRIBUTION", O["gross_contrib"], 1), ("Egypt running costs (2 months, v11)", -O["egypt_opex_2mo"], 0),
         ("EGYPT PROFIT BEFORE TAX", O["egypt_np_pretax"], 1), ("NOR CO UAE mark-up (15%)", O["uae_markup"], 0),
         ("GROUP PROFIT BEFORE TAX", O["group_pretax"], 2)]
r = 5
for name, val, lvl in lines:
    fc = NAVY if lvl == 2 else (BAND if lvl == 1 else None); col = WHITE if lvl == 2 else (NAVY if lvl else INK)
    cell(ws, f"A{r}", name, F(10, lvl > 0, col), L, border=True, fillc=fc)
    cell(ws, f"B{r}", round(val, 2), F(10, lvl > 0, col), R, fmt=USD, border=True, fillc=fc)
    cell(ws, f"C{r}", f"=B{r}/{unit}", F(10, lvl > 0, col), R, fmt=USD, border=True, fillc=fc)
    cell(ws, f"D{r}", f"=B{r}/$B$8", F(10, lvl > 0, col), R, fmt=PCT, border=True, fillc=fc); r += 1
r += 1
cell(ws, f"A{r}", "Cash that leaves NORCO per order", F(10, True, NAVY), L); r += 1
for a, v in [("Vestwoods + freight (CIF)", 784491), ("Egypt import costs", 178231), ("Total cash out", M.CASH_OUT_PER_ORDER),
             ("Moves between NORCO companies (mark-up, investor allowance, UAE costs)", round(M.LANDED_PER_ORDER - M.CASH_OUT_PER_ORDER))]:
    cell(ws, f"A{r}", a, F(10), L, border=True); cell(ws, f"B{r}", v, F(10), R, fmt=USD, border=True); r += 1
widths(ws, {"A": 60, "B": 17, "C": 16, "D": 16})

# ============================================================ 8. EXPORT MARKETS
ws = wb.create_sheet("Export Markets")
title(ws, "Export Markets — Sudan, Algeria, Libya (NOR CO UAE, wholesale)",
      "Per founder: from Year 2, 2 containers every 3 months to each market; terms & margins per V4. Revenue on delivery; cash per terms.")
hdr(ws, 4, ["Market / line", *YL, "5-yr total"])
r = 5
for mkt, cfg in M.EXPORT.items():
    cell(ws, f"A{r}", f"{mkt} — {cfg['terms']}; gross margin {cfg['gm']*100:.0f}%", F(10, True, GOLD), L); ws.merge_cells(f"A{r}:G{r}"); r += 1
    for lab, vals, fmt in (("Containers ordered", PA["exp_cont"][mkt], "0"), ("Revenue (USD)", PA["exp_rev"][mkt], USD),
                           ("Cost (CIF + UAE costs)", [-x for x in PA["exp_cost"][mkt]], USD)):
        cell(ws, f"A{r}", lab, F(10), L, border=True)
        for i, col in enumerate(COLS5): cell(ws, f"{col}{r}", round(vals[i]), F(10), R, fmt=fmt, border=True)
        cell(ws, f"G{r}", f"=SUM(B{r}:F{r})", F(10, True), R, fmt=fmt, border=True); r += 1
    cell(ws, f"A{r}", "Gross profit", F(10, True, NAVY), L, border=True, fillc=BAND)
    for col in COLS5 + "G": cell(ws, f"{col}{r}", f"={col}{r-2}+{col}{r-1}", F(10, True, NAVY), R, fmt=USD, border=True, fillc=BAND)
    r += 2
r = note_rows(ws, r, [f"Export price per container = cost ÷ (1 − margin): Sudan & Libya USD {M.EXPORT['Sudan']['rev_pc']:,.0f}, Algeria USD {M.EXPORT['Algeria']['rev_pc']:,.0f}.",
                      "Social-media listings in Sudan show Deye 5 kWh batteries widely available; check export prices with the committed buyer before each order."])
widths(ws, {"A": 46, **{c: 14 for c in "BCDEFG"}})

# ============================================================ 9. STAFF PLAN
ws = wb.create_sheet("Staff Plan")
title(ws, "Staffing Plan", "Per founder (Dec 2026). Management in USD (total cost); Egypt salaries in EGP plus 18.75% employer social insurance.")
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
r = note_rows(ws, r, ["OjOMoney leads sales as partner (paid from its 15% profit share) with NORCO's Sales Manager — no sales commissions.",
                      "Installation is subcontracted at EGP 12,500 per installed unit (inside the per-order economics)."])
widths(ws, {"A": 48, "B": 10, "C": 14, **{c: 8 for c in "DEFGH"}})

# ============================================================ 9b. OPERATING COSTS (monthly running costs)
ws = wb.create_sheet("Operating Costs")
title(ws, "Monthly Running Costs — showrooms, warehouse, office and other costs (NORCO Egypt)",
      "Checked against v11 'Opex' and Investor Model V4 'Monthly P&L Year 1'. EGP a month; USD at FX 65. Salaries are on the Staff Plan sheet.")
hdr(ws, 4, ["Cost line", "EGP / month", "From year", "USD / month", *[f"Y{i+1} USD" for i in range(5)], "Source", "V4 had (a month)"])
r = 5; first = r
for name, egp, fy, src, v4 in M.OPEX_LINES:
    cell(ws, f"A{r}", name, F(10), L, border=True)
    cell(ws, f"B{r}", egp, F(10), R, fmt=USD, border=True, fillc="FFF6E0")
    cell(ws, f"C{r}", fy + 1, F(10), C, border=True, fillc="FFF6E0")
    cell(ws, f"D{r}", f"=B{r}/{M.FX}", F(10), R, fmt=USD, border=True)
    for i, col in enumerate("EFGHI"):
        cell(ws, f"{col}{r}", f"=IF({i+1}>=C{r},B{r}*12/{M.FX},0)", F(10), R, fmt=USD, border=True)
    cell(ws, f"J{r}", src, F(9, False, MUTED), L, border=True); cell(ws, f"K{r}", v4, F(9, False, MUTED), C, border=True)
    r += 1
OPX_TOT = r
cell(ws, f"A{r}", "TOTAL RUNNING COSTS", F(10, True, WHITE), L, border=True, fillc=NAVY)
cell(ws, f"B{r}", f"=SUMIF(C{first}:C{r-1},1,B{first}:B{r-1})", F(10, True, WHITE), R, fmt=USD, border=True, fillc=NAVY)
cell(ws, f"C{r}", "Year 1", F(9, True, WHITE), C, border=True, fillc=NAVY)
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
    cell(ws, f"C{r}", M.MONTHS_Y1[mm], F(10), C, border=True); r += 1
cell(ws, f"A{r}", "Total set-up", F(10, True, NAVY), L, border=True, fillc=BAND)
cell(ws, f"B{r}", f"=SUM(B{s0}:B{r-1})", F(10, True, NAVY), R, fmt=USD, border=True, fillc=BAND); r += 2
r = note_rows(ws, r, ["Yellow cells are inputs. Rents for the 5th Settlement showroom, warehouse and office are estimates until the leases are signed.",
                      "V4 priced Cairo rents in USD (showroom USD 2,500, office USD 3,000, warehouse USD 3,000 a month), three to four times current EGP market rates; v11 EGP figures are used instead.",
                      "Delivery to clients (EGP 1,500 a unit) and installation are inside the per-order economics, not here."], width="K")
widths(ws, {"A": 50, "B": 13, "C": 9, "D": 12, **{c: 11 for c in "EFGHI"}, "J": 40, "K": 14})

# ============================================================ 10. 5-YEAR P&L (Scenario A)
ws = wb.create_sheet("5-Year P&L")
title(ws, "5-Year P&L — Haier Energy project (Egypt + NOR CO UAE line), Scenario A",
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
put(r, "cs", "Containers sold", PA["cont_sold"], fmt="0.0"); r += 1
put(r, "u", "Units sold", PA["units"], fmt="#,##0"); r += 1
put(r, "rc", "  Cash clients", PA["rev_cash"]); r += 1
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
put(r, "svc", "After-sales service team & vans", [-x for x in PA["service_cost"]]); r += 1
put(r, "dep", "Depreciation", [-x for x in PA["depreciation"]]); r += 1
put(r, "ebt", "Egypt profit before tax", formula=lambda c: f"=SUM({c}{ROW['gc']}:{c}{ROW['dep']})", lvl=1); r += 1
put(r, "tax", "Egypt corporate tax (22.5%)", formula=lambda c: f"=-MAX({c}{ROW['ebt']},0)*{M.TAX_EGYPT}"); r += 1
put(r, "np", "EGYPT NET PROFIT", formula=lambda c: f"={c}{ROW['ebt']}+{c}{ROW['tax']}", lvl=2); r += 2
cell(ws, f"A{r}", "NOR CO UAE — HAIER ENERGY LINE (incl. exports)", F(10, True, GOLD), L); r += 1
put(r, "um", "Mark-up on Egypt sales (15%)", PA["uae_markup"]); r += 1
put(r, "ia", "10% investor allowance in the Egypt price", PA["uae_inv_allow"]); r += 1
put(r, "xs", "  Export revenue — Sudan", PA["exp_rev"]["Sudan"]); r += 1
put(r, "xa", "  Export revenue — Algeria", PA["exp_rev"]["Algeria"]); r += 1
put(r, "xl", "  Export revenue — Libya", PA["exp_rev"]["Libya"]); r += 1
put(r, "xc", "  Export cost of goods (CIF + UAE costs)", [-x for x in PA["exp_cost_total"]]); r += 1
put(r, "xgp", "Export gross profit", formula=lambda c: f"=SUM({c}{ROW['xs']}:{c}{ROW['xc']})", lvl=1); r += 1
put(r, "xd", "Export desk (coordinator, travel, samples)", [-x for x in PA["export_desk"]]); r += 1
put(r, "uebt", "UAE profit before tax", formula=lambda c: f"={c}{ROW['um']}+{c}{ROW['ia']}+{c}{ROW['xgp']}+{c}{ROW['xd']}", lvl=1); r += 1
put(r, "utax", "UAE corporate tax (9%)", formula=lambda c: f"=-MAX({c}{ROW['uebt']},0)*{M.TAX_UAE}"); r += 1
put(r, "unp", "UAE NET PROFIT", formula=lambda c: f"={c}{ROW['uebt']}+{c}{ROW['utax']}", lvl=2); r += 2
put(r, "grev", "PROJECT REVENUE (Egypt + exports + service)", formula=lambda c: f"={c}{ROW['rev']}+SUM({c}{ROW['xs']}:{c}{ROW['xl']})+{c}{ROW['svr']}", lvl=1); r += 1
put(r, "gnp", "PROJECT NET PROFIT AFTER TAX", formula=lambda c: f"={c}{ROW['np']}+{c}{ROW['unp']}", lvl=2); r += 1
put(r, "gm", "Net margin", formula=lambda c: f"={c}{ROW['gnp']}/{c}{ROW['grev']}", fmt=PCT, total=False); r += 1
widths(ws, {"A": 56, **{c: 14 for c in "BCDEFG"}}); ws.freeze_panes = "B5"
PNL_ROW = dict(ROW)

# ============================================================ 11 & 12. CASH FLOWS (Scenario A)
CF_LINES = [
    ("CASH IN", None),
    ("Egypt customer collections", ["col_egypt"]),
    ("Import VAT recovered", ["vat_recovered"]),
    ("Export collections (Sudan, Algeria, Libya)", ["col_export"]),
    ("After-sales service revenue", ["service_rev"]),
    ("Investor capital", ["investor_in"]),
    ("Partners' capital", ["partner_in"]),
    ("CASH OUT", None),
    ("Vestwoods & freight (incl. UAE cost share)", ["pay_supplier"]),
    ("Egypt duties, import costs & import VAT", ["pay_import"]),
    ("Installation, delivery, after-sales provision", ["pay_variable"]),
    ("Egypt team & premises", ["opex_core"]),
    ("Marketing", ["opex_marketing"]),
    ("After-sales service team & vans", ["opex_service"]),
    ("Export desk (UAE)", ["opex_export"]),
    ("Set-up & equipment", ["capex"]),
    ("Corporate taxes (prior year)", ["tax"]),
    ("Investor returns & repayments", ["investor_out"]),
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
title(ws, "Monthly Cash Flow — Year 1 (Feb 2027 – Jan 2028), Scenario A",
      f"Investor capital USD {M.BUDGET_A:,} at month 1. Vestwoods prepaid in Year 1. First shipment already paid by the founders.")
hdr(ws, 4, ["USD", *M.MONTHS_Y1])
cash_sheet(ws, FA, list(range(12)), lambda cat, m: FA[cat][m], "CLOSING CASH")
widths(ws, {"A": 42, **{get_column_letter(i): 11 for i in range(2, 14)}}); ws.freeze_panes = "B5"

ws = wb.create_sheet("5Y Cash Flow")
title(ws, "Five-Year Cash Flow — Scenario A", "Annual. From Month 13 Vestwoods is paid 10% at order and 90% three months later.")
hdr(ws, 4, ["USD", *YL])
cash_sheet(ws, FA, list(range(5)), lambda cat, y: yrsum(cat, y), "CLOSING CASH")
widths(ws, {"A": 42, **{c: 15 for c in "BCDEF"}}); ws.freeze_panes = "B5"

# ============================================================ 13. AFTER-SALES SERVICE
ws = wb.create_sheet("After-Sales Service")
title(ws, "After-Sales Service & Maintenance — Feasibility (Scenario A)",
      "NORCO's own service unit: maintenance contracts and call-outs on the installed base. Parts & warranty stay in the 1.5% provision.")
hdr(ws, 4, ["Line", *YL, "5-yr total"])
r = 5
for lab, vals, fmt in [("Installed base at start of year (systems)", PA["installed_base"], "#,##0"),
                       ("Maintenance contracts (20% cash-client, 10% retail)", PA["amc_contracts"], "#,##0"),
                       ("Technicians", M.TECHS, "0"), ("Service vans", M.VANS, "0")]:
    cell(ws, f"A{r}", lab, F(10), L, border=True)
    for i, c_ in enumerate(COLS5): cell(ws, f"{c_}{r}", vals[i], F(10), R, fmt=fmt, border=True)
    r += 1
cell(ws, f"A{r}", "Service revenue (USD)", F(10), L, border=True)
for i, c_ in enumerate(COLS5): cell(ws, f"{c_}{r}", round(PA["service_rev"][i]), F(10), R, fmt=USD, border=True)
cell(ws, f"G{r}", f"=SUM(B{r}:F{r})", F(10, True), R, fmt=USD, border=True); rv = r; r += 1
cell(ws, f"A{r}", "Service team & van running costs (USD)", F(10), L, border=True)
for i, c_ in enumerate(COLS5): cell(ws, f"{c_}{r}", -PA["service_cost"][i], F(10), R, fmt=USD, border=True)
cell(ws, f"G{r}", f"=SUM(B{r}:F{r})", F(10, True), R, fmt=USD, border=True); ct = r; r += 1
cell(ws, f"A{r}", "Service unit result (before depreciation)", F(10, True, NAVY), L, border=True, fillc=BAND)
for c_ in COLS5 + "G": cell(ws, f"{c_}{r}", f"={c_}{rv}+{c_}{ct}", F(10, True, NAVY), R, fmt=USD, border=True, fillc=BAND)
r += 2
r = note_rows(ws, r, [f"Start-up: van USD 15,000, tools USD 5,000, spare-parts stock USD 20,000 (in Budget A). More vans in Years 3–5.",
                      f"Contract price EGP {M.AMC_EGP:,} a year per system (two visits); call-outs EGP {M.CALLOUT_EGP:,} on 5% of systems a year.",
                      "Verdict: feasible. The unit costs little in Year 1 and pays for itself from Year 2, once the first systems are installed. It also supports sales: cash clients want one supplier who installs and maintains."])
widths(ws, {"A": 50, **{c: 13 for c in "BCDEFG"}})

# ============================================================ 14. SCENARIO A
ws = wb.create_sheet("Scenario A - Equity")
title(ws, "Scenario A — Full Budget for an Equity Share",
      f"The investor provides the full budget (USD {M.BUDGET_A:,}) for the whole Haier Energy project in Egypt and export markets, incl. after-sales.")
hdr(ws, 4, ["Item", "USD", "Note"]); ws.merge_cells("C4:H4")
r = 5
for a, v, n in [("Investor capital (full budget)", M.BUDGET_A, "Paid at signing"),
                ("Founders' invested capital", M.FOUNDERS_INVESTED, f"Pre-op USD {M.PRE_OP_TOTAL:,} + first shipment at UAE price + USD {M.FIRST_ORDER_CUSTOMS:,} customs & handling"),
                ("Project net profit, Year 2 (after tax)", round(M.GROUP_NP_Y2_A), "First full year of exports + Egypt run-rate")]:
    cell(ws, f"A{r}", a, F(10, True), L, border=True); cell(ws, f"B{r}", v, F(10, True, NAVY), R, fmt=USD, border=True)
    ws.merge_cells(f"C{r}:H{r}"); cell(ws, f"C{r}", n, F(9, False, MUTED), L, border=True); r += 1
inv_r, fnd_r, np_r = 5, 6, 7
r += 1
hdr(ws, r, ["Valuation method", "Pre-money (USD)", "Investor share", "Founders' side", "5-yr IRR", "Multiple", "", ""]); r += 1
for lab, pre, key in [("1. Cost basis — what the founders have put in", f"=B{fnd_r}", "cost"),
                      ("2. Earnings basis — 4 × Year-2 project profit", f"=ROUND(4*B{np_r},-4)", "earn"),
                      ("3. Suggested — midpoint of 1 and 2", f"=ROUND((B{r-0}+B{r+1})/2,-4)", "rec")]:
    cell(ws, f"A{r}", lab, F(10, key == "rec"), L, border=True, fillc=BAND if key == "rec" else None)
    cell(ws, f"B{r}", pre, F(10, key == "rec"), R, fmt=USD, border=True)
    cell(ws, f"C{r}", f"=$B${inv_r}/(B{r}+$B${inv_r})", F(10, True, TEAL), R, fmt=PCT, border=True)
    cell(ws, f"D{r}", f"=1-C{r}", F(10), R, fmt=PCT, border=True)
    cell(ws, f"E{r}", M.RET_A[key]["irr"], F(10), R, fmt=PCT, border=True)
    cell(ws, f"F{r}", M.RET_A[key]["moic"], F(10), R, fmt=MULT, border=True); r += 1
# fix midpoint formula to reference the two rows above
ws[f"B{r-1}"].value = f"=ROUND((B{r-3}+B{r-2})/2,-4)"
rec_row = r - 1
r += 1
cell(ws, f"A{r}", "Investor cash flows at the suggested value", F(10, True, NAVY), L); r += 1
hdr(ws, r, ["", "At signing", *YL, ""]); r += 1
cell(ws, f"A{r}", "Investor cash flow (share of profit paid + Year-5 sale)", F(10), L, border=True)
for i, v in enumerate(M.RET_A["rec"]["cf"]):
    cell(ws, f"{get_column_letter(2+i)}{r}", round(v), F(10), R, fmt=USD, border=True)
cf_row = r; r += 1
cell(ws, f"A{r}", "IRR (live formula)", F(10, True, NAVY), L, border=True)
cell(ws, f"B{r}", f"=IRR(B{cf_row}:G{cf_row})", F(10, True, TEAL), R, fmt=PCT, border=True); r += 2
hdr(ws, r, ["Shareholder", "Today", "After Scenario A", "", "", "", "", ""]); r += 1; first = r
for name, s in M.PARTNERS:
    cell(ws, f"A{r}", name, F(10), L, border=True); cell(ws, f"B{r}", s, F(10), R, fmt=PCT0, border=True)
    cell(ws, f"C{r}", f"=B{r}*(1-$C${rec_row})", F(10), R, fmt=PCT, border=True); r += 1
cell(ws, f"A{r}", "New investor", F(10, True, TEAL), L, border=True); cell(ws, f"B{r}", 0, F(10), R, fmt=PCT0, border=True)
cell(ws, f"C{r}", f"=C{rec_row}", F(10, True, TEAL), R, fmt=PCT, border=True); r += 1
cell(ws, f"A{r}", "Total", F(10, True, NAVY), L, border=True, fillc=BAND)
cell(ws, f"B{r}", f"=SUM(B{first}:B{r-1})", F(10, True), R, fmt=PCT0, border=True, fillc=BAND)
cell(ws, f"C{r}", f"=SUM(C{first}:C{r-1})", F(10, True), R, fmt=PCT0, border=True, fillc=BAND); r += 2
r = note_rows(ws, r, ["Profit paid out: each year's project profit after tax is paid in June of the next plan year, keeping USD 250,000 in the bank.",
                      "Exit: the investor's share sold at 5 × Year-5 profit. Illustrative, for discussion; subject to the shareholders' agreement.",
                      f"Counting the USD {M.FOUNDERS_INVESTED:,} already invested in the pre-money value raises the founders' side, as the founders asked."])
widths(ws, {"A": 52, **{c: 15 for c in "BCDEFGH"}})

# ============================================================ 15. SCENARIO B
ws = wb.create_sheet("Scenario B - Order Finance")
title(ws, "Scenario B — Order Finance: 10% after 6 months, 20% after one year",
      "The investor pays for the orders NORCO cannot cover from its own sales. No shares. Same structure as with Mr. Rashed Al Yafi.")
cell(ws, "A4", "Facility (cost of orders needed)", F(10, True, NAVY), L); cell(ws, "B4", M.FACILITY_B, F(12, True, GOLD), R, fmt=USD0)
cell(ws, "A5", "Return every 6 months", F(10, True, NAVY), L); cell(ws, "B5", 0.10, F(12, True, GOLD), R, fmt=PCT0)
cell(ws, "A6", "Capital returned (month)", F(10, True, NAVY), L); cell(ws, "B6", M.REPAY_B, F(12, True, GOLD), R)
hdr(ws, 8, ["Amount", "After 6 months (10%)", "After 12 months (20%)", "Over 24 months (40%)", "", "", "", ""])
r = 9
for amt in [250000, 500000, 750000, M.FACILITY_B]:
    cell(ws, f"A{r}", amt, F(10, True), R, fmt=USD0, border=True, fillc=BAND)
    for col, mult in (("B", 0.10), ("C", 0.20), ("D", 0.40)):
        cell(ws, f"{col}{r}", f"=A{r}*{mult}", F(10, True, TEAL), R, fmt=USD, border=True)
    r += 1
r += 1
cell(ws, f"A{r}", "Cost of orders (at the v11 UAE price + Egypt costs)", F(10, True, NAVY), L); r += 1
hdr(ws, r, ["Order", "Cost (USD)", "10% at 6 months", "20% at 12 months", "", "", "", ""]); r += 1
for name, v in M.ORDER_COST_UAE.items():
    cell(ws, f"A{r}", name, F(10), L, border=True); cell(ws, f"B{r}", round(v), F(10), R, fmt=USD, border=True)
    cell(ws, f"C{r}", f"=B{r}*0.1", F(10), R, fmt=USD, border=True); cell(ws, f"D{r}", f"=B{r}*0.2", F(10), R, fmt=USD, border=True); r += 1
r += 1
cell(ws, f"A{r}", "Project results under Scenario B", F(10, True, NAVY), L); r += 1
hdr(ws, r, ["USD", *YL, "5-yr total"]); r += 1
for lab, vals in [("Paid to the order-finance investor", PB["fin_cost"]), ("Project net profit after tax", PB["group_np"]),
                  ("Cash at year end", [M.SIM_B["cash"][12*y+11] for y in range(5)])]:
    cell(ws, f"A{r}", lab, F(10), L, border=True)
    for i, c_ in enumerate(COLS5): cell(ws, f"{c_}{r}", round(vals[i]), F(10), R, fmt=USD, border=True)
    if "Cash" not in lab: cell(ws, f"G{r}", f"=SUM(B{r}:F{r})", F(10, True), R, fmt=USD, border=True)
    r += 1
r += 1
r = note_rows(ws, r, [f"Partners fund the one-time set-up themselves (USD {M.SETUP_TOTAL:,}). Lowest cash with the facility: USD {M.CASH_B_LOW:,.0f} (month {M.CASH_B_LOW_M}).",
                      "Each order's price already carries a 10% investor allowance (about USD 80,000 an order), which more than covers the return.",
                      "The investor can roll the money for further 6-month cycles if NORCO wants to grow faster."])
widths(ws, {"A": 50, **{c: 16 for c in "BCDEFGH"}})

# ============================================================ 16. SENSITIVITY
ws = wb.create_sheet("Sensitivity")
title(ws, "Sensitivity — Egypt prices and volumes (Scenario A)", "All other assumptions unchanged.")
hdr(ws, 4, ["Egypt price change", "Egypt net profit Y2", "5-yr project profit", "Lowest cash", "", "", "", ""])
r = 5
for cut, e, g, lo in M.SENS_PRICE:
    cell(ws, f"A{r}", f"−{cut*100:.0f}%" if cut else "v11 prices", F(10, True), C, border=True)
    for col, v in (("B", e), ("C", g), ("D", lo)): cell(ws, f"{col}{r}", round(v), F(10), R, fmt=USD, border=True)
    r += 1
cell(ws, f"A{r+1}", f"Egypt stops making a profit at a price cut of about {M.BREAKEVEN_PRICE_CUT*100:.0f}%. The market check suggests prices may need to fall further — costs must come down too.", F(9, False, MUTED, True), L)
ws.merge_cells(f"A{r+1}:H{r+1}"); ws.row_dimensions[r+1].height = 28
r += 3
hdr(ws, r, ["Egypt volume", "Egypt net profit Y2", "5-yr project profit", "", "", "", "", ""]); r += 1
for v, e, g in M.SENS_VOLUME:
    cell(ws, f"A{r}", f"{v*100:.0f}% of plan", F(10, True), C, border=True)
    cell(ws, f"B{r}", round(e), F(10), R, fmt=USD, border=True); cell(ws, f"C{r}", round(g), F(10), R, fmt=USD, border=True); r += 1
widths(ws, {"A": 20, **{c: 18 for c in "BCDEFGH"}})

# ============================================================ 17. MARKETING BUDGET
ws = wb.create_sheet("Marketing Plan")
title(ws, "Marketing Budget & KPIs", "Year-1 budget by activity; budget by year; targets.")
hdr(ws, 4, ["Year-1 activity", "USD", "", "", "", "", "", ""])
r = 5; first = r
for a, v in M.MARKETING_Y1:
    cell(ws, f"A{r}", a, F(10), L, border=True); cell(ws, f"B{r}", v, F(10), R, fmt=USD, border=True); r += 1
cell(ws, f"A{r}", "Total Year 1", F(10, True, NAVY), L, border=True, fillc=BAND)
cell(ws, f"B{r}", f"=SUM(B{first}:B{r-1})", F(10, True, NAVY), R, fmt=USD, border=True, fillc=BAND); r += 2
hdr(ws, r, ["Budget by year", *YL, ""]); r += 1
cell(ws, f"A{r}", "Marketing (USD)", F(10), L, border=True)
for i, c_ in enumerate(COLS5): cell(ws, f"{c_}{r}", M.MARKETING[i], F(10), R, fmt=USD, border=True)
r += 1; cell(ws, f"A{r}", "% of project revenue", F(10), L, border=True)
for i, c_ in enumerate(COLS5): cell(ws, f"{c_}{r}", M.MARKETING[i] / PA["group_revenue"][i], F(10), R, fmt=PCT, border=True)
r += 2
hdr(ws, r, ["KPI", "Month 3", "Month 6", "Month 12", "", "", "", ""]); r += 1
for k_, a, b, c_ in M.MARKETING_KPI:
    cell(ws, f"A{r}", k_, F(10), L, border=True)
    for col, v in zip("BCD", (a, b, c_)): cell(ws, f"{col}{r}", v, F(10), C, border=True)
    r += 1
widths(ws, {"A": 70, **{c: 13 for c in "BCDEFGH"}})

# ============================================================ 18. DASHBOARD
ws = wb.create_sheet("Dashboard")
title(ws, "Dashboard — Investment Committee", "Headline numbers, Scenario A unless stated. USD at FX 65.")
kpis = [
    ("5-year project revenue", f"${sum(PA['group_revenue'])/1e6:,.1f}M"),
    ("5-year net profit after tax", f"${sum(PA['group_np'])/1e6:,.1f}M"),
    ("Founders already invested", f"${M.FOUNDERS_INVESTED/1e3:,.0f}K"),
    ("Funding need (lowest cash)", f"${M.NEED_A_RAW/1e3:,.0f}K"),
    ("Scenario A budget", f"${M.BUDGET_A/1e6:,.2f}M → {M.SHARE_REC*100:.1f}%"),
    ("Scenario A investor return", f"{M.RET_A['rec']['irr']*100:.0f}% IRR · {M.RET_A['rec']['moic']:.1f}×"),
    ("Scenario B order finance", f"${M.FACILITY_B/1e3:,.0f}K at 20%/yr"),
    ("Market check (batteries)", "1.6–2.2× market"),
]
r = 4
for i, (label, val) in enumerate(kpis):
    c0, c1 = ("A", "D") if i % 2 == 0 else ("E", "H"); row = r + (i // 2) * 3
    ws.merge_cells(f"{c0}{row}:{c1}{row}"); cell(ws, f"{c0}{row}", label, F(9, True, MUTED), L, fillc=BAND)
    ws.merge_cells(f"{c0}{row+1}:{c1}{row+1}"); cell(ws, f"{c0}{row+1}", val, F(15, True, NAVY), L, fillc=BAND)
    ws.row_dimensions[row+1].height = 28
widths(ws, {c: 13 for c in "ABCDEFGH"})

wb.save("../NORCO_Vestwoods_Investor_Model.xlsx")
print("xlsx written:", len(wb.sheetnames), "sheets")
