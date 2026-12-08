# -*- coding: utf-8 -*-
"""
NORCO — Vestwoods / Haier Energy Investor Model  (v12, single source of truth)
================================================================================
Rebuilt on the founder's v11 pricing & cost model
(NORCO_Egypt_HaierEnergy_Pricing_Cost_Model_v11.xlsx, FX 65, 01/12/2026).

Business: NORCO distributes Vestwoods (Haier Energy) lithium battery storage in
Egypt through three channels — cash clients (multi-branch, cash on receipt),
wholesale (PDCs <=60 days) and NORCO retail showrooms (installed).

Two legal entities:
  * NORCO General Trading L.L.C. (UAE, Meydan Free Zone) — imports from Vestwoods,
    sells to NORCO Egypt at CIF x 1.15 (15% UAE markup) with a 10% working-capital
    return and UAE running costs baked into the landed price.
  * NORCO Egypt — sells to the three channels; residual net profit is shared by
    the operating partners.

This model is denominated in USD at the planning FX of 65 EGP/USD, and ties 1:1
to the v11 "Annual Plan" sheet at steady state (6 orders/year).

NB on the two investor offers in this document:
  * EQUITY  (Option A): a permanent ownership share of NORCO Egypt.
  * TRADE-FINANCE / PROFIT-SHARE (Option B, "Rashed Al Yafi" style): funds the
    import orders and earns 10% on capital at 6 months or 20% at 12 months, with
    capital returned each cycle. This is the model's existing working-capital
    mechanism, offered to the investor as a lower-risk, self-liquidating path.
"""

import numpy as np

# ============================================================ CORE INPUTS (v11)
FX = 65.0                      # EGP per USD (planning rate, FX buffer)
TAX_EGYPT = 0.225              # Egypt corporate income tax (not in v11; added here)
TAX_UAE = 0.09                 # UAE corporate tax (conservative; Meydan FZ qualifying income may be 0%)

ORDERS_PER_YEAR_SS = 6         # steady state: one order every 2 months
UNITS_PER_ORDER = 1116         # 3 containers x 372 units
CONTAINERS_PER_ORDER = 3

UAE_MARKUP = 0.15              # NOR CO UAE markup on CIF
UAE_INVESTOR_RETURN = 0.10     # working-capital return baked into UAE price (per 6-mo cycle)
INVESTOR_CYCLE_MONTHS = 6

# ---- steady-state per-ORDER economics, taken verbatim from v11 "Annual Plan" --
ORD = {
    "units":            1116.0,
    "units_cash":        725.4,
    "units_wholesale":   111.6,
    "units_retail":      279.0,
    "rev_cash":      1042526.32,
    "rev_wholesale":  173539.68,
    "rev_retail":     529058.95,
    "net_revenue":   1745124.95,
    "landed_cogs":   1183360.43,
    "installation":   145384.62,
    "delivery":        18276.92,
    "aftersales":      26176.87,
    "gross_contrib":  371926.11,
    "egypt_opex_2mo":   9767.31,   # time-based (annual opex / 6)
    "egypt_np_pretax": 362158.80,
    "uae_markup":     120615.49,
    "group_pretax":   482774.29,
    "landed_value":  1183360.43,   # == investor capital deployed per order
    "investor_payout_6mo": 1301696.47,  # capital + 10%
}

# annual fixed costs (USD, FX 65)
EGYPT_OPEX_ANNUAL_SS = 3809250 / FX     # = 58,603.85  (v11 Opex sheet)
UAE_OPEX_ANNUAL      = 957010 / 3.6725  # = 260,588 all lines (v11 UAE Opex); Haier carries 2.5% of CIF

