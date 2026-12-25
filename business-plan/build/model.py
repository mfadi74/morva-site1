# -*- coding: utf-8 -*-
"""
NORCO — Haier Energy / Vestwoods Investor Model  v10  (single source of truth)
==============================================================================
Built on the founder's information, in this order of precedence:
  1. v11 pricing & cost model (01/12/2026, FX 65): Egypt prices, landed cost build, channel mix,
     running costs, 10% investor allowance inside the UAE price.
  2. Founder interview (17 Dec 2026):
     - already invested: pre-op USD 14,517; first shipment at the supply price + freight; first-shipment customs
       USD 70,000 incl. VAT and handling USD 10,000; other one-time costs USD 20,000 (founder 20 Dec 2026); CRM USD 25,000 (NOR CO UAE, owned by NORCO); Aug-Dec 2026 rent EGP 50,000, manager
       salary 5 x USD 4,000, licence registrations EGP 20,000.
     - capital increase EGP 100,000 -> 2,000,000 by end Dec 2026 + EGP 665,000 lawyer & paperwork,
       paid by the investor in December 2026.
     - plan starts January 2027; Egypt only (exports shown as upside).
     - sales: 1 container every 2 months for 8 months, then 3 every 3 months; +20% a year.
     - office rent about EGP 500,000 a year; no 5th Settlement showroom (18 Dec 2026).
     - new price list (18 Dec 2026); shares after the investment 55 / 5 / 5 / OjOMoney 5 / investor 30.
     - OjOMoney: registrations, sales contracts, B2B, B2C for shares (no cash fees); share calculated
       with OjOMoney's own formula. Investor: shares only (no order finance). New shares dilute all.
  3. Earlier founder material (V4 plan & models): pre-op table, supplier credit from month 13, export terms.

Month 1 = January 2027. Years are calendar 2027-2031. USD at FX 65 EGP/USD.
"""
import math
import numpy as np

# ============================================================ CORE INPUTS (v11)
FX = 65.0
TAX_EGYPT = 0.225
TAX_UAE = 0.09
YEARS = ["2027", "2028", "2029", "2030", "2031"]
YEAR_LABELS = ["Year 1 (2027)", "Year 2 (2028)", "Year 3 (2029)", "Year 4 (2030)", "Year 5 (2031)"]
YEAR_SPANS = ["Jan – Dec 2027", "Jan – Dec 2028", "Jan – Dec 2029", "Jan – Dec 2030", "Jan – Dec 2031"]
PLAN_START = "January 2027"
MONTHS_Y1 = ["Jan-27", "Feb-27", "Mar-27", "Apr-27", "May-27", "Jun-27",
             "Jul-27", "Aug-27", "Sep-27", "Oct-27", "Nov-27", "Dec-27"]
def month_label(m):
    return f"{['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'][m % 12]}-{27 + m // 12}"

CONTAINERS_PER_ORDER = 3
UNITS_PER_ORDER = 1116
UNITS_PER_CONTAINER = 372
UAE_MARKUP = 0.15
UAE_INVESTOR_RETURN = 0.10

# per-ORDER economics (3 containers), verbatim from the v11 "Annual Plan"
ORD = {
    "units": 1116.0, "units_cash": 725.4, "units_wholesale": 111.6, "units_retail": 279.0,
    "rev_cash": 1042526.32, "rev_wholesale": 173539.68, "rev_retail": 529058.95,
    "net_revenue": 1745124.95, "landed_cogs": 1183360.43, "installation": 145384.62,
    "delivery": 18276.92, "aftersales": 26176.87, "gross_contrib": 371926.11,
    "egypt_opex_2mo": 9767.31, "egypt_np_pretax": 362158.80, "uae_markup": 120615.49,
    "group_pretax": 482774.29, "landed_value": 1183360.43,
}
ORD_V11 = dict(ORD)                                   # v11 Annual Plan, kept for the self-check
# Founder's new price list (18 Dec 2026): same order mix (v11 Price Build qty per order) and channel split;
# cost side unchanged; revenue and the 1.5% after-sales provision re-priced.
ORDER_QTY = {"VW002": 210, "VW003": 72, "VW004": 96, "VW005-01": 72, "VW006-01": 306, "VW007": 120, "VW008": 240}
CHANNEL_SHARE = (0.65, 0.10, 0.25)
NEW_PRICES_EGP = {  # cash wholesale, wholesale, retail (EGP incl. VAT)
    "VW002": (94750, 101900, 125000), "VW003": (174250, 187450, 230000), "VW004": (212200, 228200, 280000),
    "VW005-01": (255700, 275050, 300000), "VW006-01": (85250, 91700, 100000), "VW007": (22800, 26400, 30000),
    "VW008": (51550, 57450, 68000)}
def _order_revenue(prices):
    out = [0.0, 0.0, 0.0]
    for code, q in ORDER_QTY.items():
        for i in range(3): out[i] += q * CHANNEL_SHARE[i] * prices[code][i] / 1.14 / FX
    return out
ORD["rev_cash"], ORD["rev_wholesale"], ORD["rev_retail"] = _order_revenue(NEW_PRICES_EGP)
ORD["net_revenue"] = ORD["rev_cash"] + ORD["rev_wholesale"] + ORD["rev_retail"]
ORD["aftersales"] = ORD_V11["aftersales"] * ORD["net_revenue"] / ORD_V11["net_revenue"]
ORD["gross_contrib"] = ORD["net_revenue"] - ORD["landed_cogs"] - ORD["installation"] - ORD["delivery"] - ORD["aftersales"]
ORD["egypt_np_pretax"] = ORD["gross_contrib"] - ORD["egypt_opex_2mo"]
ORD["group_pretax"] = ORD["egypt_np_pretax"] + ORD["uae_markup"]
PRICE_CHANGE = sum(_order_revenue(NEW_PRICES_EGP)) / ORD_V11["net_revenue"] - 1
# ---- Cost base from the founder's v17 pricing & cost model (17 Dec 2026), per container of 372 units.
#      NORCO Egypt buys from its supplier NOR CO UAE at China cost (FOB, excluding shipping) x 1.30 and pays
#      sea freight and Egypt import costs itself. Selling prices: the founder's December 2026 price list.
V17 = dict(units=372.0, units_cash=241.8, units_wholesale=37.2, units_retail=93.0,
           rev_cash=328712.28, rev_wholesale=54710.93, rev_retail=159480.43, net_revenue=542903.64,
           fob=252197.0, freight=9300.0, landed=380073.73, installation=24230.77, delivery=6092.31,
           aftersales=8143.55, opex_2mo=6807.69)
