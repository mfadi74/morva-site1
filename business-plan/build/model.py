# -*- coding: utf-8 -*-
"""
NORCO — Haier Energy / Vestwoods Investor Model  v9  (single source of truth)
==============================================================================
Built on the founder's information, in this order of precedence:
  1. v11 pricing & cost model (01/12/2026, FX 65): Egypt prices, landed cost build,
     channel mix, Egypt & UAE running costs, partner shares, 10% investor allowance.
  2. Founder's instructions (Dec 2026): OjOMoney partner at 12-15% (modelled 15%);
     first shipment purchased for ~USD 400,000; USD 57,000 customs & handling;
     Scenario A (full budget for equity) and Scenario B (10% at 6 months / 20% at 12
     months on the cost of orders).
  3. Earlier founder material (Business Plan V4, Investor Model V4, 5YR Financial
     Model V2): pre-operational investment (USD 14,517), export markets and their
     terms (Sudan 50% advance + 50% on delivery, Libya advance/LC, Algeria 100% LC),
     export gross margins (25% / 25% / 20%), supplier terms (Year 1 prepaid; from
     Month 13: 10% at PO + 90% at 3-month credit), readiness facts.
  4. Founder's instructions (9 Dec 2026): staffing (CEO USD 6,000, CFO 4,000, Sales & Operations Managers
     2,500 + Egypt team); first order USD 295,920 CIF + 35%; Egypt orders every 3 months (2 -> 4 containers);
     Sudan, Libya, Algeria from Year 2 at 2 containers every 3 months each.
  5. Founder's instructions (10 Dec 2026): receptionist EGP 18,000; 5th Settlement showroom manager
     EGP 22,000; first order USD 259,920 CIF Egypt + 35% and USD 73,000 customs & handling; USD 5,000-8,000
     to register the factory (GOEIC); itemised monthly running costs; the plan starts in February 2027.

Month 1 = February 2027. Plan years run February to January (Year 1 = Feb 2027 - Jan 2028). USD at FX 65 EGP/USD.
"""
import math
import numpy as np

# ============================================================ CORE INPUTS (v11)
FX = 65.0
TAX_EGYPT = 0.225
TAX_UAE = 0.09
YEARS = ["Year 1", "Year 2", "Year 3", "Year 4", "Year 5"]
YEAR_LABELS = ["Year 1 (Feb 27–Jan 28)", "Year 2 (Feb 28–Jan 29)", "Year 3 (Feb 29–Jan 30)",
               "Year 4 (Feb 30–Jan 31)", "Year 5 (Feb 31–Jan 32)"]
YEAR_SPANS = ["Feb 2027 – Jan 2028", "Feb 2028 – Jan 2029", "Feb 2029 – Jan 2030", "Feb 2030 – Jan 2031", "Feb 2031 – Jan 2032"]
PLAN_START = "February 2027"
MONTHS_Y1 = ["Feb-27", "Mar-27", "Apr-27", "May-27", "Jun-27", "Jul-27",
             "Aug-27", "Sep-27", "Oct-27", "Nov-27", "Dec-27", "Jan-28"]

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
CPO = CONTAINERS_PER_ORDER
PC = {k: v / CPO for k, v in ORD.items()}             # per container

# cash split of the landed cost (v11 Price Build): only CIF + Egypt import costs leave the group
CIF_PC        = 784491 / CPO                          # Vestwoods FOB + freight & insurance
IMPORT_PC     = 178231 / CPO                          # duty 8.77%, advance tax 1%, importer 2.5%, handling, UAE VAT 5%
IMPORT_VAT_PC = 0.14 * (1005129 + 88180) / CPO        # recoverable; paid at clearance, offset as sold
MARKUP_PC     = 120615.49 / CPO
INV_ALLOW_PC  = 80410 / CPO                           # 10% investor allowance inside the UAE price
UAE_RUN_PC    = 19612 / CPO                           # Haier line's 2.5% share of UAE running costs
VAR_COST_PC   = PC["installation"] + PC["delivery"] + PC["aftersales"]
CASH_OUT_PER_ORDER = 784491 + 178231
LANDED_PER_ORDER = ORD["landed_value"]
UAE_PRICE_FACTOR = 1.025 * 1.25                        # v11: UAE price = CIF x (1+2.5%) x (1+15%+10%)

