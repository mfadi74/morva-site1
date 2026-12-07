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
UAE_OPEX_ANNUAL      = 957010 / 3.6725  # = 260,588.16 (v11 UAE Opex sheet, AED->USD)

# ===================================================== 5-YEAR VOLUME RAMP
# v11 is a flat 12-month steady-state plan (6 orders). For a credible 5-year
# investor plan we hold the v11 per-order unit economics constant (real terms,
# FX 65) and ramp order volume: Year 1 ramps as cash-client branch agreements
# (up to 250 branches) and the two showrooms come online; Year 2 reaches the
# full run-rate; Years 3-5 grow via added SKUs, branches and geographies.
YEARS = ["Year 1", "Year 2", "Year 3", "Year 4", "Year 5"]
ORDERS = [4, 6, 7, 8, 9]                       # orders placed per year
UNITS  = [o * UNITS_PER_ORDER for o in ORDERS]  # 4464, 6696, 7812, 8928, 10044

def _scale(key):
    return [round(o * ORD[key], 0) for o in ORDERS]

# ---- Egypt P&L (USD) -------------------------------------------------------
REV_CASH      = _scale("rev_cash")
REV_WHOLESALE = _scale("rev_wholesale")
REV_RETAIL    = _scale("rev_retail")
REV           = _scale("net_revenue")                 # net revenue ex-VAT
COGS          = _scale("landed_cogs")
INSTALL       = _scale("installation")
DELIVERY      = _scale("delivery")
AFTERSALES    = _scale("aftersales")
GROSS_CONTRIB = _scale("gross_contrib")

# Egypt overhead (opex) grows modestly with the footprint (lean team, FX 65).
EGYPT_OPEX = [52000, 59000, 72000, 86000, 100000]
EGYPT_EBT  = [round(GROSS_CONTRIB[i] - EGYPT_OPEX[i], 0) for i in range(5)]   # pre-tax
EGYPT_TAX  = [round(EGYPT_EBT[i] * TAX_EGYPT, 0) for i in range(5)]
EGYPT_NP   = [round(EGYPT_EBT[i] - EGYPT_TAX[i], 0) for i in range(5)]        # after tax
EGYPT_NET_MARGIN = [EGYPT_NP[i] / REV[i] for i in range(5)]

# ---- UAE entity (Haier Energy line only) -----------------------------------
UAE_MARKUP_EARNED = _scale("uae_markup")
UAE_OPEX = [UAE_OPEX_ANNUAL] * 5                       # fixed; also serves other lines
UAE_EBT  = [round(UAE_MARKUP_EARNED[i] - UAE_OPEX[i], 0) for i in range(5)]
UAE_TAX  = [round(max(UAE_EBT[i], 0) * TAX_UAE, 0) for i in range(5)]
UAE_NP   = [round(UAE_EBT[i] - UAE_TAX[i], 0) for i in range(5)]

# ---- Group (Egypt + UAE, Haier Energy line), after tax ---------------------
GROUP_NP = [EGYPT_NP[i] + UAE_NP[i] for i in range(5)]
GROUP_EBT = [EGYPT_EBT[i] + UAE_EBT[i] for i in range(5)]

REV_5YR   = sum(REV)
NP_5YR    = sum(EGYPT_NP)
GROUP_5YR = sum(GROUP_NP)

# ===================================================== WORKING CAPITAL / FUNDING
LANDED_PER_ORDER = ORD["landed_value"]                 # 1,183,360
# Peak capital outstanding: order every 2 months, repaid at month 6 -> 3 orders
# open at once at steady state. In the Year-1 ramp fewer orders overlap.
PEAK_CAPITAL_SS = round(3 * LANDED_PER_ORDER, 0)        # 3,550,081
PEAK_CAPITAL_BY_YEAR = [round(min(3, ORDERS[i]) * LANDED_PER_ORDER *  # overlap cap
                               (ORDERS[i] / ORDERS_PER_YEAR_SS if ORDERS[i] < 3 else 1), 0)
                        for i in range(5)]
# simpler, defensible: Y1 ~2 orders open, Y2+ 3 orders open
PEAK_CAPITAL_BY_YEAR = [round(2 * LANDED_PER_ORDER, 0)] + [PEAK_CAPITAL_SS] * 4