CPO = 1                                               # figures below are per container
FREIGHT_PO    = V17["freight"]
FOB_PO        = V17["fob"]                            # China cost excluding shipping
SUPPLY_MARGIN = 0.30
SUPPLY_PRICE_PO = FOB_PO * (1 + SUPPLY_MARGIN)        # NOR CO UAE supply price to NORCO Egypt (FOB cost)
CUSTOMS_PO    = SUPPLY_PRICE_PO + FREIGHT_PO          # CIF = customs value
# Founder 19 Dec 2026: Egypt import costs once NORCO imports in its own name (every container after the first):
# customs duty 5% on batteries (incl. all-in-one units), 0% on inverters; handling 1.5%; VAT 14% (recoverable).
# An importing company would add 5% — not used after the first container (NORCO holds its import certificate).
BATTERY_FOB = 70 * 717.2 + 24 * 1144 + 32 * 1509.2 + 40 * 176 + 80 * 379.5   # v17 Price Build, per container
BATTERY_FOB_SHARE = BATTERY_FOB / FOB_PO
DUTY_BATTERY, DUTY_INVERTER, HANDLING_RATE, VAT_RATE, IMPORTER_FEE = 0.05, 0.0, 0.015, 0.14, 0.05
IMPORTER_FEE_APPLIES = False
DUTY_PO       = CUSTOMS_PO * (BATTERY_FOB_SHARE * DUTY_BATTERY + (1 - BATTERY_FOB_SHARE) * DUTY_INVERTER)
HANDLING_PO   = CUSTOMS_PO * HANDLING_RATE
IMPORTER_PO   = CUSTOMS_PO * IMPORTER_FEE if IMPORTER_FEE_APPLIES else 0.0
IMPORT_PO     = DUTY_PO + HANDLING_PO + IMPORTER_PO
LANDED_PO     = CUSTOMS_PO + IMPORT_PO
IMPORT_VAT_PO = VAT_RATE * (CUSTOMS_PO + DUTY_PO)   # recoverable import VAT
# Founder 19 Dec 2026: 70% of units to Raya (cash-wholesale price, cash on delivery), 20% wholesale (60-day credit),
# 10% retail (cash). Prices unchanged (the founder's December 2026 list).
MIX = (0.70, 0.20, 0.10)
# Founder 25 Dec 2026: selling prices from the "New Price2027" sheet (USD; Raya = wholesale cash, wholesale, retail),
# before VAT (the sheet builds each price as full unit cost x 1.15, x 1.07, x 1.25); container mix unchanged (372 units).
PRICES_2027_USD = {"VW002": (1383.28, 1480.11, 1850.14), "VW003": (2222.44, 2378.01, 2972.51), "VW004": (2665.77, 2852.37, 3565.46), "VW005-01": (3345.49, 3579.67, 4474.59), "VW005-02": (2356.23, 2521.16, 3151.46), "VW005-03": (2420.67, 2590.12, 3237.65), "VW005-04": (2566.97, 2746.66, 3433.32), "VW005-05": (2664.5, 2851.02, 3563.77), "VW005-06": (2943.17, 3149.19, 3936.48), "VW005-07": (2943.17, 3149.19, 3936.48), "VW005-08": (3345.49, 3579.67, 4474.59), "VW006-01": (931.56, 996.77, 1245.96), "VW006-02": (1203.26, 1287.48, 1609.35), "VW006-03": (1420.96, 1520.43, 1900.54), "VW023-01": (1229.38, 1315.44, 1644.3), "VW023-02": (1239.83, 1326.62, 1658.27), "VW023-03": (1725.75, 1846.55, 2308.19), "VW007": (407.1, 435.6, 544.5), "VW008": (734.85, 786.29, 982.86), "VW009": (2491.6, 2666.01, 3332.52), "VW011": (397.6, 425.44, 531.8), "VW012": (43499.59, 46544.56, 58180.7), "VW013": (49912.04, 53405.88, 66757.35), "VW014": (6469.64, 6922.51, 8653.14), "VW015": (14208.17, 15202.74, 19003.43), "VW016": (4116.48, 4404.64, 5505.8), "VW017": (308.54, 330.14, 412.68), "VW018": (1034.89, 1107.33, 1384.17), "VW019": (4611.27, 4934.06, 6167.58), "VW020": (4320.34, 4622.76, 5778.45), "VW021": (417.4, 446.61, 558.27), "VW022": (429.27, 459.32, 574.15)}
QTY_PER_CONTAINER = {k: q // 3 for k, q in ORDER_QTY.items()}
_FULL = tuple(sum(q * PRICES_2027_USD[c][i] for c, q in QTY_PER_CONTAINER.items()) for i in range(3))  # 100% in a channel
OJO_FEE_RATE = 0.0             # founder 25 Dec 2026: OjOMoney removed completely
SALES_COMMISSION = 0.025       # founder 25 Dec 2026: the B2B and B2C sales executives earn 2.5% of the sales they bring
ORD = {"units": V17["units"], "units_cash": MIX[0] * V17["units"], "units_wholesale": MIX[1] * V17["units"],
       "units_retail": MIX[2] * V17["units"], "rev_cash": MIX[0] * _FULL[0], "rev_wholesale": MIX[1] * _FULL[1],
       "rev_retail": MIX[2] * _FULL[2], "landed_cogs": LANDED_PO,
       "landed_value": LANDED_PO, "installation": V17["installation"], "delivery": V17["delivery"],
       "aftersales": 0.0, "egypt_opex_2mo": V17["opex_2mo"], "uae_markup": 0.0}
ORD["net_revenue"] = ORD["rev_cash"] + ORD["rev_wholesale"] + ORD["rev_retail"]
ORD["ojo_fee"] = SALES_COMMISSION * (ORD["rev_wholesale"] + ORD["rev_retail"])   # sales commission (B2B + B2C)
ORD["gross_contrib"] = (ORD["net_revenue"] - ORD["landed_cogs"] - ORD["installation"] - ORD["delivery"]
                        - ORD["ojo_fee"])
ORD["egypt_np_pretax"] = ORD["gross_contrib"] - ORD["egypt_opex_2mo"]
ORD["group_pretax"] = ORD["egypt_np_pretax"]
PC = dict(ORD)                                        # per container
CIF_PC        = SUPPLY_PRICE_PO + FREIGHT_PO          # paid to the supplier and the shipping line
IMPORT_PC     = IMPORT_PO
IMPORT_VAT_PC = IMPORT_VAT_PO
MARKUP_PC = INV_ALLOW_PC = UAE_RUN_PC = 0.0
VAR_COST_PC   = PC["installation"] + PC["delivery"] + PC["ojo_fee"]
CASH_OUT_PER_ORDER = LANDED_PO
LANDED_PER_ORDER = LANDED_PO
CIF_V11_PO = 784491

# ============================================================ FOUNDERS' INVESTED CAPITAL
PRE_OP = [  # from Investor Model V4 'Pre-Op Investment' (already spent)
    ("Showroom renovation — 6th October City", "Jun 2026", "EGP 82,000", 1640, "Fit-out"),
    ("Showroom furniture & fittings", "Jun 2026", "EGP 85,000", 1700, "Fit-out"),
    ("Security cameras & CCTV", "Jun 2026", "EGP 7,500", 150, "Security"),
    ("Additional setup & equipment", "Jun 2026", "EGP 50,000", 1000, "Equipment"),
    ("Legal & licensing — Egypt company registration", "Jul 2025", "EGP 87,000", 1740, "Legal — Egypt"),
    ("Legal & licensing — import permits Egypt", "Jun 2026", "EGP 80,000", 1600, "Legal — Egypt"),
    ("Showroom rent — pre-operations (2 months)", "Jun–Jul 2026", "EGP 20,000", 400, "Rent"),
    ("Sales representative — 2 months pre-launch", "Jun–Jul 2026", "2 × USD 500", 1000, "Salaries"),
    ("Pre-launch trading stock (bought & sold in showroom)", "Jun–Jul 2026", "EGP 31,948.50", 603, "Inventory"),
    ("Company branding, logo & stationery", "2025", "USD 300", 300, "Marketing"),
    ("Corporate website — norcotrading.com", "2025", "USD 300", 300, "Marketing"),
]
PRE_OP_TOTAL = sum(r[3] for r in PRE_OP)                       # 14,517
FIRST_ORDER_CIF = 259920                                       # CIF Egypt (PO NORCO-IC-2026-001)
FIRST_ORDER_FREIGHT = 9300                                     # one container, freight incl. insurance (v11)
FIRST_ORDER_UAE_PRICE = round((FIRST_ORDER_CIF - FIRST_ORDER_FREIGHT) * (1 + SUPPLY_MARGIN))  # supply price: China cost x 1.30
FIRST_ORDER_USD = FIRST_ORDER_UAE_PRICE
FIRST_ORDER_CUSTOMS = 50000                                    # customs incl. VAT, first shipment (founder 20/12/2026: 70,000; AR1 review: 50,000)
FIRST_ORDER_HANDLING = 10000                                   # clearance & handling, first shipment (founder 20/12/2026)
OTHER_ONE_TIME_PAID = 20000                                    # other one-time costs already paid (founder 20/12/2026)
CRM_COST = 40000                                               # CRM developed by NOR CO UAE, owned by NORCO (founder 19 Dec 2026)
SOCIAL_SETUP = 10000                                           # social media set-up, NORCO and Haier Energy (founder 19 Dec 2026)
AFTERSALES_SYSTEM = 5000                                       # after-sales system set-up (founder 19 Dec 2026)
SINCE_AUG = [  # founder 17/12/2026: spent Aug-Dec 2026, after the pre-operation table
    ("Showroom rent, Aug–Dec 2026", "EGP 50,000", round(50000 / FX)),
    ("Manager salary, Aug–Dec 2026", "5 × USD 4,000", 20000),
    ("Licence registrations", "EGP 20,000", round(20000 / FX)),
]
FOUNDERS_CAPITAL = [
    ("Pre-operation costs (showroom, licences, branding — table above)", PRE_OP_TOTAL),
    ("First shipment — FOB cost (supplier price)", FIRST_ORDER_UAE_PRICE),
    ("First shipment — sea freight & insurance to Alexandria (FOB to CIF)", FIRST_ORDER_FREIGHT),
    ("First shipment — customs (incl. VAT)", FIRST_ORDER_CUSTOMS),
    ("First shipment — clearance & handling", FIRST_ORDER_HANDLING),
    ("Other one-time costs already paid", OTHER_ONE_TIME_PAID),
    ("CRM software (owned by NORCO Egypt)", CRM_COST),
    ("Social media set-up — NORCO and Haier Energy accounts", SOCIAL_SETUP),
    ("After-sales system set-up", AFTERSALES_SYSTEM),
] + [(f"{n} ({o})", v) for n, o, v in SINCE_AUG]
FOUNDERS_INVESTED = sum(v for _, v in FOUNDERS_CAPITAL)       # 491,616
FIRST_CONT = 1                                                 # first container, arriving mid-January 2027

# Capital increase (required to import in NORCO Egypt's own name) — paid by the investor in December 2026
CAPITAL_NOW_EGP, CAPITAL_NEW_EGP = 100000, 2000000
CAPITAL_INCREASE_EGP = CAPITAL_NEW_EGP - CAPITAL_NOW_EGP
CAPITAL_INCREASE_USD = round(CAPITAL_INCREASE_EGP / FX)
LAWYER_EGP = 665000
LAWYER_USD = round(LAWYER_EGP / FX)

# ============================================================ SALES & ORDER PLAN (Egypt)
# Founder 17/12/2026: sell 1 container every 2 months for the first 8 months, then 3 containers every
# 3 months; +20% a year after Year 1. Orders: whole containers every 3 months, 2 months' lead time,
# each covering the 3 months of sales after it arrives.
GROWTH = 0.20
LEAD = 2
ORDER_INTERVAL = 3
WHOLESALE_LAG = 2
# Founder 18 Dec 2026: Raya pays cash on delivery; B.TECH, I LOCK-network and other showrooms on 60-day credit.
RAYA_SHARE = 0.70                    # founder 18 Dec 2026: 70% of chain & showroom units through Raya (cash)
CHAIN_CREDIT_LAG = 2                 # 60 days for the other chains and showrooms
CREDIT_FROM = 0                      # founder 19 Dec 2026: NOR CO UAE supplies on 10% at order + 90% after 90 days from day one

# Founder 18 Dec 2026 (second update): containers sold per two months, by quarter of each plan year.
# Year 1: 1; Year 2: 1, and 2 in the last quarter; Year 3: 2; Year 4: 2, and 3 in the last quarter; Year 5: 3.
SALES_PER_2M_BY_QUARTER = [[1, 1, 1, 1], [1, 1, 1, 2], [2, 2, 2, 2], [2, 2, 2, 3], [3, 3, 3, 3]]

# Founder 19 Dec 2026: a container arrives every two months — the first (already paid, on the way) in mid-January
# 2027, then March, May, July, September, November and so on. Each arrival is sold over its two months.
# Quantity per arrival follows SALES_PER_2M_BY_QUARTER (by the quarter of arrival), so every year is a whole number.
def arrivals_plan(scale=1.0, months=74):
    a = [0.0] * months
    for t in range(0, months, 2):
        a[t] = SALES_PER_2M_BY_QUARTER[min(t // 12, 4)][(t % 12) // 3] * scale
    return a
ARRIVALS = arrivals_plan()

def egypt_year_containers(y):
    """Containers arriving (and sold) in plan year y (0 = 2027)."""
    return sum(ARRIVALS[y * 12:(y + 1) * 12])          # 6, 7, 12, 13, 18

def egypt_sales_plan(scale=1.0, months=74):
    a = arrivals_plan(scale, months); s = [0.0] * months
    for t, v in enumerate(a):
        for k in (0, 1):
            if t + k < months: s[t + k] += v / 2
    return s
EGY_SALES = egypt_sales_plan()

def order_plan(sales, months=60):
    """Containers arriving in each month (every two months), from the sales they cover."""
    o = [0.0] * (months + 14)
    for t in range(0, months + 2, 2):
        o[t] = sales[t] + sales[t + 1]
    return o
# Supplier payment (founder 19 Dec 2026): Year 1 paid in full on delivery (no credit); from Year 2,
# 20% at order (two months before arrival) and 80% 60 days later, on arrival.
CREDIT_FROM_YEAR = 1
CREDIT_DOWN = 0.20

# Export markets (NOR CO UAE) — NOT in the base plan (founder 17/12/2026: Egypt only); shown as upside.
EXPORT = {
    "Sudan":   dict(cont=[0, 8, 8, 8, 8], gm=0.25, pay={2: 0.5, 3: 0.5}, rec=3,
                    terms="50% advance + 50% on delivery", offset=0),
    "Algeria": dict(cont=[0, 8, 8, 8, 8], gm=0.20, pay={1: 1.0}, rec=1,
                    terms="100% LC before shipment (FOB Jebel Ali)", offset=1),
    "Libya":   dict(cont=[0, 8, 8, 8, 8], gm=0.25, pay={1: 1.0}, rec=2,
                    terms="Advance / confirmed LC", offset=2),
}
EXP_COST_PC = CIF_PC * 1.025
for _k, _v in EXPORT.items():
    _v["rev_pc"] = EXP_COST_PC / (1 - _v["gm"])

def export_months(mkt):
    cfg = EXPORT[mkt]; out = []
    for y, n in enumerate(cfg["cont"]):
        for q in range(4):
            out += [y * 12 + 3 * q + cfg.get("offset", 0)] * (n // 4 + (1 if q < n % 4 else 0))
    return out

# ============================================================ OPERATING COSTS
SI = 0.1875                                                   # Egypt employer social insurance (v11), on EGP salaries
SEP = 8                                                       # month index of September 2027 (sales step up)
# role, start month index, monthly salary, currency, headcount Y1..Y5, service team?
STAFF = [  # founder 25 Dec 2026: eight people (role, start, salary, currency, headcount, service, social insurance)
    ("Chief Executive Officer (CEO)", 0, 5000, "USD", [1, 1, 1, 1, 1], False, False),
    ("Financial Officer", 0, 4000, "USD", [1, 1, 1, 1, 1], False, False),
    ("Operations Manager", 0, 2500, "USD", [1, 1, 1, 1, 1], False, False),
    ("Sales executive — B2B (plus 2.5% of the sales he brings)", 0, 15000, "EGP", [1, 1, 1, 1, 1], False, True),
    ("Sales executive — B2C (plus 2.5% of the sales he brings)", 0, 15000, "EGP", [1, 1, 1, 1, 1], False, True),
    ("Accountant", 0, 10000, "EGP", [1, 1, 1, 1, 1], False, True),
    ("Driver", 0, 15000, "EGP", [1, 1, 1, 1, 1], False, True),
    ("Office boy (no social insurance)", 0, 8000, "EGP", [1, 1, 1, 1, 1], False, False),
]
def _staff_month(r, m):
    role, st, sal, cur, hc, svc, si = r
    if m < st: return 0.0
    return hc[min(m // 12, 4)] * (sal if cur == "USD" else sal * ((1 + SI) if si else 1.0) / FX)
def staff_cost_m(service, m):
    return sum(_staff_month(r, m) for r in STAFF if r[5] == service)
def staff_cost(service, y):
    return sum(staff_cost_m(service, y * 12 + k) for k in range(12))

# Cleaning company, based on official rates: minimum wage EGP 8,500 a month from 1 Jan 2027 (National Wages
# Council) + 18.75% employer insurance + 30% company overhead & margin + 14% VAT ≈ EGP 15,000 for one full-time
# cleaner; office cleaned 3 half-days a week (52 hours a month at EGP 125 an hour, market rate) ≈ EGP 6,500.
MIN_WAGE_2027 = 8500
CLEANER_FT_EGP = round(MIN_WAGE_2027 * (1 + SI) * 1.30 * 1.14, -2)
CLEANER_OFFICE_EGP = 52 * 125
CLEANING_EGP = CLEANER_FT_EGP + CLEANER_OFFICE_EGP
# Monthly running costs (EGP): (item, EGP a month, start month index, source, V4 had)
OPEX_LINES = [  # v17 Opex sheet (17 Dec 2026) + the office, cars and social media & after-sales operations set by the founder
    ("Showroom rent — 6th October City", 10000, 0, "v17 (confirmed lease)", "EGP 10,000"),
    ("Warehouse rent (smaller or shared)", 15000, 0, "v17: budget limit 15,000", "USD 3,000"),
    ("Office rent", round(700000 / 12), 0, "Founder: EGP 700,000 a year", "USD 3,000"),
    ("Utilities, internet, phones (all sites)", 5000, 0, "v17", "USD 1,100"),
    ("Insurance — stock & premises", 5000, 0, "v17", "USD 200"),
    ("Admin, licences, ETA e-invoicing, bank charges", 5000, 0, "v17", "USD 600"),
    ("Social media operations (USD 5,000 a month)", 5000 * FX, 0,
     "Founder 19 Dec 2026: USD 5,000 a month", "—"),
    ("Company car: fuel, insurance, licences & maintenance", 15000, 0,
     "Estimate (comprehensive insurance ~3% of value a year)", "—"),
    ("Larger warehouse (from Year 3)", 15000, 24, "Volume growth (assumption)", "—"),
]
def opex_month_egp(m):
    return sum(v for _, v, st, *_ in OPEX_LINES if m >= st)
OPEX_FULL_EGP = sum(v for _, v, st, *_ in OPEX_LINES if st <= SEP)        # monthly, once both showrooms run
PREMISES_EGP = [sum(opex_month_egp(y * 12 + k) for k in range(12)) / 12 for y in range(5)]  # average a month
EGYPT_STAFF = [round(staff_cost(False, y)) for y in range(5)]
EGYPT_PREMISES = [round(sum(opex_month_egp(y * 12 + k) for k in range(12)) / FX) for y in range(5)]
OJO_MONTH_EGP = sum(v for n, v, st, *_ in OPEX_LINES if n.startswith("OjOMoney"))
EGYPT_OJO = [round(12 * OJO_MONTH_EGP / FX) for y in range(5)]                     # inside EGYPT_PREMISES
EGYPT_PREMISES_EX_OJO = [EGYPT_PREMISES[y] - EGYPT_OJO[y] for y in range(5)]
EGYPT_CORE_OPEX = [EGYPT_STAFF[y] + EGYPT_PREMISES[y] for y in range(5)]
STAFF_COST_TOTAL = [round(staff_cost(False, y) + staff_cost(True, y)) for y in range(5)]
def core_opex_m(m):
    return staff_cost_m(False, m) + opex_month_egp(m) / FX
MARKETING      = [60000, 100000, 100000, 120000, 150000]   # founder 18 Dec 2026; from Year 2 incl. TV, promotional products, outdoor
EXPORT_DESK    = [0, 24000, 30000, 30000, 36000]           # only in the export upside case
# Installation & after-sales: one outsourced contract with a service partner (no in-house technicians).
#  - installation EGP 12,500 per installed unit and delivery EGP 1,500 (v11; inside the per-order cost)
#  - monthly retainer: warranty handling with Vestwoods, call-outs, emergency response, reporting
#  - preventive-maintenance visits and paid call-outs at 70% of what NORCO charges the client
SERVICE_RETAINER_EGP = [40000, 50000, 60000, 75000, 90000]   # a month, grows with the installed base (estimate)
SERVICE_PARTNER_SHARE = 0.70
AMC_EGP = 4000
AMC_UPTAKE_CASH, AMC_UPTAKE_RETAIL = 0.20, 0.10
CALLOUT_EGP, CALLOUT_RATE = 1500, 0.05
SERVICE_RETAINER = [round(v * 12 / FX) for v in SERVICE_RETAINER_EGP]

SETUP = [  # one-time (item, USD, month index). Month 0 = January 2027; the capital-increase cost is paid Dec 2026.
    (f"Capital increase to EGP 2,000,000: lawyer & paperwork (EGP {LAWYER_EGP:,})", LAWYER_USD, 0),
    ("Factory, product & quality registrations (GOEIC)", 8000, 0),
    ("Rent deposits — warehouse & office (3 months)", round(3 * (15000 + 700000 / 12) / FX), 0),
    ("Warehouse racking, pallet truck & safety equipment", 10000, 0),
    ("Office furniture & computers", 25000, 0),                    # founder 18 Dec 2026
    ("Company car", 85000, 1),     # founder 25 Dec 2026: one vehicle, USD 85,000, bought in February 2027
    ("E-invoicing & IT set-up (CRM already owned)", 3000, 0),
    ("Display screens & demo systems (showrooms, exhibitions)", 10000, 1),
]
SETUP_TOTAL = sum(s[1] for s in SETUP)
def _svc(name): return any(w in name.lower() for w in ("van", "tools", "spare"))
CAPEX_LATER = [0, 10000, 20000, 25000, 10000]
DEPR_YEARS = 5

MARKETING_Y1 = [   # Year-1 marketing budget (USD) — channel plan: retail chains & electrical showrooms
    ("Display & demo units in partner branches (Raya Mega Stores, B.TECH flagships)", 20000),
    ("Co-op advertising with partners: catalogues, social posts, instalment campaigns", 10000),
    ("Digital ads sending buyers to partner branches: Meta + Google Arabic search (USD 800/mo)", 9600),
    ("Branch sales-staff training and sales incentives at partner chains", 8000),
    ("Point-of-sale material: AR/EN shelf talkers, standees, brochures", 5000),
    ("One Cairo energy exhibition (booth, demo system)", 4000),
    ("I LOCK dealer-network launch: dealer meetings and sample kits", 3400),
]
# From Year 2 the larger budgets (USD 100,000-150,000) add TV advertising, promotional products and outdoor, print & radio.
MARKETING_LATER_ADDS = ["TV advertising (summer power-cut campaign, incl. producing a 30-second ad)",
                        "Promotional products (branded power banks, caps, giveaways)",
                        "Outdoor, print and radio advertising around partner branches"]
assert sum(v for _, v in MARKETING_Y1) == MARKETING[0]
# Year-1 monthly marketing budget (USD), Jan-Dec 2027, by activity in MARKETING_Y1 order — timed to the Year-1 calendar:
# I LOCK launch Jan-Mar, first Raya / B.TECH displays from March, summer power-cut campaign May-Aug,
# roll-out with 3 containers a quarter in Sep-Oct, Cairo exhibition in October.
MARKETING_SHORT = ["Displays & demo units", "Co-op ads with partners", "Digital ads", "Staff training & incentives",
                   "Point-of-sale material", "Exhibition", "I LOCK dealer launch"]
MARKETING_MONTHLY_Y1 = [
    [0, 0, 2500, 2500, 2000, 1500, 1000, 1000, 4000, 3500, 1000, 1000],   # displays & demo units
    [0, 0, 500, 1000, 1500, 1500, 1500, 1000, 1000, 1000, 500, 500],      # co-op advertising
    [800] * 12,                                                         # digital ads
    [0, 0, 1000, 1000, 500, 500, 500, 500, 1500, 1500, 500, 500],         # training & incentives
    [0, 1500, 1000, 500, 500, 0, 0, 0, 1000, 500, 0, 0],                  # point-of-sale material
    [0, 0, 0, 0, 0, 0, 0, 0, 0, 4000, 0, 0],                              # exhibition
    [400, 1500, 1000, 0, 500, 0, 0, 0, 0, 0, 0, 0],                       # I LOCK dealer launch
]
for (_n, _v), _row in zip(MARKETING_Y1, MARKETING_MONTHLY_Y1):
    assert sum(_row) == _v and len(_row) == 12, _n
MARKETING_MONTH_TOTAL_Y1 = [sum(r[m] for r in MARKETING_MONTHLY_Y1) for m in range(12)]
assert sum(MARKETING_MONTH_TOTAL_Y1) == MARKETING[0]

def marketing_month(m):
    """Marketing spend in plan month m (0 = Jan 2027): Year 1 by the monthly plan, later years spread evenly."""
    return MARKETING_MONTH_TOTAL_Y1[m] if m < 12 else MARKETING[min(m // 12, 4)] / 12
MARKETING_KPI = [  # KPI, month 3, month 6, month 12
    ("Retail chains signed (Raya, B.TECH, others)", "3", "2", "1"),   # founder AR1 review
    ("Partner branches with a NORCO display", "5", "20", "50"),
    ("Electrical showrooms stocking NORCO (incl. I LOCK network)", "10", "30", "80"),
    ("Partner sales staff trained", "30", "120", "300"),
    ("Units sold a month (all channels)", "186", "186", "186"),
    ("Qualified consumer leads a month (sent to partner branches)", "60", "120", "250"),
    ("Cost per qualified lead (USD)", "≤ 15", "≤ 12", "≤ 10"),
]

# ============================================================ MONTHLY ENGINE
CATS = ["col_egypt", "col_export", "vat_recovered", "pay_supplier", "pay_import", "pay_variable",
        "opex_core", "opex_marketing", "opex_service", "opex_export", "service_rev",
        "capex", "tax", "investor_in", "dividends", "interest", "debt_repay"]

def simulate(exports=False, service=False, funding=None, dividends=True, sales=None, debt=None,
             wh_lag=WHOLESALE_LAG, price_factor=1.0, credit_from=CREDIT_FROM_YEAR, min_cash=80000, months=60):
    sales = EGY_SALES if sales is None else sales
    N = months + 12
    f = {c: [0.0] * N for c in CATS}
    sold = [0.0] * N; sold_cash_units = [0.0] * N; sold_ret_units = [0.0] * N
    exp_rev = {k: [0.0] * N for k in EXPORT}; exp_cost = {k: [0.0] * N for k in EXPORT}
    exp_ordered = {k: [0.0] * N for k in EXPORT}
    orders = order_plan(sales, months=months)

    def pay_cif(t, amount):
        if t // 12 >= credit_from:
            f["pay_supplier"][t - 2] -= CREDIT_DOWN * amount
            f["pay_supplier"][t] -= (1 - CREDIT_DOWN) * amount
        else:
            f["pay_supplier"][t] -= amount

    # ---- Egypt containers: arrive every two months; the January 2027 container is already paid by the founders
    for t in range(2, months + 2, 2):
        c = orders[t]
        if not c: continue
        pay_cif(t, c * CIF_PC)
        f["pay_import"][t] -= c * (IMPORT_PC + IMPORT_VAT_PC)
        for k in range(2):
            f["vat_recovered"][t + k] += c * IMPORT_VAT_PC / 2
    # ---- Egypt sales: Raya and retail pay cash; wholesale after 60 days
    for s in range(months):
        q = sales[s]; sold[s] = q
        sold_cash_units[s] = q * PC["units_cash"]; sold_ret_units[s] = q * PC["units_retail"]
        f["col_egypt"][s] += q * (PC["rev_cash"] + PC["rev_retail"]) * price_factor
        f["col_egypt"][s + wh_lag] += q * PC["rev_wholesale"] * price_factor
        f["pay_variable"][s] -= q * (VAR_COST_PC - PC["ojo_fee"])
        f["pay_variable"][s + wh_lag] -= q * PC["ojo_fee"] * price_factor     # sales commission paid when the sale is collected
    # ---- Exports (upside case only)
    if exports:
        for mkt, cfg in EXPORT.items():
            for t in export_months(mkt):
                exp_ordered[mkt][t] += 1
                pay_cif(t, CIF_PC); f["pay_supplier"][t] -= UAE_RUN_PC
                for lag, share in cfg["pay"].items():
                    f["col_export"][t + lag] += share * cfg["rev_pc"]
                exp_rev[mkt][t + cfg["rec"]] += cfg["rev_pc"]
                exp_cost[mkt][t + cfg["rec"]] += EXP_COST_PC
    # ---- Fixed costs
    for m in range(months):
        y = m // 12
        f["opex_core"][m] -= core_opex_m(m)
        f["opex_marketing"][m] -= marketing_month(m)
        if exports: f["opex_export"][m] -= EXPORT_DESK[y] / 12
    # ---- Set-up & later capex
    capex_y = [0.0] * 5; spare = 0.0; expensed = 0.0
    for name, amt, mm in SETUP:
        if _svc(name) and not service: continue
        f["capex"][mm] -= amt
        if "spare" in name.lower() or "deposit" in name.lower(): spare += amt
        elif "lawyer" in name.lower() or "registration" in name.lower(): expensed += amt
        else: capex_y[0] += amt
    for y in range(1, 5):
        amt = CAPEX_LATER[y] if service else CAPEX_LATER[y] * 0.4
        f["capex"][y * 12 + 2] -= amt; capex_y[y] += amt

    # ---- Annual P&L
    yr = lambda arr, y: sum(arr[y * 12:(y + 1) * 12])
    cont_sold = [yr(sold, y) for y in range(5)]
    P = {"cont_sold": cont_sold, "cont_ordered": [yr(orders, y) for y in range(5)], "orders": orders[:months],
         "units": [round(c * UNITS_PER_CONTAINER) for c in cont_sold]}
    for key in ("rev_cash", "rev_wholesale", "rev_retail", "net_revenue"):
        P[key] = [c * PC[key] * price_factor for c in cont_sold]
    P["landed_cogs"] = [c * PC["landed_cogs"] for c in cont_sold]
    P["install_delivery"] = [c * (PC["installation"] + PC["delivery"]) for c in cont_sold]
    P["aftersales_prov"] = [0.0] * 5
    P["ojo_fee"] = [c * PC["ojo_fee"] * price_factor for c in cont_sold]
    P["gross_contrib"] = [P["net_revenue"][y] - P["landed_cogs"][y] - P["install_delivery"][y]
                          - P["ojo_fee"][y] for y in range(5)]
    cum_cash = [sum(sold_cash_units[:y * 12]) for y in range(5)]
    cum_ret = [sum(sold_ret_units[:y * 12]) for y in range(5)]
    P["installed_base"] = [round(cum_cash[y] + cum_ret[y]) for y in range(5)]
    if service:
        P["amc_contracts"] = [round(AMC_UPTAKE_CASH * cum_cash[y] + AMC_UPTAKE_RETAIL * cum_ret[y]) for y in range(5)]
        P["service_rev"] = [(P["amc_contracts"][y] * AMC_EGP
                             + CALLOUT_RATE * (cum_cash[y] + cum_ret[y]) * CALLOUT_EGP) / FX for y in range(5)]
        P["service_cost"] = [SERVICE_RETAINER[y] + SERVICE_PARTNER_SHARE * P["service_rev"][y] for y in range(5)]
    else:
        P["amc_contracts"] = [0] * 5; P["service_rev"] = [0.0] * 5; P["service_cost"] = [0.0] * 5
    for y in range(5):
        for m in range(12):
            f["service_rev"][y * 12 + m] += P["service_rev"][y] / 12
            f["opex_service"][y * 12 + m] -= P["service_cost"][y] / 12
    P["one_off"] = [expensed, 0, 0, 0, 0]
    P["depreciation"] = [sum(capex_y[:y + 1]) / DEPR_YEARS for y in range(5)]
    P["capex"] = [capex_y[0] + spare + expensed] + capex_y[1:]
    P["egypt_staff"] = EGYPT_STAFF[:]; P["egypt_premises"] = EGYPT_PREMISES[:]
    P["egypt_opex"] = EGYPT_CORE_OPEX[:]; P["marketing"] = MARKETING[:]
    P["egypt_ebt"] = [P["gross_contrib"][y] + P["service_rev"][y] - EGYPT_CORE_OPEX[y] - MARKETING[y]
                      - P["service_cost"][y] - P["depreciation"][y] - P["one_off"][y] for y in range(5)]
    P["interest"] = [debt["amount"] * debt["rate"] if debt else 0.0 for y in range(5)]   # Option B: fixed annual return
    P["egypt_ebt"] = [P["egypt_ebt"][y] - P["interest"][y] for y in range(5)]
    # losses carried forward against later Egypt profits
    tax, carry = [], 0.0
    for e in P["egypt_ebt"]:
        base = e + carry
        if base < 0: carry = base; tax.append(0.0)
        else: carry = 0.0; tax.append(base * TAX_EGYPT)
    P["egypt_tax"] = tax
    P["egypt_np"] = [P["egypt_ebt"][y] - P["egypt_tax"][y] for y in range(5)]
    P["uae_markup"] = [c * MARKUP_PC for c in cont_sold]
    P["uae_inv_allow"] = [c * INV_ALLOW_PC for c in cont_sold]
    P["exp_rev"] = {k: [yr(exp_rev[k], y) for y in range(5)] for k in EXPORT}
    P["exp_cost"] = {k: [yr(exp_cost[k], y) for y in range(5)] for k in EXPORT}
    P["exp_cont"] = {k: [yr(exp_ordered[k], y) for y in range(5)] for k in EXPORT}
    P["exp_rev_total"] = [sum(P["exp_rev"][k][y] for k in EXPORT) for y in range(5)]
    P["exp_cost_total"] = [sum(P["exp_cost"][k][y] for k in EXPORT) for y in range(5)]
    P["exp_gp"] = [P["exp_rev_total"][y] - P["exp_cost_total"][y] for y in range(5)]
    P["export_desk"] = EXPORT_DESK[:] if exports else [0.0] * 5
    P["uae_ebt"] = [P["uae_markup"][y] + P["uae_inv_allow"][y] + P["exp_gp"][y] - P["export_desk"][y]
                    for y in range(5)]
    P["uae_tax"] = [max(e, 0) * TAX_UAE for e in P["uae_ebt"]]
    P["uae_np"] = [P["uae_ebt"][y] - P["uae_tax"][y] for y in range(5)]
    P["group_revenue"] = [P["net_revenue"][y] + P["exp_rev_total"][y] + P["service_rev"][y] for y in range(5)]
    P["group_ebt"] = [P["egypt_ebt"][y] + P["uae_ebt"][y] for y in range(5)]
    P["group_np"] = [P["egypt_np"][y] + P["uae_np"][y] for y in range(5)]

    for y in range(4):                                     # taxes paid April of the following year
        f["tax"][12 * (y + 1) + 3] -= P["egypt_tax"][y] + P["uae_tax"][y]
    if funding:
        for mm, amt in funding.get("schedule", [(funding.get("month", 0), funding["amount"])]):
            f["investor_in"][mm] += amt
    cash, c = [], 0.0; divs = [0.0] * 5
    for m in range(months):
        c += sum(f[k][m] for k in CATS if k != "dividends")
        if debt and m % 12 == 11:                            # Option B: 20% a year paid each December
            f["interest"][m] -= debt["amount"] * debt["rate"]; c -= debt["amount"] * debt["rate"]
            if m == debt.get("repay_month", 59):
                f["debt_repay"][m] -= debt["amount"]; c -= debt["amount"]
        if dividends and m % 12 == 11:                       # founder 18 Dec 2026: each year's profit paid in December
            y = m // 12                                      # of the same year, keeping min_cash plus the tax due next April
            d = max(0.0, min(P["group_np"][y], c - min_cash - P["egypt_tax"][y] - P["uae_tax"][y]))
            divs[y] = d; f["dividends"][m] -= d; c -= d
        cash.append(c)
    P["dividends_paid"] = divs
    return dict(f=f, cash=cash, P=P, months=months)

def lowest(cash, upto=36):
    lo = min(cash[:upto]); return lo, cash.index(lo) + 1

def roundup(x, step=50000):
    return int(math.ceil(x / step) * step)

def irr(cf):
    roots = np.roots(cf[::-1])
    real = [r.real for r in roots if abs(r.imag) < 1e-6 and r.real > 0]
    if not real: return float("nan")
    rate = min(real, key=lambda r: abs(r - 1.0)); return 1.0 / rate - 1.0

# ============================================================ THE INVESTMENT (shares only)
_raw = simulate(dividends=False)
_rawA = _raw
NEED_RAW, NEED_MONTH = lowest(_raw["cash"], 60)
NEED_RAW = -NEED_RAW
CONTINGENCY = 0.10
BUFFER = 150000
BUDGET_SIZED = roundup(NEED_RAW * (1 + CONTINGENCY) + BUFFER)   # what the cash plan alone would ask for
BUDGET = 500000                                                  # founder 25 Dec 2026: USD 500,000 for 30%
CASH_RESERVE = 80000                                             # founder 25 Dec 2026: always kept in the bank
# Founder 19 Dec 2026: USD 56,000 in December 2026 (shown in January 2027) and the rest in early February 2027.
INVEST_SCHEDULE = [(0, 56000), (1, BUDGET - 56000)]   # USD 56,000 in December 2026, the rest in early February 2027
FUNDING = dict(type="equity", amount=BUDGET, schedule=INVEST_SCHEDULE)
SIM = simulate(funding=FUNDING)
P_ = SIM["P"]
CASH_LOW, CASH_LOW_M = lowest(SIM["cash"], 60)
assert BUDGET >= CAPITAL_INCREASE_USD

_setup_main = sum(s[1] for s in SETUP if not _svc(s[0]))
_setup_svc = sum(s[1] for s in SETUP if _svc(s[0]))
USE_OF_FUNDS = [
    ["Set-up: capital-increase lawyer, registrations, deposits, warehouse, office furniture & computers, one company car", _setup_main],
    ["Registered capital increase to EGP 2,000,000 (paid in and kept in the company's bank account)", CAPITAL_INCREASE_USD],
    ["Working capital: paying each container in full on delivery in 2027 and the running costs",
     BUDGET - _setup_main - _setup_svc - CAPITAL_INCREASE_USD - CASH_RESERVE],
    ["Cash reserve always kept in the bank", CASH_RESERVE],
]
USE_OF_FUNDS = [(n, round(v)) for n, v in USE_OF_FUNDS]

# ---- Sales commission (founder 25 Dec 2026): 2.5% of B2B and B2C sales to the two sales executives
OJO_FEE_TOTAL = sum(P_["ojo_fee"])

# ---- Valuation (pre-money = value before the investor)
PRE_COST = FOUNDERS_INVESTED                                   # what the founders have put in
PRE_EARN = round(4 * P_["group_np"][1], -4)                    # 4x Year-2 profit after tax
def shares(pre):
    inv = BUDGET / (pre + BUDGET)
    return dict(pre=pre, inv=inv, founders=1 - inv)
SH = {"cost": shares(PRE_COST), "earn": shares(PRE_EARN), "rec": None}
SHARE_REC = 0.30                                               # investor: 30% for the investment (founder, 18 Dec 2026)
CAP_TABLE = [("Nour Al Agha / founding partner", 0.60), ("Mahmoud Sherif", 0.05), ("Mohamad Higazi", 0.05),
             ("New investor", SHARE_REC)]                      # founder 19 Dec 2026
assert abs(sum(v for _, v in CAP_TABLE) - 1) < 1e-9
PRE_REC = BUDGET / SHARE_REC - BUDGET                          # company value before, implied by 30% for the investment
SH["rec"] = dict(pre=PRE_REC, inv=SHARE_REC, founders=1 - SHARE_REC)
TERMINAL_MULTIPLE = 5

# Founder 25 Dec 2026: the investor earns at least 20% on the investment by the end of Year 1. Where 30% of the
# December 2027 payout falls short, the investor takes the 20% first and the partners share the rest of that payout.
INV_Y1_MIN_RETURN = 0.20
def investor_payouts(share, inv=BUDGET, P=P_, y1_min=True):
    divs = P["dividends_paid"]
    out = [share * d for d in divs]
    if y1_min: out[0] = max(out[0], min(INV_Y1_MIN_RETURN * inv, divs[0]))
    return out
def equity_returns(share, inv=BUDGET, P=P_):
    cf = [-inv] + investor_payouts(share, inv, P, y1_min=(abs(share - SHARE_REC) < 1e-9))   # paid each December
    exit_v = share * TERMINAL_MULTIPLE * P["group_np"][4]
    cf[5] += exit_v
    return dict(cf=cf, irr=irr(cf), moic=sum(cf[1:]) / inv, exit=exit_v, divs=sum(cf[1:]) - exit_v)
RET = {k: equity_returns(v["inv"]) for k, v in SH.items()}

PARTNERS_NOW = [  # registered shares (founder, 17 Dec 2026)
    ("Nour Al Agha / founding partner", 0.80),
    ("Mahmoud Sherif", 0.10),
    ("Mohamad Higazi", 0.10),
]

# aliases used by the build scripts
BUDGET_A, NEED_A_RAW, NEED_A_MONTH, BUFFER_A = BUDGET, NEED_RAW, NEED_MONTH, BUFFER
PA, SIM_A, RET_A, CASH_A_LOW, CASH_A_LOW_M = P_, SIM, RET, CASH_LOW, CASH_LOW_M
PRE_MONEY_COST, PRE_MONEY_EARN, PRE_MONEY_REC = PRE_COST, PRE_EARN, PRE_REC
SHARE_COST, SHARE_EARN = SH["cost"]["inv"], SH["earn"]["inv"]

# ---- Export upside (not in the base plan)
SIM_UP = simulate(exports=True, funding=FUNDING)
P_UP = SIM_UP["P"]
UP_NEED = -lowest(simulate(exports=True, dividends=False)["cash"], 60)[0]

# ============================================================ SENSITIVITY
def _price_sens():
    rows = []
    for cut in (0.0, 0.10, 0.20, 0.30):
        s = simulate(funding=FUNDING, price_factor=1 - cut)
        rows.append((cut, s["P"]["egypt_np"][1], sum(s["P"]["group_np"]), lowest(s["cash"], 60)[0]))
    return rows
def _volume_sens():
    rows = []
    for v in (0.8, 0.9, 1.0, 1.1):
        s = simulate(funding=FUNDING, sales=egypt_sales_plan(v))
        rows.append((v, s["P"]["egypt_np"][1], sum(s["P"]["group_np"]), lowest(s["cash"], 60)[0]))
    return rows
SENS_PRICE = _price_sens()
SENS_VOLUME = _volume_sens()
BREAKEVEN_PRICE_CUT = max(P_["egypt_ebt"][1], 0) / P_["net_revenue"][1]


# ============================================================ MARKET SIZE & MARKET SHARE
# Egypt battery market USD 727.96M in 2025, 18.4% a year to USD 4,341M by 2035 (Next Move Strategy Consulting, 2026).
# Egypt solar capacity 3.59 GW (2025) -> 4.28 GW (2026) -> 10.28 GW (2031) (Mordor Intelligence via ResearchAndMarkets).
# Egypt major home appliances USD 2.83B in 2026 (Mordor Intelligence) — the retail chains NORCO sells through.
BATTERY_MKT_2025 = 727.96e6
BATTERY_CAGR = 0.184
STORAGE_SHARE = 0.15            # assumption: lithium storage for homes & businesses as a share of the battery market
SOLAR_GW = {2025: 3.59, 2026: 4.28, 2031: 10.28}
MARKET = []
for _y in range(5):
    tam = BATTERY_MKT_2025 * (1 + BATTERY_CAGR) ** (2 + _y)
    sam = tam * STORAGE_SHARE
    MARKET.append(dict(year=2027 + _y, tam=tam, sam=sam, norco=P_["net_revenue"][_y],
                       share_sam=P_["net_revenue"][_y] / sam, share_tam=P_["net_revenue"][_y] / tam))

# ============================================================ MARKET PRICE RESEARCH (Egypt, Nov–Dec 2026)
MARKET_PRICES = [   # (class, product, capacity, EGP, seller, date)
    ("5 kWh battery", "Eastman ES51.2-100BS", "5.1 kWh", 45000, "Ultra Solar Egypt", "27 Nov 2026"),
    ("5 kWh battery", "Dyness DL5.0C", "5.12 kWh", 48235, "Ultra Solar Egypt", "27 Nov 2026"),
    ("5 kWh battery", "Felicity FLA48100", "5.12 kWh", 50200, "Ultra Solar Egypt", "27 Nov 2026"),
    ("5 kWh battery", "MUST LP16-48100", "5.12 kWh", 50650, "Ultra Solar Egypt", "27 Nov 2026"),
    ("5 kWh battery", "Delta LP48100", "4.8 kWh", 49500, "Solar Market Egypt", "Dec 2026"),
    ("5 kWh battery", "ETA 48V-100Ah", "4.8 kWh", 63000, "Power Shop EG", "Dec 2026"),
    ("10 kWh battery", "Felicity FLA48200", "10 kWh", 95260, "Ultra Solar Egypt", "27 Nov 2026"),
    ("10 kWh battery", "MUST LP16-48200", "10.24 kWh", 98950, "Ultra Solar Egypt", "27 Nov 2026"),
    ("10 kWh battery", "Dyness Powerbox G2", "10.24 kWh", 102355, "Ultra Solar Egypt", "27 Nov 2026"),
    ("10 kWh battery", "ETA 48V-200Ah", "9.6 kWh", 116000, "Power Shop EG", "Dec 2026"),
    ("15–16 kWh battery", "Felicity FLA48300", "15 kWh", 129500, "Ultra Solar Egypt", "27 Nov 2026"),
    ("15–16 kWh battery", "MUST LP21-48300", "15.36 kWh", 130000, "Ultra Solar Egypt", "27 Nov 2026"),
    ("15–16 kWh battery", "Felicity FLB48314", "16 kWh", 137000, "Ultra Solar Egypt", "27 Nov 2026"),
    ("Hybrid inverter 6–8 kW", "Hoymiles HIS-8L-G3S", "8 kW 1-ph", 57778, "Ultra Solar Egypt", "27 Nov 2026"),
    ("Hybrid inverter 6–8 kW", "MUST PH11-8KL1", "8 kW 1-ph", 78345, "Ultra Solar Egypt", "27 Nov 2026"),
    ("Hybrid inverter 20 kW", "Solis S6-EH3P20K-H", "20 kW 3-ph", 140556, "Ultra Solar Egypt", "27 Nov 2026"),
    ("Hybrid inverter 20 kW", "Felicity IVGM20KLP3G1", "20 kW 3-ph", 148000, "Ultra Solar Egypt", "27 Nov 2026"),
    ("Hybrid inverter 50 kW", "Solis S6-EH3P50K-H", "50 kW 3-ph", 327967, "Ultra Solar Egypt", "27 Nov 2026"),
]
INSTALL_DELIVERY_EGP = 14000
PRICE_COMPARE = [   # (NORCO model, class, NORCO cash-client EGP incl. 14% VAT, includes install?, market low, market high)
    ("VE51100L 5.12 kWh", "5 kWh battery", round(PRICES_2027_USD["VW002"][0] * FX * 1.14), True, 45000, 50650),
    ("VE51200L 10.24 kWh", "10 kWh battery", round(PRICES_2027_USD["VW003"][0] * FX * 1.14), True, 95260, 102355),
    ("VE51314L 16.07 kWh", "15–16 kWh battery", round(PRICES_2027_USD["VW004"][0] * FX * 1.14), True, 129500, 137000),
    ("HEH-S6KB3-LV 6 kW", "Hybrid inverter 6–8 kW", round(PRICES_2027_USD["VW006-01"][0] * FX * 1.14), True, 57778, 78345),
    ("VEH-T20KA3-LV 20 kW", "Hybrid inverter 20 kW", round(PRICES_2027_USD["VW005-01"][0] * FX * 1.14), True, 140556, 148000),
    ("S6-EH3P50K-H 50 kW (not in current order)", "Hybrid inverter 50 kW", round(PRICES_2027_USD["VW014"][0] * FX * 1.14), False, 327967, 327967),
]
def compare_ratio(row):
    norco = row[2] - (INSTALL_DELIVERY_EGP if row[3] else 0)
    mid = (row[4] + row[5]) / 2
    return norco, norco / mid

_ratios = [compare_ratio(r)[1] for r in PRICE_COMPARE if "6 kW" not in r[0]]
MARKET_RANGE = f"{min(_ratios):.1f}–{max(_ratios):.1f}×"

# ============================================================ PRICE LIST (founder, 25 Dec 2026; EGP at 65, before VAT)
PRICE_LIST = [  # founder's "New Price2027" sheet (25 Dec 2026), EGP at 65 before VAT: (code, product, spec, cash, wholesale, retail, in current order)
    ("VW002", "VE51100L", "5.12 kWh", round(PRICES_2027_USD["VW002"][0] * FX), round(PRICES_2027_USD["VW002"][1] * FX), round(PRICES_2027_USD["VW002"][2] * FX), True),
    ("VW003", "VE51200L", "10.24 kWh", round(PRICES_2027_USD["VW003"][0] * FX), round(PRICES_2027_USD["VW003"][1] * FX), round(PRICES_2027_USD["VW003"][2] * FX), True),
    ("VW004", "VE51314L", "16.07 kWh", round(PRICES_2027_USD["VW004"][0] * FX), round(PRICES_2027_USD["VW004"][1] * FX), round(PRICES_2027_USD["VW004"][2] * FX), True),
    ("VW005-01", "VEH-T20KA3-LV", "20kW / PV40kW", round(PRICES_2027_USD["VW005-01"][0] * FX), round(PRICES_2027_USD["VW005-01"][1] * FX), round(PRICES_2027_USD["VW005-01"][2] * FX), True),
    ("VW005-02", "VEH-T5KA3-LV", "5kW / PV10kW", round(PRICES_2027_USD["VW005-02"][0] * FX), round(PRICES_2027_USD["VW005-02"][1] * FX), round(PRICES_2027_USD["VW005-02"][2] * FX), False),
    ("VW005-03", "VEH-T6KA3-LV", "6kW / PV12kW", round(PRICES_2027_USD["VW005-03"][0] * FX), round(PRICES_2027_USD["VW005-03"][1] * FX), round(PRICES_2027_USD["VW005-03"][2] * FX), False),
    ("VW005-04", "VEH-T8KA3-LV", "8kW / PV16kW", round(PRICES_2027_USD["VW005-04"][0] * FX), round(PRICES_2027_USD["VW005-04"][1] * FX), round(PRICES_2027_USD["VW005-04"][2] * FX), False),
    ("VW005-05", "VEH-T10KA3-LV", "10kW / PV20kW", round(PRICES_2027_USD["VW005-05"][0] * FX), round(PRICES_2027_USD["VW005-05"][1] * FX), round(PRICES_2027_USD["VW005-05"][2] * FX), False),
    ("VW005-06", "VEH-T12KA3-LV", "12kW / PV24kW", round(PRICES_2027_USD["VW005-06"][0] * FX), round(PRICES_2027_USD["VW005-06"][1] * FX), round(PRICES_2027_USD["VW005-06"][2] * FX), False),
    ("VW005-07", "VEH-T15KA3-LV", "15kW / PV30kW", round(PRICES_2027_USD["VW005-07"][0] * FX), round(PRICES_2027_USD["VW005-07"][1] * FX), round(PRICES_2027_USD["VW005-07"][2] * FX), False),
    ("VW005-08", "VEH-T17KA3-LV", "17kW / PV34kW", round(PRICES_2027_USD["VW005-08"][0] * FX), round(PRICES_2027_USD["VW005-08"][1] * FX), round(PRICES_2027_USD["VW005-08"][2] * FX), False),
    ("VW006-01", "HEH-S6KB3-LV", "Hybrid 6kW", round(PRICES_2027_USD["VW006-01"][0] * FX), round(PRICES_2027_USD["VW006-01"][1] * FX), round(PRICES_2027_USD["VW006-01"][2] * FX), True),
    ("VW006-02", "HEH-S8KB3-LV", "Hybrid 8kW", round(PRICES_2027_USD["VW006-02"][0] * FX), round(PRICES_2027_USD["VW006-02"][1] * FX), round(PRICES_2027_USD["VW006-02"][2] * FX), False),
    ("VW006-03", "HEH-S10KB3-LV", "Hybrid 10kW", round(PRICES_2027_USD["VW006-03"][0] * FX), round(PRICES_2027_USD["VW006-03"][1] * FX), round(PRICES_2027_USD["VW006-03"][2] * FX), False),
    ("VW023-01", "VEH-S5KA3-LV", "Hybrid 5kW / PV10kW", round(PRICES_2027_USD["VW023-01"][0] * FX), round(PRICES_2027_USD["VW023-01"][1] * FX), round(PRICES_2027_USD["VW023-01"][2] * FX), False),
    ("VW023-02", "VEH-S6KA3-LV", "Hybrid 6kW / PV12kW", round(PRICES_2027_USD["VW023-02"][0] * FX), round(PRICES_2027_USD["VW023-02"][1] * FX), round(PRICES_2027_USD["VW023-02"][2] * FX), False),
    ("VW023-03", "VEH-S8KA3-LV", "Hybrid 8kW / PV16kW", round(PRICES_2027_USD["VW023-03"][0] * FX), round(PRICES_2027_USD["VW023-03"][1] * FX), round(PRICES_2027_USD["VW023-03"][2] * FX), False),
    ("VW007", "VEP500W", "RESCUBE 500W / 1kWh all-in-one", round(PRICES_2027_USD["VW007"][0] * FX), round(PRICES_2027_USD["VW007"][1] * FX), round(PRICES_2027_USD["VW007"][2] * FX), True),
    ("VW008", "VEP1K20", "RESCUBE 1kW / 2kWh all-in-one", round(PRICES_2027_USD["VW008"][0] * FX), round(PRICES_2027_USD["VW008"][1] * FX), round(PRICES_2027_USD["VW008"][2] * FX), True),
    ("VW009", "VCCU200-F05-SE", "64314, 20 kWh battery", round(PRICES_2027_USD["VW009"][0] * FX), round(PRICES_2027_USD["VW009"][1] * FX), round(PRICES_2027_USD["VW009"][2] * FX), False),
    ("VW011", "VEC64314SE (5~13)", "", round(PRICES_2027_USD["VW011"][0] * FX), round(PRICES_2027_USD["VW011"][1] * FX), round(PRICES_2027_USD["VW011"][2] * FX), False),
    ("VW012", "VEB 704-221KWh", "221 kWh", round(PRICES_2027_USD["VW012"][0] * FX), round(PRICES_2027_USD["VW012"][1] * FX), round(PRICES_2027_USD["VW012"][2] * FX), False),
    ("VW013", "VEB 832-261KWh", "261 kWh", round(PRICES_2027_USD["VW013"][0] * FX), round(PRICES_2027_USD["VW013"][1] * FX), round(PRICES_2027_USD["VW013"][2] * FX), False),
    ("VW014", "S6-EH3P50K-H", "50 kW", round(PRICES_2027_USD["VW014"][0] * FX), round(PRICES_2027_USD["VW014"][1] * FX), round(PRICES_2027_USD["VW014"][2] * FX), False),
    ("VW015", "S6-EH3P125K10-NV-YD-H", "125 kW", round(PRICES_2027_USD["VW015"][0] * FX), round(PRICES_2027_USD["VW015"][1] * FX), round(PRICES_2027_USD["VW015"][2] * FX), False),
    ("VW016", "Integrated power system", "36 kW", round(PRICES_2027_USD["VW016"][0] * FX), round(PRICES_2027_USD["VW016"][1] * FX), round(PRICES_2027_USD["VW016"][2] * FX), False),
    ("VW017", "GPS, Bluetooth, Gyro, LCD", "", round(PRICES_2027_USD["VW017"][0] * FX), round(PRICES_2027_USD["VW017"][1] * FX), round(PRICES_2027_USD["VW017"][2] * FX), False),
    ("VW018", "VT48100E", "48V 100Ah", round(PRICES_2027_USD["VW018"][0] * FX), round(PRICES_2027_USD["VW018"][1] * FX), round(PRICES_2027_USD["VW018"][2] * FX), False),
    ("VW019", "Outdoor cabinet-1", "", round(PRICES_2027_USD["VW019"][0] * FX), round(PRICES_2027_USD["VW019"][1] * FX), round(PRICES_2027_USD["VW019"][2] * FX), False),
    ("VW020", "Outdoor cabinet-2", "", round(PRICES_2027_USD["VW020"][0] * FX), round(PRICES_2027_USD["VW020"][1] * FX), round(PRICES_2027_USD["VW020"][2] * FX), False),
    ("VW021", "ZHS484KG-2", "4 kW", round(PRICES_2027_USD["VW021"][0] * FX), round(PRICES_2027_USD["VW021"][1] * FX), round(PRICES_2027_USD["VW021"][2] * FX), False),
    ("VW022", "ZHS483KG", "3 kW", round(PRICES_2027_USD["VW022"][0] * FX), round(PRICES_2027_USD["VW022"][1] * FX), round(PRICES_2027_USD["VW022"][2] * FX), False),
]
CHANNEL_MIX = [("Cash wholesale: retail chains & electrical showrooms", 0.65, 0.08),
               ("Wholesale (PDCs <=60 days)", 0.10, 0.12),
               ("NORCO retail (installed)", 0.25, 0.35)]


STAFF_PLAN = [(r, month_label(st), (f"USD {sal:,}" if cur == "USD" else f"EGP {sal:,}"), hc) for r, st, sal, cur, hc, *_ in STAFF]

BRAND = {
    "navy": "#0f2942", "teal": "#0f6e6a", "gold": "#c8892a",
    "blue": "#2a78d6", "aqua": "#1baf7a", "yellow": "#eda100", "orange": "#eb6834",
    "ink": "#1a1a19", "muted": "#5c5b57", "grid": "#e6e6e2", "surface": "#ffffff",
}

# ============================================================ SELF-CHECK
if __name__ == "__main__":
    assert abs(6 * ORD_V11["net_revenue"] - 10470749.67) < 2
    assert abs(CIF_PC + IMPORT_PC - ORD["landed_cogs"]) < 2
    k = lambda xs: [round(x / 1000) for x in xs]
    print("Founders invested:", FOUNDERS_INVESTED, [v for _, v in FOUNDERS_CAPITAL], "| first stock", FIRST_CONT)
    print("Sales Y:", [round(x, 1) for x in P_["cont_sold"]], "orders Y:", P_["cont_ordered"], "orders Y1:", P_["orders"][:12])
    print("Revenue (k):", k(P_["group_revenue"]), "5yr", round(sum(P_["group_revenue"]) / 1e6, 2), "M")
    print("Egypt EBT (k):", k(P_["egypt_ebt"]), "NP", k(P_["egypt_np"]), "| UAE NP (k):", k(P_["uae_np"]))
    print("Group NP (k):", k(P_["group_np"]), "5yr", round(sum(P_["group_np"]) / 1e6, 2), "M")
    print("Staff (k):", k(EGYPT_STAFF), "premises (k):", k(EGYPT_PREMISES), "setup", SETUP_TOTAL)
    print(f"Need {NEED_RAW:,.0f} (m{NEED_MONTH}) -> budget {BUDGET:,}; low cash {CASH_LOW:,.0f} m{CASH_LOW_M}")
    print("  Use of funds:", [(n[:30], v) for n, v in USE_OF_FUNDS])
    print(f"  Commission 5yr {OJO_FEE_TOTAL:,.0f}; landed/cont {LANDED_PO:,.0f} duty {DUTY_PO:,.0f} handling {HANDLING_PO:,.0f} VAT {IMPORT_VAT_PO:,.0f}; rev/cont {PC['net_revenue']:,.0f}")
    for key, s in SH.items():
        r = RET[key]; print(f"  [{key}] pre {s['pre']:,.0f} inv {s['inv']*100:.1f}% founders {s['founders']*100:.1f}%  IRR {r['irr']*100:.1f}% MOIC {r['moic']:.2f}")
    print("  dividends (k):", k(P_["dividends_paid"]), "cash YE (k):", k([SIM['cash'][12*y+11] for y in range(5)]))
    print("Upside exports: rev (k)", k(P_UP["group_revenue"]), "NP", k(P_UP["group_np"]), "need", round(UP_NEED))
    print("Price sens:", [(c, round(e), round(g), round(l)) for c, e, g, l in SENS_PRICE])
    print("Volume sens:", [(v, round(e), round(g), round(l)) for v, e, g, l in SENS_VOLUME])
    print("Breakeven price cut", round(BREAKEVEN_PRICE_CUT * 100, 1), "%")
    print("Cap table:", [(n[:14], round(v * 100, 1)) for n, v in CAP_TABLE])
    print("OK")

# ============================================================ PAYBACK (founder 18 Dec 2026: "full investment achieved by Year 4")
# The year in which NORCO Egypt's cumulative profit after tax first covers the investment.
def _payback_year(amount):
    run = 0.0
    for y, v in enumerate(PA["group_np"]):
        run += v
        if run >= amount:
            return y
    return None
PAYBACK_YEAR = _payback_year(BUDGET_A)                        # 0 = 2027
PAYBACK_TARGET_YEAR = 3                                       # founder: within the fourth year (2030)
CUM_NP = [sum(PA["group_np"][:y + 1]) for y in range(5)]
assert PAYBACK_YEAR is not None and PAYBACK_YEAR <= PAYBACK_TARGET_YEAR, "payback later than the founder's Year-4 target"

# Investor payback (founder 18 Dec 2026): the investor's share of profit after tax, paid out each December,
# must return the full investment by Year 4 and then earn a profit.
INV_CUM_RECEIPTS = [sum(RET_A["rec"]["cf"][1:y + 2]) for y in range(5)]    # cumulative to end of each year (2031 incl. exit)
INV_PAYOUTS = investor_payouts(SHARE_REC, BUDGET_A, PA)
INV_Y1_TOPUP = INV_PAYOUTS[0] - SHARE_REC * PA["dividends_paid"][0]      # taken from the partners' part of the 2027 payout
assert INV_PAYOUTS[0] >= INV_Y1_MIN_RETURN * BUDGET_A - 1, "investor below 20% in Year 1"
INV_CUM_PROFIT_SHARE = [sum(INV_PAYOUTS[:y + 1]) for y in range(5)]
INV_PAYBACK_YEAR = next(y for y in range(5) if INV_CUM_PROFIT_SHARE[y] >= BUDGET_A)
assert INV_PAYBACK_YEAR <= 3, "investor not repaid from profit share by Year 4"

# ============================================================ OPTION B (founder 21 Dec 2026): fixed 20% a year instead of shares
OPT_B_RATE = 0.20
OPT_B = simulate(funding=FUNDING, debt=dict(amount=BUDGET, rate=OPT_B_RATE, repay_month=59))
OPT_B_P = OPT_B["P"]
OPT_B_INTEREST = BUDGET * OPT_B_RATE
OPT_B_CF = [-BUDGET] + [OPT_B_INTEREST] * 4 + [OPT_B_INTEREST + BUDGET]
OPT_B_IRR = irr(OPT_B_CF)
OPT_B_MOIC = sum(OPT_B_CF[1:]) / BUDGET
OPT_B_LOW, OPT_B_LOW_M = lowest(OPT_B["cash"], 60)
OPT_A_CF = RET_A["rec"]["cf"]
OPT_A_CUM = [sum(OPT_A_CF[1:y + 2]) for y in range(5)]
OPT_B_CUM = [sum(OPT_B_CF[1:y + 2]) for y in range(5)]
OPT_A_STAKE_VALUE = RET_A["rec"]["exit"]