# ===================================================== CASH COMPONENTS (v11 Price Build)
# Of each order's USD 1,183,360 landed cost, only part is cash leaving the group:
#   CIF (Vestwoods FOB + freight)            784,491  paid when the order is placed
#   Egypt import costs (duty 8.77%, advance tax, importer commission, handling, UAE VAT)
#                                            178,231  paid at clearance (~month 2)
#   Inside the group (NOR CO UAE price):     220,638  = 15% markup 120,615 + 10% investor
#                                                       allowance 80,410 + 2.5% UAE costs 19,612
CPO = CONTAINERS_PER_ORDER
PC = {k: v / CPO for k, v in ORD.items()}            # per-container economics
CIF_PC        = 784491 / CPO
IMPORT_PC     = 178231 / CPO
IMPORT_VAT_PC = 0.14 * (1005129 + 88180) / CPO       # 14% on customs value + duty; recovered as sold
MARKUP_PC     = 120615.49 / CPO
INV_ALLOW_PC  = 80410 / CPO                          # 10% investor allowance inside the UAE price
UAE_RUN_PC    = 19612 / CPO                          # Haier line's share of UAE running costs
UNITS_PER_CONTAINER = UNITS_PER_ORDER // CPO         # 372
VAR_COST_PC   = PC["installation"] + PC["delivery"] + PC["aftersales"]

# ===================================================== ORDER PLAN (containers per order)
# One order every 2 months. Year 1 starts with the single container already paid for
# (~USD 400k, PO NORCO-IC-2026-001) and builds to 3 containers an order; then grows.
YEARS = ["Year 1", "Year 2", "Year 3", "Year 4", "Year 5"]
ORDER_PLAN = [1, 1, 2, 2, 3, 3] + [3] * 6 + [3, 4] * 3 + [4] * 6 + [4, 5] * 3
SELL_MONTHS = 4          # each container sells over months 2-5 after ordering (v11: 100% within its 6-month cycle)
WHOLESALE_LAG = 2        # wholesale cheques clear within 60 days
FIRST_ORDER_USD = 400000