# ============================================================ FOUNDERS' INVESTED CAPITAL
PRE_OP = [  # from Investor Model V4 'Pre-Op Investment' (already spent)
    ("Showroom renovation — 6th October City", "Jun 2026", "EGP 82,000", 1640, "Fit-out"),
    ("Showroom furniture & fittings", "Jun 2026", "EGP 85,000", 1700, "Fit-out"),
    ("Security cameras & CCTV", "Jun 2026", "EGP 7,500", 150, "Security"),
    ("Additional setup & equipment", "Jun 2026", "EGP 50,000", 1000, "Equipment"),
    ("Legal & licensing — Egypt company registration", "Jul 2025", "EGP 87,000", 1740, "Legal — Egypt"),
    ("Legal & licensing — import permits Egypt", "Jun 2026", "EGP 80,000", 1600, "Legal — Egypt"),
    ("UAE business licence — NOR CO General Trading", "2025–2026", "AED 15,000", 4084, "Legal — UAE"),
    ("Showroom rent — pre-operations (2 months)", "Jun–Jul 2026", "EGP 20,000", 400, "Rent"),
    ("Sales representative — 2 months pre-launch", "Jun–Jul 2026", "2 × USD 500", 1000, "Salaries"),
    ("Pre-launch trading stock (bought & sold in showroom)", "Jun–Jul 2026", "EGP 31,948.50", 603, "Inventory"),
    ("Company branding, logo & stationery", "2025", "USD 300", 300, "Marketing"),
    ("Corporate website — norcotrading.com", "2025", "USD 300", 300, "Marketing"),
]
PRE_OP_TOTAL = sum(r[3] for r in PRE_OP)                       # 14,517
FIRST_ORDER_CIF = 259920                                       # factory price CIF Egypt (PO NORCO-IC-2026-001), per founder 10/12/2026
FIRST_ORDER_UPLIFT = 0.35                                      # founder: +35% incl. UAE operating cost (v11 ≈ 1.025×1.25×1.05 UAE VAT = 34.5%)
FIRST_ORDER_UAE_PRICE = round(FIRST_ORDER_CIF * (1 + FIRST_ORDER_UPLIFT))   # 350,892
FIRST_ORDER_USD = FIRST_ORDER_CIF
FIRST_ORDER_CUSTOMS = 73000                                    # customs & handling (founder 10/12/2026)
FOUNDERS_INVESTED = PRE_OP_TOTAL + FIRST_ORDER_UAE_PRICE + FIRST_ORDER_CUSTOMS
FIRST_CONT = round(FIRST_ORDER_CIF / CIF_PC, 2)                # ~0.99 containers at current costs

# ============================================================ VOLUME PLAN
# Egypt (v11): one order every 2 months, building to 3 containers an order, then growing.
ORDER_INTERVAL = 3                   # founder: an order every 3 months, 2 -> 4 containers
EGY_PLAN = [FIRST_CONT, 2, 2, 2] + [3] * 4 + [3, 3, 4, 4] + [4] * 4 + [4] * 4
SELL_MONTHS = 4                      # each container sells over months 2-5 after ordering
WHOLESALE_LAG = 2                    # wholesale cheques within 60 days
CREDIT_FROM = 12                     # from Month 13: 10% at PO + 90% at 3-month credit (V4)

EXPORT = {   # containers per year; gross margin; receipt timing (months after order: share)
    "Sudan":   dict(cont=[0, 8, 8, 8, 8], gm=0.25, pay={2: 0.5, 3: 0.5}, rec=3,
                    terms="50% advance + 50% on delivery", first=12, offset=0),
    "Algeria": dict(cont=[0, 8, 8, 8, 8], gm=0.20, pay={1: 1.0}, rec=1,
                    terms="100% LC before shipment (FOB Jebel Ali)", first=12, offset=1),
    "Libya":   dict(cont=[0, 8, 8, 8, 8], gm=0.25, pay={1: 1.0}, rec=2,
                    terms="Advance / confirmed LC", first=12, offset=2),
}
EXP_COST_PC = CIF_PC * 1.025                          # CIF + UAE running-cost share
for _k, _v in EXPORT.items():
    _v["rev_pc"] = EXP_COST_PC / (1 - _v["gm"])