FIRST_ORDER_USD = 400000       # PO NORCO-IC-2026-001, already placed & paid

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
# Illustrative post-money valuation anchored to steady-state after-tax profit.
VAL_MULTIPLES = [4, 5, 6]                               # x steady-state group NP
GROUP_NP_SS = EGYPT_NP[1] + UAE_NP[1]                   # Year-2 (full run-rate) after tax
VALUATION_POST = round(5 * GROUP_NP_SS, -5)             # ~5x -> rounded to 100k
# Worked equity tickets
EQUITY_TICKETS = [1000000, 1350000, 1800000]            # USD invested
def equity_pct(amount):      return amount / VALUATION_POST
TERMINAL_MULTIPLE = 5                                   # x Year-5 after-tax profit

def equity_return(amount):
    """IRR/MOIC for an equity ticket: dividends = share of Egypt after-tax NP,
    paid one year in arrears, 100% payout; terminal at 5x Year-5 after-tax NP."""
    pct = amount / VALUATION_POST
    div = [0.0] + [round(EGYPT_NP[i] * pct, 0) for i in range(5)]   # Y1..Y5 paid Y2..Y6
    terminal = round(EGYPT_NP[4] * TERMINAL_MULTIPLE * pct, 0)
    # cash flows at t=0..5 (exit end of Year 5: last dividend + terminal)
    cf = [-amount, div[1], div[2], div[3], div[4], div[5] + terminal]
    irr = float(np.irr(cf)) if hasattr(np, "irr") else _irr(cf)
    moic = (sum(cf[1:]) ) / amount + 0  # gross multiple of invested capital
    moic = (sum([max(x,0) for x in cf[1:]])) / amount
    return {"pct": pct, "div": div, "terminal": terminal, "cf": cf,
            "irr": irr, "moic": moic}

def _irr(cf):
    # numpy 2.x removed np.irr; solve via roots of the polynomial
    coeffs = cf[::-1]
    roots = np.roots(coeffs)
    real = [r.real for r in roots if abs(r.imag) < 1e-6 and r.real > 0]
    if not real:
        return float("nan")
    rate = min(real, key=lambda r: abs(r - 1.0))
    return 1.0 / rate - 1.0

# ===================================================== INVESTOR — OPTION B (TRADE FINANCE)
# "Rashed Al Yafi" style: fund the import orders; 10% on capital at 6 months,
# 20% at 12 months (two cycles), capital returned each cycle. Backed by the
# goods and the cash-client receivables.
TF_RATE_6MO = 0.10
TF_RATE_12MO = 0.20
TF_TICKETS = [500000, 1000000, 1500000, 3550081]        # last = full peak need
def tf_return(amount):
    return {"amount": amount,
            "r6": round(amount * TF_RATE_6MO, 0),
            "r12": round(amount * TF_RATE_12MO, 0)}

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
    # tie steady-state (Year 2 == 6 orders) to the v11 Annual Plan year figures
    assert abs(REV[1] - 10470749.67) < 2, REV[1]
    assert abs(COGS[1] - 7100162.56) < 2, COGS[1]
    assert abs(GROSS_CONTRIB[1] - 2231556.64) < 2, GROSS_CONTRIB[1]
    assert abs(EGYPT_EBT[1] - (2231556.64 - 59000)) < 1000  # opex close to v11 58,604
    print("FX", FX, "| orders/yr", ORDERS, "| units/yr", UNITS)
    print("Net revenue 5yr:", [round(x) for x in REV], "sum", round(REV_5YR))
    print("Egypt EBT     :", EGYPT_EBT)
    print("Egypt NP (a.t):", EGYPT_NP, "5yr", round(NP_5YR))
    print("UAE NP        :", UAE_NP)
    print("Group NP (a.t):", GROUP_NP, "5yr", round(GROUP_5YR))
    print("Peak capital  :", PEAK_CAPITAL_BY_YEAR, "SS", PEAK_CAPITAL_SS)
    print("Valuation post:", VALUATION_POST, "(5x SS group NP", round(GROUP_NP_SS), ")")
    for a in EQUITY_TICKETS:
        r = equity_return(a)
        print(f"  Equity ${a:,} -> {r['pct']*100:.1f}%  IRR {r['irr']*100:.1f}%  MOIC {r['moic']:.2f}x  terminal ${r['terminal']:,.0f}")
    for a in TF_TICKETS:
        r = tf_return(a)
        print(f"  TradeFin ${a:,} -> 6mo ${r['r6']:,.0f}  12mo ${r['r12']:,.0f}")
    print("OK — ties to v11 Annual Plan")