def simulate(plan=ORDER_PLAN, sell_months=SELL_MONTHS, wholesale_lag=WHOLESALE_LAG,
             tf_capital=0.0, pay_dividends=False, months=60):
    """Month-by-month group cash (Egypt + Haier line of NOR CO UAE)."""
    N = months + 12
    flow = [0.0] * N; sold = [0.0] * N; ordered = [0.0] * N
    for i, c in enumerate(plan):
        t = 2 * i; ordered[t] += c
        if t > 0:                                   # first order already paid by NORCO
            flow[t] -= c * CIF_PC
        flow[t] -= c * UAE_RUN_PC                   # Haier line's share of UAE running costs
        flow[t + 2] -= c * (IMPORT_PC + IMPORT_VAT_PC)
        for k in range(sell_months):
            s = t + 2 + k; f = c / sell_months
            sold[s] += f
            flow[s] += f * (PC["rev_cash"] + PC["rev_retail"] - VAR_COST_PC + IMPORT_VAT_PC)
            flow[s + wholesale_lag] += f * PC["rev_wholesale"]
    for m in range(months):
        flow[m] -= EGYPT_OPEX[m // 12] / 12
    return flow, sold, ordered

EGYPT_OPEX = [52000, 59000, 72000, 86000, 100000]    # lean v11 team, growing with footprint

_flow0, SOLD_M, ORDERED_M = simulate()
CONT_SOLD    = [round(sum(SOLD_M[y*12:(y+1)*12]), 2) for y in range(5)]
CONT_ORDERED = [sum(ORDERED_M[y*12:(y+1)*12]) for y in range(5)]
ORDERS = [c / CPO for c in CONT_ORDERED]              # in 3-container order equivalents: 4,6,7,8,9
UNITS  = [round(c * UNITS_PER_CONTAINER) for c in CONT_SOLD]

def _ann(per_container):
    return [round(c * per_container, 0) for c in CONT_SOLD]

# ---- Egypt P&L (USD, revenue when sold) -----------------------------------
REV_CASH      = _ann(PC["rev_cash"])
REV_WHOLESALE = _ann(PC["rev_wholesale"])
REV_RETAIL    = _ann(PC["rev_retail"])
REV           = _ann(PC["net_revenue"])
COGS          = _ann(PC["landed_cogs"])
INSTALL       = _ann(PC["installation"])
DELIVERY      = _ann(PC["delivery"])
AFTERSALES    = _ann(PC["aftersales"])
GROSS_CONTRIB = _ann(PC["gross_contrib"])
EGYPT_EBT  = [round(GROSS_CONTRIB[i] - EGYPT_OPEX[i], 0) for i in range(5)]
EGYPT_TAX  = [round(max(EGYPT_EBT[i], 0) * TAX_EGYPT, 0) for i in range(5)]
EGYPT_NP   = [round(EGYPT_EBT[i] - EGYPT_TAX[i], 0) for i in range(5)]
EGYPT_NET_MARGIN = [EGYPT_NP[i] / REV[i] for i in range(5)]

# ===================================================== FUNDING NEED (from the cash curve)
def _lowest(flow, upto=36):
    c, lo, lom = 0.0, 0.0, 0
    for m in range(upto):
        c += flow[m]
        if c < lo: lo, lom = c, m
    return lo, lom

FUNDING_NEED_BASE, FUNDING_NEED_MONTH = _lowest(_flow0)
FUNDING_NEED_BASE = round(-FUNDING_NEED_BASE, -3)                      # ~617k
STRESS_PLAN = [1, 1, 1, 2, 2, 2] + ORDER_PLAN[6:]                      # smaller Y1 orders if sales are slow
FUNDING_NEED_STRESS = round(-_lowest(simulate(STRESS_PLAN, 6, 3)[0])[0], -3)   # slow sales, 90-day cheques

RAISE_T1   = 750000           # tranche 1, at signing
RAISE_T2   = 250000           # tranche 2, month 6 (before the month-9 low point)
RAISE_T2_MONTH = 6
RAISE      = RAISE_T1 + RAISE_T2   # USD 1.0M in total
LANDED_PER_ORDER = ORD["landed_value"]
CASH_OUT_PER_ORDER = 784491 + 178231                  # 962,722 actually leaves the group

# ---- UAE entity (Haier Energy line) ---------------------------------------
# NOR CO UAE earns the 15% markup and collects the 10% investor allowance inside its
# price. It pays the trade-finance investor only on money actually used (base case:
# USD 1.0M at 20%/yr). The 2.5% UAE-cost recovery covers the Haier line's share of
# UAE overhead (v11 Inputs B71), so it nets to zero here.
FIN_COST = [RAISE_T1 * 0.20 + RAISE_T2 * 0.10] + [RAISE * 0.20] * 4
UAE_MARKUP_EARNED = _ann(MARKUP_PC)
UAE_INV_ALLOW     = _ann(INV_ALLOW_PC)
UAE_RUN_RECOVERY  = _ann(UAE_RUN_PC)
UAE_OPEX          = UAE_RUN_RECOVERY                   # Haier line's share of UAE costs
UAE_EBT  = [round(UAE_MARKUP_EARNED[i] + UAE_INV_ALLOW[i] - FIN_COST[i], 0) for i in range(5)]
UAE_TAX  = [round(max(UAE_EBT[i], 0) * TAX_UAE, 0) for i in range(5)]
UAE_NP   = [round(UAE_EBT[i] - UAE_TAX[i], 0) for i in range(5)]

GROUP_NP  = [EGYPT_NP[i] + UAE_NP[i] for i in range(5)]
GROUP_EBT = [EGYPT_EBT[i] + UAE_EBT[i] for i in range(5)]
REV_5YR   = sum(REV); NP_5YR = sum(EGYPT_NP); GROUP_5YR = sum(GROUP_NP)

# ---- Group cash with the USD 750k raise, taxes and profit distributions ----
MIN_CASH = 250000
def cash_plan():
    flow, _, _ = simulate()
    flow = flow[:60]
    flow[0] += RAISE_T1
    flow[RAISE_T2_MONTH] += RAISE_T2
    for m in range(6, 60, 6):
        flow[m] -= RAISE_T1 * 0.10                      # 10% every 6 months to the investor
        if m > RAISE_T2_MONTH:
            flow[m] -= RAISE_T2 * 0.10
    tax_m = {12*(y+1)+3: EGYPT_TAX[y] + UAE_TAX[y] for y in range(4)}
    div_m = {12*(y+1)+4: y for y in range(4)}           # prior-year profit paid in month 5 of next year
    cash, c, divs = [], 0.0, [0.0]*5
    for m in range(60):
        c += flow[m] - tax_m.get(m, 0.0)
        if m in div_m:
            y = div_m[m]; d = max(0.0, min(GROUP_NP[y], c - MIN_CASH))
            divs[y] = round(d); c -= d
        cash.append(c)
    return cash, divs
CASH_M, DIVIDENDS_PAID = cash_plan()                   # DIVIDENDS_PAID[y] = profit of year y paid out in year y+1
CASH_YEAR_END = [round(CASH_M[12*y+11]) for y in range(5)]
CASH_LOW = round(min(CASH_M)); CASH_LOW_MONTH = CASH_M.index(min(CASH_M)) + 1
TF_REPAY_FROM = next((y+1 for y in range(5) if CASH_YEAR_END[y] > RAISE + MIN_CASH), None)

# ===================================================== OWNERSHIP / PARTNERS
# v11 partner shares of Egypt net profit were 20/10/10/60. Per the founder,
# OjOMoney moves to 15% (it runs all sales); the 5% released goes to the
# founding/majority holder. These are the pre-(new-investment) equity holders.
PARTNERS = [
    ("OjOMoney — runs all sales (revised to 15%)", 0.15),
    ("Mahmoud Sherif", 0.10),
    ("Mohamad Higazi", 0.10),
    ("Nour Al Agha / founding partner", 0.65),
]
assert abs(sum(p[1] for p in PARTNERS) - 1.0) < 1e-9

def partner_profit(share):
    """Partner's share of Egypt net profit (after tax) across the 5 years."""
    return [round(EGYPT_NP[i] * share, 0) for i in range(5)]

# ===================================================== INVESTOR — OPTION A (EQUITY)
# Illustrative post-money valuation of NORCO Egypt at ~5x its Year-2 after-tax profit.
VAL_MULTIPLES = [4, 5, 6]
GROUP_NP_SS = EGYPT_NP[1]                               # NORCO Egypt, Year 2 (full run-rate)
VALUATION_POST = round(5 * GROUP_NP_SS, -5)
EQUITY_TICKETS = [500000, 750000, 1000000]
def equity_pct(amount):      return amount / VALUATION_POST
TERMINAL_MULTIPLE = 5                                   # x Year-5 after-tax profit

def equity_return(amount):
    """IRR/MOIC for an equity ticket: share of Egypt after-tax profit each year
    (100% payout), plus sale of the stake at 5x Year-5 profit."""
    pct = amount / VALUATION_POST
    div = [0.0] + [round(EGYPT_NP[i] * pct, 0) for i in range(5)]
    terminal = round(EGYPT_NP[4] * TERMINAL_MULTIPLE * pct, 0)
    cf = [-amount, div[1], div[2], div[3], div[4], div[5] + terminal]
    irr = _irr(cf)
    moic = sum(max(x, 0) for x in cf[1:]) / amount
    return {"pct": pct, "div": div, "terminal": terminal, "cf": cf, "irr": irr, "moic": moic}

def _irr(cf):
    roots = np.roots(cf[::-1])
    real = [r.real for r in roots if abs(r.imag) < 1e-6 and r.real > 0]
    if not real:
        return float("nan")
    rate = min(real, key=lambda r: abs(r - 1.0))
    return 1.0 / rate - 1.0

# ===================================================== INVESTOR — OPTION B (TRADE FINANCE)
# "Rashed Al Yafi" style: fund the import orders; 10% on capital at 6 months,
# 20% at 12 months, capital returned at the end of each cycle (or rolled).
TF_RATE_6MO = 0.10
TF_RATE_12MO = 0.20
TF_TICKETS = [250000, 500000, 750000, 1000000]
def tf_return(amount):
    return {"amount": amount, "r6": round(amount * TF_RATE_6MO, 0), "r12": round(amount * TF_RATE_12MO, 0)}

# ===================================================== PRICE LIST (v11, EGP incl VAT)
# code, product, spec, cash(EGP), wholesale(EGP), retail(EGP), installed, in_order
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
               ("NORCO retail (installed)", 0.25, 0.35)]   # name, unit share, margin/premium