def export_months(mkt):
    """Order months (index) for each export container."""
    cfg = EXPORT[mkt]; out = []
    for y, n in enumerate(cfg["cont"]):          # n containers a year, shipped quarterly
        for q in range(4):
            out += [y * 12 + 3 * q + cfg.get("offset", 0)] * (n // 4 + (1 if q < n % 4 else 0))
    return out

# ============================================================ OPERATING COSTS (USD/yr)
SI = 0.1875                                                   # Egypt employer social insurance (v11), on EGP salaries
# role, start, monthly salary, currency, Y1..Y5 headcount, service team?
STAFF = [
    ("Chief Executive Officer (CEO)", "Feb-27", 6000, "USD", [1, 1, 1, 1, 1], False),
    ("Chief Financial Officer (CFO)", "Feb-27", 4000, "USD", [1, 1, 1, 1, 1], False),
    ("Sales Manager (Egypt & exports)", "Feb-27", 2500, "USD", [1, 1, 1, 1, 1], False),
    ("Operations Manager", "Feb-27", 2500, "USD", [1, 1, 1, 1, 1], False),
    ("Admin assistant", "Feb-27", 18000, "EGP", [1, 1, 1, 1, 1], False),
    ("Receptionist", "Feb-27", 18000, "EGP", [1, 1, 1, 1, 1], False),
    ("Showroom manager — 6th October", "Feb-27", 12000, "EGP", [1, 1, 1, 1, 1], False),
    ("Showroom manager — 5th Settlement", "Feb-27", 22000, "EGP", [1, 1, 1, 1, 1], False),
    ("Warehouse manager", "Feb-27", 15000, "EGP", [1, 1, 1, 1, 1], False),
    ("Sales executive", "Feb-27", 10000, "EGP", [2, 2, 3, 3, 4], False),
    ("Accountant (ETA e-invoicing, VAT)", "Feb-27", 15000, "EGP", [1, 1, 1, 2, 2], False),
    ("Office boy", "Feb-27", 6000, "EGP", [2, 2, 2, 2, 2], False),
    ("Service technician", "Feb-27", 15000, "EGP", [1, 2, 3, 4, 5], True),
    ("Service supervisor", "Feb-29", 25000, "EGP", [0, 0, 1, 1, 1], True),
]
def staff_cost(service, y):
    tot = 0.0
    for role, st, sal, cur, hc, svc in STAFF:
        if svc != service: continue
        tot += hc[y] * (sal * 12 if cur == "USD" else sal * (1 + SI) * 12 / FX)
    return tot
# Monthly running costs (EGP). Checked against v11 'Opex' and Investor Model V4 'Monthly P&L Year 1'.
# (item, EGP a month, from year index, source, V4 equivalent)
OPEX_LINES = [
    ("Showroom rent — 6th October City", 10000, 0, "Lease Jun 2026 – Jun 2028 (confirmed)", "EGP 10,000"),
    ("Showroom rent — 5th Settlement", 40000, 0, "v11 (to confirm when signed)", "USD 2,500"),
    ("Warehouse rent (300–400 sqm)", 30000, 0, "v11 (to confirm when signed)", "USD 3,000"),
    ("Office rent — 5th Settlement (management & admin)", 35000, 0, "V4 had a 100 sqm office; New Cairo market rate", "USD 3,000"),
    ("Electricity & water (all sites)", 12000, 0, "v11 utilities; V4 USD 700", "USD 700"),
    ("Internet & phones", 6000, 0, "V4 communication", "USD 400"),
    ("Insurance — stock & premises", 6000, 0, "v11", "USD 200"),
    ("External auditor & legal", 15000, 0, "v11 auditor EGP 10,000 + legal", "USD 1,000"),
    ("Licences, ETA e-invoicing, bank charges, government fees", 6000, 0, "v11", "USD 600"),
    ("Car & fuel (sales visits, transfers between sites)", 20000, 0, "V4 vehicles & fuel (unit delivery is in the price)", "USD 1,500"),
    ("Travel & business entertainment (Egypt)", 25000, 0, "V4", "USD 800"),
    ("Security & cleaning", 8000, 0, "Assumption", "—"),
    ("Office supplies, software & miscellaneous", 10000, 0, "V4 miscellaneous", "USD 500"),
    ("Alexandria point of sale — rent & running", 30000, 2, "Previous plan: Alexandria from Year 3", "—"),
    ("Second warehouse / larger space", 20000, 4, "Volume growth in Year 5", "—"),
]
PREMISES_EGP = [sum(v for _, v, fy, *_ in OPEX_LINES if fy <= y) for y in range(5)]
OPEX_MONTHLY_Y1_EGP = PREMISES_EGP[0]
EGYPT_STAFF = [round(staff_cost(False, y)) for y in range(5)]
EGYPT_PREMISES = [round(PREMISES_EGP[y] * 12 / FX) for y in range(5)]
EGYPT_CORE_OPEX = [EGYPT_STAFF[y] + EGYPT_PREMISES[y] for y in range(5)]
STAFF_COST_TOTAL = [round(staff_cost(False, y) + staff_cost(True, y)) for y in range(5)]
MARKETING      = [60000, 80000, 95000, 110000, 125000]     # marketing plan (incl. 2 exhibitions/yr)
EXPORT_DESK    = [0, 24000, 30000, 30000, 36000]           # export travel, samples, registrations (sales led by the Sales Manager)
# After-sales service unit (Scenario A "if feasible")
TECHS = STAFF[11][4]; SUPERVISOR = STAFF[12][4]
VANS = [1, 1, 1, 2, 2]; VAN_RUN_EGP = 10000
AMC_EGP = 4000                    # annual maintenance contract per installed system (ex-VAT)
AMC_UPTAKE_CASH, AMC_UPTAKE_RETAIL = 0.20, 0.10
CALLOUT_EGP, CALLOUT_RATE = 1500, 0.05
SERVICE_COST = [round(staff_cost(True, y) + VANS[y] * VAN_RUN_EGP * 12 / FX) for y in range(5)]

SETUP = [  # one-time, Year 1 (budget for work): (item, USD, month index)
    ("5th Settlement showroom & warehouse fit-out", 25000, 0),
    ("Rent deposits (3 months: 5th Settlement showroom, warehouse, office)", round(3 * (40000 + 30000 + 35000) / FX), 0),
    ("Factory registration in Egypt (GOEIC, Vestwoods)", 8000, 0),
    ("Office furniture & computers", 8000, 0),
    ("Warehouse racking, pallet truck & safety equipment", 10000, 0),
    ("IT, CRM & e-invoicing setup", 5000, 0),
    ("Display & demo systems (showrooms, exhibitions)", 10000, 1),
    ("Service van (used, light commercial)", 15000, 2),
    ("Technician tools & diagnostic kits", 5000, 2),
    ("Spare-parts starter stock", 20000, 3),
]
SETUP_TOTAL = sum(s[1] for s in SETUP)
def _svc(name): return any(w in name.lower() for w in ("van", "tools", "spare"))
CAPEX_LATER = [0, 10000, 20000, 25000, 10000]               # IT (Y2), Alexandria point of sale (Y3), 2nd van (Y4)
DEPR_YEARS = 5

MARKETING_Y1 = [   # Year-1 marketing budget (USD) — totals MARKETING[0]
    ("Exhibitions: 2 Cairo energy shows (booth, demo systems, travel)", 15000),
    ("Digital ads: Meta lead ads (USD 900/mo) + Google Arabic search (USD 300/mo)", 14400),
    ("Installer & dealer programme: training days, certification, starter kits", 8000),
    ("Showroom branding & point-of-sale: demo walls, AR/EN brochures (2 showrooms)", 7000),
    ("Content production: photography, Kling AI video, Canva kit, case studies", 6000),
    ("Key-account demos for multi-branch cash clients", 4800),
    ("PR & launch event (Haier Energy / Vestwoods co-branding)", 3000),
    ("WhatsApp Business API + CRM subscription", 1800),
]
assert sum(v for _, v in MARKETING_Y1) == MARKETING[0]
MARKETING_KPI = [  # KPI, month 3, month 6, month 12
    ("Instagram followers", "800", "1,500", "5,000"),
    ("Facebook followers", "1,200", "3,000", "8,000"),
    ("WhatsApp contacts in database", "500", "800", "3,000"),
    ("Qualified leads a month (all channels)", "60", "120", "250"),
    ("Certified installer partners", "10", "25", "60"),
    ("Active wholesale dealers", "5", "12", "25"),
    ("Multi-branch cash-client agreements", "2", "5", "10"),
    ("Cost per qualified lead (USD)", "≤ 15", "≤ 12", "≤ 10"),
]

# ============================================================ MONTHLY ENGINE
CATS = ["col_egypt", "col_export", "vat_recovered", "pay_supplier", "pay_import", "pay_variable",
        "opex_core", "opex_marketing", "opex_service", "opex_export", "service_rev",
        "capex", "tax", "partner_in", "investor_in", "investor_out", "dividends"]

def simulate(exports=True, service=True, setup=True, funding=None, dividends=True,
             egy_plan=EGY_PLAN, sell_months=SELL_MONTHS, wh_lag=WHOLESALE_LAG,
             price_factor=1.0, credit_from=CREDIT_FROM, min_cash=250000, months=60):
    N = months + 12
    f = {c: [0.0] * N for c in CATS}
    sold = [0.0] * N; sold_cash_units = [0.0] * N; sold_ret_units = [0.0] * N
    exp_rev = {k: [0.0] * N for k in EXPORT}; exp_cost = {k: [0.0] * N for k in EXPORT}
    ordered = [0.0] * N; exp_ordered = {k: [0.0] * N for k in EXPORT}

    def pay_cif(t, amount):
        if t >= credit_from:
            f["pay_supplier"][t] -= 0.10 * amount
            f["pay_supplier"][t + 3] -= 0.90 * amount
        else:
            f["pay_supplier"][t] -= amount

    # ---- Egypt
    for i, c in enumerate(egy_plan):
        t = ORDER_INTERVAL * i; ordered[t] += c
        first = (t == 0)
        if not first:                                     # first order: paid by founders (CIF + customs)
            pay_cif(t, c * CIF_PC)
            f["pay_import"][t + 2] -= c * (IMPORT_PC + IMPORT_VAT_PC)
            f["pay_supplier"][t] -= c * UAE_RUN_PC        # UAE overhead share for this line
        for k in range(sell_months):
            s = t + 2 + k; q = c / sell_months
            sold[s] += q
            sold_cash_units[s] += q * PC["units_cash"]; sold_ret_units[s] += q * PC["units_retail"]
            f["col_egypt"][s] += q * (PC["rev_cash"] + PC["rev_retail"]) * price_factor
            f["col_egypt"][s + wh_lag] += q * PC["rev_wholesale"] * price_factor
            f["pay_variable"][s] -= q * VAR_COST_PC
            if not first:
                f["vat_recovered"][s] += q * IMPORT_VAT_PC
    # ---- Exports (NOR CO UAE)
    if exports:
        for mkt, cfg in EXPORT.items():
            for t in export_months(mkt):
                exp_ordered[mkt][t] += 1
                pay_cif(t, CIF_PC)
                f["pay_supplier"][t] -= UAE_RUN_PC
                for lag, share in cfg["pay"].items():
                    f["col_export"][t + lag] += share * cfg["rev_pc"]
                exp_rev[mkt][t + cfg["rec"]] += cfg["rev_pc"]
                exp_cost[mkt][t + cfg["rec"]] += EXP_COST_PC
    # ---- Fixed costs
    for m in range(months):
        y = m // 12
        f["opex_core"][m] -= EGYPT_CORE_OPEX[y] / 12
        f["opex_marketing"][m] -= MARKETING[y] / 12
        if exports: f["opex_export"][m] -= EXPORT_DESK[y] / 12
        if service: f["opex_service"][m] -= SERVICE_COST[y] / 12
    # ---- Capex
    capex_y = [0.0] * 5; spare = 0.0
    if setup:
        for name, amt, mm in SETUP:
            svc_item = any(w in name.lower() for w in ("van", "tools", "spare"))
            if svc_item and not service:
                continue
            f["capex"][mm] -= amt
            if "spare" in name.lower(): spare += amt
            else: capex_y[0] += amt
    for y in range(1, 5):
        amt = CAPEX_LATER[y] if service else CAPEX_LATER[y] * 0.4
        f["capex"][y * 12 + 2] -= amt; capex_y[y] += amt

    # ---- Annual P&L
    yr = lambda arr, y: sum(arr[y * 12:(y + 1) * 12])
    cont_sold = [yr(sold, y) for y in range(5)]
    P = {"cont_sold": cont_sold, "cont_ordered": [yr(ordered, y) for y in range(5)],
         "units": [round(c * UNITS_PER_CONTAINER) for c in cont_sold]}
    for key in ("rev_cash", "rev_wholesale", "rev_retail", "net_revenue"):
        P[key] = [c * PC[key] * price_factor for c in cont_sold]
    P["landed_cogs"] = [c * PC["landed_cogs"] for c in cont_sold]
    P["install_delivery"] = [c * (PC["installation"] + PC["delivery"]) for c in cont_sold]
    P["aftersales_prov"] = [c * PC["aftersales"] for c in cont_sold]
    P["gross_contrib"] = [P["net_revenue"][y] - P["landed_cogs"][y] - P["install_delivery"][y]
                          - P["aftersales_prov"][y] for y in range(5)]
    cum_cash = [sum(sold_cash_units[:y * 12]) for y in range(5)]
    cum_ret = [sum(sold_ret_units[:y * 12]) for y in range(5)]
    P["installed_base"] = [round(cum_cash[y] + cum_ret[y]) for y in range(5)]
    if service:
        P["amc_contracts"] = [round(AMC_UPTAKE_CASH * cum_cash[y] + AMC_UPTAKE_RETAIL * cum_ret[y]) for y in range(5)]
        P["service_rev"] = [(P["amc_contracts"][y] * AMC_EGP
                             + CALLOUT_RATE * (cum_cash[y] + cum_ret[y]) * CALLOUT_EGP) / FX for y in range(5)]
        P["service_cost"] = SERVICE_COST[:]
    else:
        P["amc_contracts"] = [0] * 5; P["service_rev"] = [0.0] * 5; P["service_cost"] = [0.0] * 5
    for y in range(5):
        for m in range(12): f["service_rev"][y * 12 + m] += P["service_rev"][y] / 12
    P["depreciation"] = [sum(capex_y[:y + 1]) / DEPR_YEARS for y in range(5)]
    P["capex"] = [capex_y[0] + spare] + capex_y[1:]
    P["egypt_opex"] = EGYPT_CORE_OPEX[:]; P["marketing"] = MARKETING[:]
    P["egypt_ebt"] = [P["gross_contrib"][y] + P["service_rev"][y] - EGYPT_CORE_OPEX[y] - MARKETING[y]
                      - P["service_cost"][y] - P["depreciation"][y] for y in range(5)]
    P["egypt_tax"] = [max(e, 0) * TAX_EGYPT for e in P["egypt_ebt"]]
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
    fin = [0.0] * 5
    if funding and funding.get("type") == "tf":
        amt = funding["amount"]; rep = funding.get("repay_month", 60)
        for m in range(6, 61, 6):
            if m <= rep: fin[(m - 1) // 12] += amt * 0.10
    P["fin_cost"] = fin
    P["uae_ebt"] = [P["uae_markup"][y] + P["uae_inv_allow"][y] + P["exp_gp"][y] - P["export_desk"][y] - fin[y]
                    for y in range(5)]
    P["uae_tax"] = [max(e, 0) * TAX_UAE for e in P["uae_ebt"]]
    P["uae_np"] = [P["uae_ebt"][y] - P["uae_tax"][y] for y in range(5)]
    P["group_revenue"] = [P["net_revenue"][y] + P["exp_rev_total"][y] + P["service_rev"][y] for y in range(5)]
    P["group_ebt"] = [P["egypt_ebt"][y] + P["uae_ebt"][y] for y in range(5)]
    P["group_np"] = [P["egypt_np"][y] + P["uae_np"][y] for y in range(5)]

    for y in range(4):                                     # taxes paid April of the following year
        f["tax"][12 * (y + 1) + 3] -= P["egypt_tax"][y] + P["uae_tax"][y]
    if funding:
        amt = funding["amount"]
        f["investor_in"][funding.get("month", 0)] += amt
        f["partner_in"][0] += funding.get("partner", 0.0)
        if funding["type"] == "tf":
            rep = funding.get("repay_month", 60)
            for m in range(6, 61, 6):
                if m <= rep: f["investor_out"][m - 1] -= amt * 0.10
            if rep < 60: f["investor_out"][rep - 1] -= amt
    cash, c = [], 0.0; divs = [0.0] * 5
    for m in range(months):
        c += sum(f[k][m] for k in CATS if k != "dividends")
        if dividends and m % 12 == 4 and m >= 12:             # prior-year profit paid in May
            y = m // 12 - 1
            d = max(0.0, min(P["group_np"][y], c - min_cash))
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

# ============================================================ SCENARIO A — FULL BUDGET FOR EQUITY
_rawA = simulate(dividends=False)
NEED_A_RAW, NEED_A_MONTH = lowest(_rawA["cash"])
NEED_A_RAW = -NEED_A_RAW
CONTINGENCY = 0.10
BUFFER_A = 150000
BUDGET_A = roundup(NEED_A_RAW * (1 + CONTINGENCY) + BUFFER_A)
SIM_A = simulate(funding=dict(type="equity", amount=BUDGET_A, month=0))
PA = SIM_A["P"]
CASH_A_LOW, CASH_A_LOW_M = lowest(SIM_A["cash"], 60)

USE_OF_FUNDS = [
    ["Order working capital (Vestwoods, freight, Egypt duties; Year 1 prepaid)", 0],
    ["Showrooms, warehouse, office, IT, deposits & factory registration", sum(s[1] for s in SETUP if not _svc(s[0]))],
    ["After-sales unit: van, tools, spare-parts stock", sum(s[1] for s in SETUP if _svc(s[0]))],
    ["Marketing launch & first exhibition (first 6 months)", MARKETING[0] / 2],
    ["Operating runway (first 3 months: Egypt team, export desk, service team)",
     (EGYPT_CORE_OPEX[0] + EXPORT_DESK[0] + SERVICE_COST[0]) / 4],
    ["Contingency (10%) & safety cushion", 0],
]
USE_OF_FUNDS[0][1] = round(NEED_A_RAW) - sum(v for _, v in USE_OF_FUNDS[1:5])
USE_OF_FUNDS[-1][1] = BUDGET_A - round(NEED_A_RAW)
USE_OF_FUNDS = [(n, round(v)) for n, v in USE_OF_FUNDS]

GROUP_NP_Y2_A = PA["group_np"][1]
PRE_MONEY_COST = FOUNDERS_INVESTED                                 # what the founders have put in
PRE_MONEY_EARN = round(4 * GROUP_NP_Y2_A, -4)                      # 4x Year-2 project profit after tax
PRE_MONEY_REC = round((PRE_MONEY_COST + PRE_MONEY_EARN) / 2, -4)   # suggested: midpoint of the two
def share_for(pre, inv=BUDGET_A): return inv / (pre + inv)
SHARE_COST, SHARE_EARN, SHARE_REC = share_for(PRE_MONEY_COST), share_for(PRE_MONEY_EARN), share_for(PRE_MONEY_REC)
TERMINAL_MULTIPLE = 5

def equity_returns(share, inv=BUDGET_A, P=PA):
    divs = P["dividends_paid"]                                     # profit of year y paid in year y+1
    cf = [-inv] + [share * (divs[y - 1] if y >= 1 else 0) for y in range(5)]
    exit_v = share * TERMINAL_MULTIPLE * P["group_np"][4]
    cf[5] += exit_v
    return dict(cf=cf, irr=irr(cf), moic=sum(cf[1:]) / inv, exit=exit_v, divs=sum(cf[1:]) - exit_v)
RET_A = {k: equity_returns(s) for k, s in (("cost", SHARE_COST), ("earn", SHARE_EARN), ("rec", SHARE_REC))}

PARTNERS = [
    ("OjOMoney — runs all sales (12–15%, modelled 15%)", 0.15),
    ("Mahmoud Sherif", 0.10),
    ("Mohamad Higazi", 0.10),
    ("Nour Al Agha / founding partner", 0.65),
]

# ============================================================ SCENARIO B — ORDER FINANCE (10% / 6 months)
# The investor funds the cost of orders NORCO cannot cover from its own sales; the partners fund the
# one-time set-up. Return: 10% every 6 months (20% a year); capital returned at the end of Year 2.
_rawB = simulate(setup=False, dividends=False)
NEED_B_RAW, NEED_B_MONTH = lowest(_rawB["cash"])
NEED_B_RAW = -NEED_B_RAW
FACILITY_B = roundup(NEED_B_RAW * (1 + CONTINGENCY) + 100000)
REPAY_B = 24
SIM_B = simulate(setup=True, funding=dict(type="tf", amount=FACILITY_B, month=0, repay_month=REPAY_B,
                                          partner=SETUP_TOTAL))
PB = SIM_B["P"]
CASH_B_LOW, CASH_B_LOW_M = lowest(SIM_B["cash"], 60)
PARTNER_SETUP_B = SETUP_TOTAL
TF_RETURN_TOTAL = FACILITY_B * 0.10 * (REPAY_B // 6)
ORDER_COST_UAE = {"1 container": CIF_PC * UAE_PRICE_FACTOR + IMPORT_PC,
                  "1 order (3 containers)": 3 * (CIF_PC * UAE_PRICE_FACTOR + IMPORT_PC)}

# ============================================================ SENSITIVITY
def _price_sens():
    rows = []
    for cut in (0.0, 0.10, 0.20, 0.30):
        s = simulate(funding=dict(type="equity", amount=BUDGET_A), price_factor=1 - cut)
        rows.append((cut, s["P"]["egypt_np"][1], sum(s["P"]["group_np"]), lowest(s["cash"], 60)[0]))
    return rows
def _volume_sens():
    rows = []
    for v in (0.8, 0.9, 1.0, 1.1):
        plan = [EGY_PLAN[0]] + [c * v for c in EGY_PLAN[1:]]
        s = simulate(funding=dict(type="equity", amount=BUDGET_A), egy_plan=plan)
        rows.append((v, s["P"]["egypt_np"][1], sum(s["P"]["group_np"])))
    return rows
SENS_PRICE = _price_sens()
SENS_VOLUME = _volume_sens()
BREAKEVEN_PRICE_CUT = PA["egypt_ebt"][1] / PA["net_revenue"][1]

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
PRICE_COMPARE = [   # (NORCO model, class, NORCO cash-client EGP, includes install?, market low, market high)
    ("VE51100L 5.12 kWh", "5 kWh battery", 118000, True, 45000, 50650),
    ("VE51200L 10.24 kWh", "10 kWh battery", 176950, True, 95260, 102355),
    ("VE51314L 16.07 kWh", "15–16 kWh battery", 227450, True, 129500, 137000),
    ("HEH-S6KB3-LV 6 kW", "Hybrid inverter 6–8 kW", 76200, True, 57778, 78345),
    ("VEH-T20KA3-LV 20 kW", "Hybrid inverter 20 kW", 286850, True, 140556, 148000),
    ("S6-EH3P50K-H 50 kW (not in current order)", "Hybrid inverter 50 kW", 554000, False, 327967, 327967),
]
def compare_ratio(row):
    norco = row[2] - (INSTALL_DELIVERY_EGP if row[3] else 0)
    mid = (row[4] + row[5]) / 2
    return norco, norco / mid

# ============================================================ PRICE LIST (v11, EGP incl VAT)
PRICE_LIST = [
    ("VW002", "VE51100L", "5.12 kWh", 118000, 126900, 155750, "Yes", "Yes"),
    ("VW003", "VE51200L", "10.24 kWh", 176950, 190300, 233550, "Yes", "Yes"),
    ("VW004", "VE51314L", "16.07 kWh", 227450, 244600, 300150, "Yes", "Yes"),
    ("VW005-01", "VEH-T20KA3-LV", "20kW / PV40kW", 286850, 308500, 378600, "Yes", "Yes"),
    ("VW006-01", "HEH-S6KB3-LV", "Hybrid 6kW", 76200, 81950, 100550, "Yes", "Yes"),
    ("VW007", "VEP500W", "RESCUBE 0.5kW / 1kWh", 24350, 28400, 32100, "No", "Yes"),
    ("VW008", "VEP1K20", "RESCUBE 1kW / 2kWh", 52500, 58600, 69250, "No", "Yes"),
]
CHANNEL_MIX = [("Cash clients (multi-branch)", 0.65, 0.08),
               ("Wholesale (PDCs <=60 days)", 0.10, 0.12),
               ("NORCO retail (installed)", 0.25, 0.35)]

STAFF_PLAN = [(r, st, (f"USD {sal:,}" if cur == "USD" else f"EGP {sal:,}"), hc) for r, st, sal, cur, hc, _ in STAFF]

BRAND = {
    "navy": "#0f2942", "teal": "#0f6e6a", "gold": "#c8892a",
    "blue": "#2a78d6", "aqua": "#1baf7a", "yellow": "#eda100", "orange": "#eb6834",
    "ink": "#1a1a19", "muted": "#5c5b57", "grid": "#e6e6e2", "surface": "#ffffff",
}

# ============================================================ SELF-CHECK
if __name__ == "__main__":
    assert abs(6 * ORD["net_revenue"] - 10470749.67) < 2
    assert abs(6 * ORD["gross_contrib"] - 2231556.64) < 2
    assert abs((CIF_PC + IMPORT_PC + MARKUP_PC + INV_ALLOW_PC + UAE_RUN_PC) * 3 - ORD["landed_cogs"]) < 2
    k = lambda xs: [round(x / 1000) for x in xs]
    print("Founders invested:", PRE_OP_TOTAL, "+", FIRST_ORDER_UAE_PRICE, "+", FIRST_ORDER_CUSTOMS, "=",
          FOUNDERS_INVESTED, "| first order containers", FIRST_CONT)
    print("Egypt containers ordered", PA["cont_ordered"], "sold", [round(x, 1) for x in PA["cont_sold"]])
    for m in EXPORT:
        print(f"  {m:8s} cont {PA['exp_cont'][m]}  rev/cont {EXPORT[m]['rev_pc']:,.0f}  rev(k) {k(PA['exp_rev'][m])}")
    print("Group revenue (k):", k(PA["group_revenue"]), "5yr", round(sum(PA["group_revenue"]) / 1e6, 2), "M")
    print("Egypt NP (k):", k(PA["egypt_np"]), "| UAE NP (k):", k(PA["uae_np"]))
    print("Group NP (k):", k(PA["group_np"]), "5yr", round(sum(PA["group_np"]) / 1e6, 2), "M")
    print("Service rev (k):", k(PA["service_rev"]), "cost (k):", k(PA["service_cost"]), "AMC", PA["amc_contracts"])
    print(f"Scenario A: raw need {NEED_A_RAW:,.0f} (m{NEED_A_MONTH}) -> budget {BUDGET_A:,}; low cash {CASH_A_LOW:,.0f} m{CASH_A_LOW_M}")
    print("  Use of funds:", [(n[:28], v) for n, v in USE_OF_FUNDS])
    print(f"  Pre-money cost {PRE_MONEY_COST:,}  earn {PRE_MONEY_EARN:,}  rec {PRE_MONEY_REC:,}")
    for key, s in (("cost", SHARE_COST), ("earn", SHARE_EARN), ("rec", SHARE_REC)):
        r = RET_A[key]; print(f"  share[{key}] {s*100:.1f}%  IRR {r['irr']*100:.1f}%  MOIC {r['moic']:.2f}x")
    print("  dividends paid (k):", k(PA["dividends_paid"]), "cash YE (k):", k([SIM_A['cash'][12*y+11] for y in range(5)]))
    print(f"Scenario B: raw need {NEED_B_RAW:,.0f} (m{NEED_B_MONTH}) -> facility {FACILITY_B:,}; low {CASH_B_LOW:,.0f} m{CASH_B_LOW_M}; return {TF_RETURN_TOTAL:,}")
    print("  Group NP B (k):", k(PB["group_np"]))
    print("Price sens:", [(c, round(e), round(g), round(l)) for c, e, g, l in SENS_PRICE])
    print("Breakeven price cut (Egypt Y2):", round(BREAKEVEN_PRICE_CUT * 100, 1), "%")
    print("Volume sens:", [(v, round(e), round(g)) for v, e, g in SENS_VOLUME])
    for r in PRICE_COMPARE: print("  compare", r[0], [round(x, 2) for x in compare_ratio(r)])
    print("OK")