# ===================================================== COMPETITIVE SET
BATTERY_COMPETITORS = [
    ("Vestwoods (NORCO)", "VE51100L 5.12 kWh", 1815, 5.12, "Haier-backed; Cairo service + installed", "Challenger, installed & serviced"),
    ("Pylontech", "US5000 4.8 kWh", 1850, 4.8, "Tier-1; box only", "Premium, no local install"),
    ("Huawei", "LUNA2000-5 5 kWh", 2300, 5.0, "Tier-1 premium", "Premium, bundled only"),
    ("Deye", "SE-G5.1 5.12 kWh", 1550, 5.12, "Mid-tier; box only", "Price-led, no service"),
    ("Growatt", "ARK 5.12 kWh", 1600, 5.12, "Mid-tier; box only", "Price-led, no service"),
    ("Grey-market imports", "unbranded 5.12 kWh", 1150, 5.12, "None", "No warranty, no service"),
]
# Vestwoods price above: cash-client installed EGP 118,000 / 65 = ~1,815 USD incl. VAT & install

# ===================================================== BRAND
BRAND = {
    "navy": "#0f2942", "teal": "#0f6e6a", "gold": "#c8892a",
    "blue": "#2a78d6", "aqua": "#1baf7a", "yellow": "#eda100", "orange": "#eb6834",
    "ink": "#1a1a19", "muted": "#5c5b57", "grid": "#e6e6e2", "surface": "#ffffff",
}

# ===================================================== SELF-CHECK
if __name__ == "__main__":
    # per-order economics tie to the v11 Annual Plan (6 orders/yr)
    assert abs(6 * ORD["net_revenue"] - 10470749.67) < 2
    assert abs(6 * ORD["gross_contrib"] - 2231556.64) < 2
    assert abs(CIF_PC*3 + IMPORT_PC*3 + MARKUP_PC*3 + INV_ALLOW_PC*3 + UAE_RUN_PC*3 - ORD["landed_cogs"]) < 2
    print("Containers ordered:", CONT_ORDERED, "sold:", CONT_SOLD)
    print("Revenue :", [round(x) for x in REV], "5yr", round(REV_5YR))
    print("Egypt NP:", EGYPT_NP, "| UAE NP:", UAE_NP)
    print("Group NP:", GROUP_NP, "5yr", round(GROUP_5YR))
    print("Funding need base", FUNDING_NEED_BASE, "month", FUNDING_NEED_MONTH+1, "| stress", FUNDING_NEED_STRESS)
    print("Cash year-end:", CASH_YEAR_END, "low", CASH_LOW, "month", CASH_LOW_MONTH, "| dividends", DIVIDENDS_PAID)
    print("TF capital can be repaid from year:", TF_REPAY_FROM)
    print("Valuation:", VALUATION_POST)
    for a in EQUITY_TICKETS:
        r = equity_return(a)
        print(f"  Equity ${a:,} -> {r['pct']*100:.1f}%  IRR {r['irr']*100:.1f}%  MOIC {r['moic']:.2f}x")
    print("OK")
