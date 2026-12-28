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
FX = 62.0                                  # founder 26 Dec 2026: EGP 62 per USD (price list)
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
# before VAT: founder 25 Dec 2026, 14% VAT is added on top of the sheet prices; container mix unchanged (372 units).
PRICES_2027_USD = None   # set below from PRICE_SHEET_2027 (customer prices including VAT)
QTY_PER_CONTAINER = {k: q // 3 for k, q in ORDER_QTY.items()}
OJO_FEE_RATE = 0.0             # founder 25 Dec 2026: OjOMoney removed completely
SALES_COMMISSION = 0.025       # founder 25 Dec 2026: the B2B and B2C sales executives earn 2.5% of the sales they bring
# ---- Founder 26 Dec 2026: price list and cost build from "Vestwoods_Quantity_full_product_prices251226.xlsx".
#      "Year 2027" sheet: every container from March 2027. "1st Shipment" sheet: the January 2027 container.
#      Cost per unit = supplier FOB (China cost x 1.30) + USD 25 freight + duty (5% of 32% of FOB, batteries only)
#      + handling (1.5% of 32% of FOB) + installation (EGP 12,500 at 55 per system, half per installed unit).
#      Cash wholesale = (cost + running costs) x 1.15 + VAT (14% of COGS); wholesale = x 1.05; retail = x 1.25.
PRICE_SHEET_2027 = {"VW001": {"fob": 616.0, "sup": 800.8, "frt": 25.0, "duty": 9.856, "hdl": 2.9568, "cogs": 838.6128, "inst": 113.636363636364, "run": 101.331800858179, "tl": 1053.58096449454, "vat": 27.5968, "cash_ex": 1239.21490916872, "whole_ex": 1301.17565462716, "retail_ex": 1626.46956828395, "cash": 1385.10819645235, "whole": 1455.74344627496, "retail": 1826.5785078437, "egp": 113247.86748631}, "VW002": {"fob": 717.2, "sup": 932.36, "frt": 25.0, "duty": 11.4752, "hdl": 3.44256, "cogs": 972.27776, "inst": 113.636363636364, "run": 117.482891216491, "tl": 1203.39701485285, "vat": 32.13056, "cash_ex": 1416.03712708078, "whole_ex": 1486.83898343482, "retail_ex": 1858.54872929353, "cash": 1582.15176487209, "whole": 1662.8658811157, "retail": 2086.61499139462, "egp": 129370.129466467}, "VW003": {"fob": 1144.0, "sup": 1487.2, "frt": 25.0, "duty": 18.304, "hdl": 5.4912, "cogs": 1535.9952, "inst": 113.636363636364, "run": 185.598359249369, "tl": 1835.22992288573, "vat": 51.2512, "cash_ex": 2161.76561131859, "whole_ex": 2269.85389188452, "retail_ex": 2837.31736485565, "cash": 2413.1615969032, "whole": 2536.38223674836, "retail": 3183.29059593545, "egp": 197364.016947998}, "VW004": {"fob": 1509.2, "sup": 1961.96, "frt": 25.0, "duty": 24.1472, "hdl": 7.24416, "cogs": 2018.35136, "inst": 113.636363636364, "run": 243.882728803276, "tl": 2375.87045243964, "vat": 67.61216, "cash_ex": 2799.86318030559, "whole_ex": 2939.85633932086, "retail_ex": 3674.82042415108, "cash": 3124.23186554837, "whole": 3283.82406682579, "retail": 4121.68312353223, "egp": 255544.353658998}, "VW005-01": {"fob": 1939.3, "sup": 2521.09, "frt": 25.0, "duty": 0.0, "hdl": 9.30864, "cogs": 2555.39864, "inst": 113.636363636364, "run": 308.7755709211, "tl": 2977.81057455746, "vat": 86.88064, "cash_ex": 3511.36280074108, "whole_ex": 3686.93094077814, "retail_ex": 4608.66367597267, "cash": 3916.07295284483, "whole": 4116.22063248708, "retail": 5166.99595060885, "egp": 320353.748937748}, "VW005-02": {"fob": 1314.5, "sup": 1708.85, "frt": 25.0, "duty": 0.0, "hdl": 6.3096, "cogs": 1740.1596, "inst": 113.636363636364, "run": 210.268083254452, "tl": 2064.06404689082, "vat": 58.8896, "cash_ex": 2432.56325392444, "whole_ex": 2554.19141662066, "retail_ex": 3192.73927077582, "cash": 2714.23250947386, "whole": 2852.88861494755, "retail": 3580.83316868444, "egp": 222011.656458435}, "VW005-03": {"fob": 1355.2, "sup": 1761.76, "frt": 25.0, "duty": 0.0, "hdl": 6.50496, "cogs": 1793.26496, "inst": 113.636363636364, "run": 216.684944246822, "tl": 2123.58626788319, "vat": 60.71296, "cash_ex": 2502.83716806566, "whole_ex": 2627.97902646895, "retail_ex": 3284.97378308618, "cash": 2792.52141159486, "whole": 2935.1831301746, "retail": 3684.15715271825, "egp": 228417.743468531}, "VW005-04": {"fob": 1447.6, "sup": 1881.88, "frt": 25.0, "duty": 0.0, "hdl": 6.94848, "cogs": 1913.82848, "inst": 113.636363636364, "run": 231.252952986256, "tl": 2258.71779662262, "vat": 64.85248, "cash_ex": 2662.37794611601, "whole_ex": 2795.49684342181, "retail_ex": 3494.37105427727, "cash": 2970.25837857225, "whole": 3122.01392150087, "retail": 3918.73052187608, "egp": 242961.292356317}, "VW005-05": {"fob": 1509.2, "sup": 1961.96, "frt": 25.0, "duty": 0.0, "hdl": 7.24416, "cogs": 1994.20416, "inst": 113.636363636364, "run": 240.964958812545, "tl": 2348.80548244891, "vat": 67.61216, "cash_ex": 2768.73846481624, "whole_ex": 2907.17538805706, "retail_ex": 3633.96923507132, "cash": 3088.74968989052, "whole": 3246.56778238504, "retail": 4075.11276798131, "egp": 252656.991614841}, "VW005-06": {"fob": 1685.2, "sup": 2190.76, "frt": 25.0, "duty": 0.0, "hdl": 8.08896, "cogs": 2223.84896, "inst": 113.636363636364, "run": 268.713546887657, "tl": 2606.19887052402, "vat": 75.49696, "cash_ex": 3072.62566110262, "whole_ex": 3226.25694415776, "retail_ex": 4032.82118019719, "cash": 3427.29629365699, "whole": 3602.43595633984, "retail": 4521.9191854248, "egp": 280358.989496338}, "VW005-07": {"fob": 1685.2, "sup": 2190.76, "frt": 25.0, "duty": 0.0, "hdl": 8.08896, "cogs": 2223.84896, "inst": 113.636363636364, "run": 268.713546887657, "tl": 2606.19887052402, "vat": 75.49696, "cash_ex": 3072.62566110262, "whole_ex": 3226.25694415776, "retail_ex": 4032.82118019719, "cash": 3427.29629365699, "whole": 3602.43595633984, "retail": 4521.9191854248, "egp": 280358.989496338}, "VW005-08": {"fob": 1939.3, "sup": 2521.09, "frt": 25.0, "duty": 0.0, "hdl": 9.30864, "cogs": 2555.39864, "inst": 113.636363636364, "run": 308.7755709211, "tl": 2977.81057455746, "vat": 86.88064, "cash_ex": 3511.36280074108, "whole_ex": 3686.93094077814, "retail_ex": 4608.66367597267, "cash": 3916.07295284483, "whole": 4116.22063248708, "retail": 5166.99595060885, "egp": 320353.748937748}, "VW006-01": {"fob": 414.7, "sup": 539.11, "frt": 25.0, "duty": 0.0, "hdl": 1.99056, "cogs": 566.10056, "inst": 113.636363636364, "run": 68.403426720441, "tl": 748.140350356805, "vat": 18.57856, "cash_ex": 878.939962910325, "whole_ex": 922.886961055842, "retail_ex": 1153.6087013198, "cash": 983.412997717771, "whole": 1033.51257560366, "retail": 1296.53535950457, "egp": 80385.1922892836}, "VW006-02": {"fob": 586.3, "sup": 762.19, "frt": 25.0, "duty": 0.0, "hdl": 2.81424, "cogs": 790.00424, "inst": 113.636363636364, "run": 95.4583000936754, "tl": 999.098903730039, "vat": 26.26624, "cash_ex": 1175.22997928954, "whole_ex": 1233.99147825402, "retail_ex": 1542.48934781753, "cash": 1313.49593639008, "whole": 1380.48404520959, "retail": 1732.17161651198, "egp": 107394.640223743}, "VW006-03": {"fob": 723.8, "sup": 940.94, "frt": 25.0, "duty": 0.0, "hdl": 3.47424, "cogs": 969.41424, "inst": 113.636363636364, "run": 117.136884527357, "tl": 1200.18748816372, "vat": 32.42624, "cash_ex": 1412.64185138828, "whole_ex": 1483.27394395769, "retail_ex": 1854.09242994712, "cash": 1577.98547058264, "whole": 1658.50605611177, "retail": 2081.23913013971, "egp": 129036.826068662}, "VW023-01": {"fob": 602.8, "sup": 783.64, "frt": 25.0, "duty": 0.0, "hdl": 2.89344, "cogs": 811.53344, "inst": 113.636363636364, "run": 98.0597302257172, "tl": 1023.22953386208, "vat": 27.00544, "cash_ex": 1203.71940394139, "whole_ex": 1263.90537413846, "retail_ex": 1579.88171767308, "cash": 1345.23468049319, "whole": 1413.84668651785, "retail": 1774.05971814731, "egp": 109991.702525133}, "VW023-02": {"fob": 609.4, "sup": 792.22, "frt": 25.0, "duty": 0.0, "hdl": 2.92512, "cogs": 820.14512, "inst": 113.636363636364, "run": 99.1003022785339, "tl": 1032.8817859149, "vat": 27.30112, "cash_ex": 1215.11517380213, "whole_ex": 1275.87093249224, "retail_ex": 1594.8386656153, "cash": 1357.93017813443, "whole": 1427.19174304115, "retail": 1790.81495880144, "egp": 111030.527445689}, "VW023-03": {"fob": 916.3, "sup": 1191.19, "frt": 25.0, "duty": 0.0, "hdl": 4.39824, "cogs": 1220.58824, "inst": 113.636363636364, "run": 147.486902734511, "tl": 1481.71150637087, "vat": 41.05024, "cash_ex": 1745.01847232651, "whole_ex": 1832.26939594283, "retail_ex": 2290.33674492854, "cash": 1948.27081845222, "whole": 2047.73687137483, "retail": 2569.93364921853, "egp": 159335.886251549}, "VW007": {"fob": 176.0, "sup": 228.8, "frt": 25.0, "duty": 0.0, "hdl": 0.8448, "cogs": 254.6448, "inst": 0.0, "run": 30.7694041435701, "tl": 285.41420414357, "vat": 7.8848, "cash_ex": 336.111134765106, "whole_ex": 352.916691503361, "retail_ex": 441.145864379201, "cash": 375.28189363222, "whole": 394.440228313831, "retail": 495.021485392289, "egp": 30691.3320943219}, "VW008": {"fob": 379.0, "sup": 492.7, "frt": 25.0, "duty": 0.0, "hdl": 1.8192, "cogs": 519.5192, "inst": 0.0, "run": 62.7748778892961, "tl": 582.294077889296, "vat": 16.9792, "cash_ex": 686.617389572691, "whole_ex": 720.948259051325, "retail_ex": 901.185323814157, "cash": 765.764624112867, "whole": 804.901815318511, "retail": 1010.37206914814, "egp": 62643.0682871846}, "VW009": {"fob": 1400.0, "sup": 1820.0, "frt": 25.0, "duty": 22.4, "hdl": 6.72, "cogs": 1874.12, "inst": 0.0, "run": 226.454872408734, "tl": 2100.57487240873, "vat": 62.72, "cash_ex": 2478.38110327004, "whole_ex": 2602.30015843355, "retail_ex": 3252.87519804193, "cash": 2762.63445772785, "whole": 2903.90218061424, "retail": 3645.5577257678, "egp": 226024.578997604}, "VW011": {"fob": 160.0, "sup": 208.0, "frt": 25.0, "duty": 2.56, "hdl": 0.768, "cogs": 236.328, "inst": 0.0, "run": 28.5561367930609, "tl": 264.884136793061, "vat": 7.168, "cash_ex": 311.78475731202, "whole_ex": 327.373995177621, "retail_ex": 409.217493972026, "cash": 348.266623335703, "whole": 366.038354502488, "retail": 459.33994312811, "egp": 28479.0764739428}, "VW012": {"fob": 27300.0, "sup": 35490.0, "frt": 25.0, "duty": 436.8, "hdl": 131.04, "cogs": 36082.84, "inst": 0.0, "run": 4359.98491470384, "tl": 40442.8249147038, "vat": 1223.04, "cash_ex": 47732.2886519094, "whole_ex": 50118.9030845049, "retail_ex": 62648.6288556311, "cash": 53191.7690631767, "whole": 55912.5095163356, "retail": 70196.3968954195, "egp": 4352176.60751601}, "VW013": {"fob": 31350.0, "sup": 40755.0, "frt": 25.0, "duty": 501.6, "hdl": 150.48, "cogs": 41432.08, "inst": 0.0, "run": 5006.34772054536, "tl": 46438.4277205454, "vat": 1404.48, "cash_ex": 54808.6718786272, "whole_ex": 57549.1054725585, "retail_ex": 71936.3818406981, "cash": 61077.405941635, "whole": 64201.5002387167, "retail": 80602.9952983959, "egp": 4997385.70850055}, "VW014": {"fob": 3995.0, "sup": 5193.5, "frt": 25.0, "duty": 0.0, "hdl": 19.176, "cogs": 5237.676, "inst": 0.0, "run": 632.882232887056, "tl": 5870.55823288706, "vat": 178.976, "cash_ex": 6930.11796782011, "whole_ex": 7276.62386621112, "retail_ex": 9095.7798327639, "cash": 7721.35848331493, "whole": 8116.37520748068, "retail": 10190.2130093508, "egp": 631793.206579752}, "VW015": {"fob": 8800.0, "sup": 11440.0, "frt": 25.0, "duty": 0.0, "hdl": 42.24, "cogs": 11507.24, "inst": 0.0, "run": 1390.45021982407, "tl": 12897.6902198241, "vat": 394.24, "cash_ex": 15226.5837527977, "whole_ex": 15987.9129404376, "retail_ex": 19984.891175547, "cash": 16964.0654781893, "whole": 17831.9807520988, "retail": 22388.5359401235, "egp": 1388089.22828766}, "VW016": {"fob": 2426.25, "sup": 3154.125, "frt": 25.0, "duty": 38.82, "hdl": 11.646, "cogs": 3229.591, "inst": 0.0, "run": 390.240015493883, "tl": 3619.83101549388, "vat": 108.696, "cash_ex": 4271.50166781797, "whole_ex": 4485.07675120886, "retail_ex": 5606.34593901108, "cash": 4760.81590131248, "whole": 5004.29149637811, "retail": 6282.53837047263, "egp": 389517.378969303}, "VW017": {"fob": 103.75, "sup": 134.875, "frt": 25.0, "duty": 1.66, "hdl": 0.498, "cogs": 162.033, "inst": 0.0, "run": 19.5788756008177, "tl": 181.611875600818, "vat": 4.648, "cash_ex": 213.50165694094, "whole_ex": 224.176739787987, "retail_ex": 280.220924734984, "cash": 238.743888912672, "whole": 250.913483358306, "retail": 314.803854197882, "egp": 19517.8389602687}, "VW018": {"fob": 562.5, "sup": 731.25, "frt": 25.0, "duty": 9.0, "hdl": 2.7, "cogs": 767.95, "inst": 0.0, "run": 92.7934279908903, "tl": 860.74342799089, "vat": 25.2, "cash_ex": 1015.05494218952, "whole_ex": 1065.807689299, "retail_ex": 1332.25961162375, "cash": 1131.96263409606, "whole": 1189.82076580086, "retail": 1493.57595725108, "egp": 92601.7093495667}, "VW019": {"fob": 2738.75, "sup": 3560.375, "frt": 25.0, "duty": 43.82, "hdl": 13.146, "cogs": 3642.341, "inst": 0.0, "run": 440.113688784123, "tl": 4082.45468878412, "vat": 122.696, "cash_ex": 4817.51889210174, "whole_ex": 5058.39483670683, "retail_ex": 6322.99354588354, "cash": 5369.27553699599, "whole": 5643.87411384578, "retail": 7085.51664230723, "egp": 439302.031823048}, "VW020": {"fob": 2555.0, "sup": 3321.5, "frt": 25.0, "duty": 40.88, "hdl": 12.264, "cogs": 3399.644, "inst": 0.0, "run": 410.787968889462, "tl": 3810.43196888946, "vat": 114.464, "cash_ex": 4496.46076422288, "whole_ex": 4721.28380243403, "retail_ex": 5901.60475304253, "cash": 5011.50127121408, "whole": 5267.79953477479, "retail": 6613.36541846849, "egp": 410028.655945046}, "VW021": {"fob": 172.5, "sup": 224.25, "frt": 25.0, "duty": 2.76, "hdl": 0.828, "cogs": 252.838, "inst": 0.0, "run": 30.5510837246705, "tl": 283.389083724671, "vat": 7.728, "cash_ex": 333.625446283371, "whole_ex": 350.30671859754, "retail_ex": 437.883398246925, "cash": 372.605008763043, "whole": 391.621659201195, "retail": 491.459074001494, "egp": 30470.4625880926}, "VW022": {"fob": 180.0, "sup": 234.0, "frt": 25.0, "duty": 2.88, "hdl": 0.864, "cogs": 262.744, "inst": 0.0, "run": 31.7480518836363, "tl": 294.492051883636, "vat": 8.064, "cash_ex": 346.729859666182, "whole_ex": 364.066352649491, "retail_ex": 455.082940811863, "cash": 387.208040019447, "whole": 406.971642020419, "retail": 510.730552525524, "egp": 31665.2942565825}}
PRICE_SHEET_FIRST = {"VW002": {"q": 70.0, "fob": 700.0, "sup": 910.0, "frt": 25.0, "duty": 22.4, "hdl": 0.0, "cogs": 957.4, "inst": 113.636363636364, "run": 57.8425860788322, "tl": 1128.8789497152, "vat": 31.36, "cash_ex": 1329.57079217248, "whole_ex": 1396.0493317811, "retail_ex": 1745.06166472637, "cash": 1515.710703076627, "whole": 1591.49623823045, "retail": 1989.37029778807}, "VW003": {"q": 24.0, "fob": 1230.0, "sup": 1599.0, "frt": 25.0, "duty": 39.36, "hdl": 0.0, "cogs": 1663.36, "inst": 113.636363636364, "run": 100.494092312603, "tl": 1877.49045594897, "vat": 55.104, "cash_ex": 2214.21802434131, "whole_ex": 2324.92892555838, "retail_ex": 2906.16115694797, "cash": 2524.208547749093, "whole": 2650.41897513655, "retail": 3313.02371892069}, "VW004": {"q": 32.0, "fob": 1510.0, "sup": 1963.0, "frt": 25.0, "duty": 48.32, "hdl": 0.0, "cogs": 2036.32, "inst": 113.636363636364, "run": 123.026963530444, "tl": 2272.98332716681, "vat": 67.648, "cash_ex": 2681.57882624183, "whole_ex": 2815.65776755392, "retail_ex": 3519.5722094424, "cash": 3056.999861915686, "whole": 3209.84985501147, "retail": 4012.31231876434}, "VW005-01": {"q": 24.0, "fob": 1895.0, "sup": 2463.5, "frt": 25.0, "duty": 60.64, "hdl": 0.0, "cogs": 2549.14, "inst": 113.636363636364, "run": 154.009661454976, "tl": 2816.78602509134, "vat": 84.896, "cash_ex": 3324.19992885504, "whole_ex": 3490.40992529779, "retail_ex": 4363.01240662224, "cash": 3789.587918894745, "whole": 3979.06731483948, "retail": 4973.83414354935}, "VW006-01": {"q": 102.0, "fob": 410.0, "sup": 533.0, "frt": 25.0, "duty": 13.12, "hdl": 0.0, "cogs": 571.12, "inst": 113.636363636364, "run": 34.5049694603537, "tl": 719.261333096717, "vat": 18.368, "cash_ex": 845.518533061225, "whole_ex": 887.794459714286, "retail_ex": 1109.74307464286, "cash": 963.8911276897963, "whole": 1012.08568407429, "retail": 1265.10710509286}, "VW007": {"q": 40.0, "fob": 166.0, "sup": 215.8, "frt": 25.0, "duty": 5.312, "hdl": 0.0, "cogs": 246.112, "inst": 0.0, "run": 14.8691816848063, "tl": 260.981181684806, "vat": 7.4368, "cash_ex": 307.565158937527, "whole_ex": 322.943416884404, "retail_ex": 403.679271105505, "cash": 350.62428118878074, "whole": 368.15549524822, "retail": 460.194369060275}, "VW008": {"q": 80.0, "fob": 373.0, "sup": 484.9, "frt": 25.0, "duty": 11.936, "hdl": 0.0, "cogs": 521.836, "inst": 0.0, "run": 31.5274114779961, "tl": 553.363411477996, "vat": 16.7104, "cash_ex": 653.078323199696, "whole_ex": 685.73223935968, "retail_ex": 857.1652991996, "cash": 744.5092884476534, "whole": 781.734752870035, "retail": 977.168441087545}}
CONTAINER_QTY = {"VW002": 70, "VW003": 24, "VW004": 32, "VW005-01": 24, "VW006-01": 102, "VW007": 40, "VW008": 80}
def _net_price(row, i):
    """Sales before VAT = the sheet's customer price including VAT / 1.14 (founder's sheet, 28 Dec 2026)."""
    return (row["cash"], row["whole"], row["retail"])[i] / (1 + VAT_RATE)
def _container(sheet, qty):
    t = lambda f: sum(q * sheet[c][f] for c, q in qty.items())
    full = tuple(sum(q * _net_price(sheet[c], i) for c, q in qty.items()) for i in range(3))
    return dict(supply=t("sup"), freight=t("frt"), duty=t("duty"), handling=t("hdl") if "hdl" in next(iter(sheet.values())) else 0.0,
                install=t("inst"), fob_china=t("fob"), full=full)
_C27 = _container(PRICE_SHEET_2027, CONTAINER_QTY)
SUPPLY_PRICE_PO = _C27["supply"]; FREIGHT_PO = _C27["freight"]; CUSTOMS_PO = SUPPLY_PRICE_PO + FREIGHT_PO
DUTY_PO = _C27["duty"]; HANDLING_PO = _C27["handling"]; IMPORTER_PO = 0.0
IMPORT_PO = DUTY_PO + HANDLING_PO; LANDED_PO = CUSTOMS_PO + IMPORT_PO
IMPORT_VAT_PO = VAT_RATE * (0.32 * _C27["fob_china"] + DUTY_PO)      # on the declared customs value (32% of FOB)
_FULL = _C27["full"]
PRICES_2027_USD = {c: (r["cash"], r["whole"], r["retail"]) for c, r in PRICE_SHEET_2027.items() if r["fob"] > 0}   # incl. VAT
LANDED_5KWH_USD = PRICE_SHEET_2027["VW002"]["cogs"] + PRICE_SHEET_2027["VW002"]["inst"]   # VE51100L landed + installation
INSTALL_PO = _C27["install"]
DELIVERY_PO = V17["delivery"] * 65 / FX                               # EGP 1,500 per delivered unit (v17)
ORD = {"units": V17["units"], "units_cash": MIX[0] * V17["units"], "units_wholesale": MIX[1] * V17["units"],
       "units_retail": MIX[2] * V17["units"], "rev_cash": MIX[0] * _FULL[0], "rev_wholesale": MIX[1] * _FULL[1],
       "rev_retail": MIX[2] * _FULL[2], "landed_cogs": LANDED_PO,
       "landed_value": LANDED_PO, "installation": INSTALL_PO, "delivery": DELIVERY_PO,
       "aftersales": 0.0, "egypt_opex_2mo": V17["opex_2mo"], "uae_markup": 0.0}
ORD["net_revenue"] = ORD["rev_cash"] + ORD["rev_wholesale"] + ORD["rev_retail"]
ORD["ojo_fee"] = SALES_COMMISSION * (ORD["rev_wholesale"] + ORD["rev_retail"])   # sales commission (B2B + B2C)
ORD["gross_contrib"] = (ORD["net_revenue"] - ORD["landed_cogs"] - ORD["installation"] - ORD["delivery"]
                        - ORD["ojo_fee"])
ORD["egypt_np_pretax"] = ORD["gross_contrib"] - ORD["egypt_opex_2mo"]
ORD["group_pretax"] = ORD["egypt_np_pretax"]
PC = dict(ORD)                                        # per container
_CF = _container(PRICE_SHEET_FIRST, {c: int(PRICE_SHEET_FIRST[c]["q"]) for c in PRICE_SHEET_FIRST})
PC1 = dict(PC)                                        # the January 2027 container, at the 1st Shipment prices
PC1["rev_cash"], PC1["rev_wholesale"], PC1["rev_retail"] = (MIX[i] * _CF["full"][i] for i in range(3))
PC1["net_revenue"] = PC1["rev_cash"] + PC1["rev_wholesale"] + PC1["rev_retail"]
PC1["landed_cogs"] = 325806 + 9300 + 50000 + 5000     # what the founders paid: FOB, freight, customs incl. VAT, handling
PC1["installation"] = _CF["install"]
PC1["ojo_fee"] = SALES_COMMISSION * (PC1["rev_wholesale"] + PC1["rev_retail"])
PC1["gross_contrib"] = PC1["net_revenue"] - PC1["landed_cogs"] - PC1["installation"] - PC1["delivery"] - PC1["ojo_fee"]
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
    ("Showroom rent — pre-operations", "Jun–Dec 2026", "EGP 70,000", 1320, "Rent"),
    ("Sales representative — 2 months pre-launch", "Jun–Jul 2026", "2 × USD 500", 1000, "Salaries"),
    ("Company branding, logo & stationery", "2025", "USD 300", 300, "Marketing"),
    ("Corporate website — norcotrading.com", "2025–2026", "USD 1,800", 1800, "Marketing"),
]
PRE_OP_TOTAL = sum(r[3] for r in PRE_OP)                       # 14,517
FIRST_ORDER_CIF = 259920                                       # CIF Egypt (PO NORCO-IC-2026-001)
FIRST_ORDER_FREIGHT = 9300                                     # one container, freight incl. insurance (v11)
FIRST_ORDER_UAE_PRICE = round((FIRST_ORDER_CIF - FIRST_ORDER_FREIGHT) * (1 + SUPPLY_MARGIN))  # supply price: China cost x 1.30
FIRST_ORDER_USD = FIRST_ORDER_UAE_PRICE
FIRST_ORDER_CUSTOMS = 50000                                    # customs incl. VAT, first shipment (founder 20/12/2026: 70,000; AR1 review: 50,000)
FIRST_ORDER_HANDLING = 5000                                    # clearance & handling, first shipment (founder 20/12/2026)
OTHER_ONE_TIME_PAID = 20000                                    # other one-time costs already paid (founder 20/12/2026)
CRM_COST = 40000                                               # CRM developed by NOR CO UAE, owned by NORCO (founder 19 Dec 2026)
SOCIAL_SETUP = 10000                                           # social media set-up, NORCO and Haier Energy (founder 19 Dec 2026)
AFTERSALES_SYSTEM = 5000                                       # after-sales system set-up (founder 19 Dec 2026)
SINCE_AUG = [  # founder 17/12/2026: spent Aug-Dec 2026, after the pre-operation table
    ("Manager salary, Aug–Dec 2026", "5 × USD 4,000", 20000),
    ("Licence registrations — change of address", "EGP 20,000", 308),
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
SALES_PER_2M_BY_QUARTER = [[1, 1, 1, 1], [1, 1, 2, 2], [2, 2, 3, 3], [3, 3, 3, 3], [3, 3, 4, 4]]   # founder 28 Dec 2026: more from mid-2028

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
ONE_TIME_YEARS = 3                                   # founder 28 Dec 2026: one-time costs spread over 36 months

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
            f["pay_supplier"][t - 3] -= CREDIT_DOWN * amount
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
        pc = PC1 if s < 2 else PC                                       # Jan–Feb 2027: the first shipment
        f["col_egypt"][s] += q * (pc["rev_cash"] + pc["rev_retail"]) * price_factor
        f["col_egypt"][s + wh_lag] += q * pc["rev_wholesale"] * price_factor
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
        else: capex_y[0] += amt          # founder 28 Dec 2026: every one-time cost spread over 36 months
    for y in range(1, 5):
        amt = CAPEX_LATER[y] if service else CAPEX_LATER[y] * 0.4
        f["capex"][y * 12 + 2] -= amt; capex_y[y] += amt

    # ---- Annual P&L
    yr = lambda arr, y: sum(arr[y * 12:(y + 1) * 12])
    cont_sold = [yr(sold, y) for y in range(5)]
    P = {"cont_sold": cont_sold, "cont_ordered": [yr(orders, y) for y in range(5)], "orders": orders[:months],
         "units": [round(c * UNITS_PER_CONTAINER) for c in cont_sold]}
    f1 = sum(sold[:2])                                                  # first-shipment containers sold (Jan–Feb 2027)
    adj = lambda key: [(f1 * (PC1[key] - PC[key]) if y == 0 else 0.0) for y in range(5)]
    for key in ("rev_cash", "rev_wholesale", "rev_retail", "net_revenue"):
        P[key] = [(c * PC[key] + adj(key)[y]) * price_factor for y, c in enumerate(cont_sold)]
    P["landed_cogs"] = [c * PC["landed_cogs"] + adj("landed_cogs")[y] for y, c in enumerate(cont_sold)]
    P["install_delivery"] = [c * (PC["installation"] + PC["delivery"]) + adj("installation")[y] for y, c in enumerate(cont_sold)]
    P["aftersales_prov"] = [0.0] * 5
    P["ojo_fee"] = [(c * PC["ojo_fee"] + adj("ojo_fee")[y]) * price_factor for y, c in enumerate(cont_sold)]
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
    P["depreciation"] = [sum(capex_y[k] for k in range(max(0, y - ONE_TIME_YEARS + 1), y + 1)) / ONE_TIME_YEARS for y in range(5)]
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
    ("VE51100L 5.12 kWh", "5 kWh battery", round(PRICES_2027_USD["VW002"][0] * FX), True, 45000, 50650),
    ("VE51200L 10.24 kWh", "10 kWh battery", round(PRICES_2027_USD["VW003"][0] * FX), True, 95260, 102355),
    ("VE51314L 16.07 kWh", "15–16 kWh battery", round(PRICES_2027_USD["VW004"][0] * FX), True, 129500, 137000),
    ("HEH-S6KB3-LV 6 kW", "Hybrid inverter 6–8 kW", round(PRICES_2027_USD["VW006-01"][0] * FX), True, 57778, 78345),
    ("VEH-T20KA3-LV 20 kW", "Hybrid inverter 20 kW", round(PRICES_2027_USD["VW005-01"][0] * FX), True, 140556, 148000),
    ("S6-EH3P50K-H 50 kW (not in current order)", "Hybrid inverter 50 kW", round(PRICES_2027_USD["VW014"][0] * FX), False, 327967, 327967),
]
def compare_ratio(row):
    norco = row[2] - (INSTALL_DELIVERY_EGP if row[3] else 0)
    mid = (row[4] + row[5]) / 2
    return norco, norco / mid

_ratios = [compare_ratio(r)[1] for r in PRICE_COMPARE if "6 kW" not in r[0]]
MARKET_RANGE = f"{min(_ratios):.1f}–{max(_ratios):.1f}×"

# ============================================================ PRICE LIST (founder, 28 Dec 2026; EGP at 62, including VAT)
PRICE_LIST = [  # founder's price sheet "Year 2027" (28 Dec 2026), EGP at 62 including 14% VAT: (code, product, spec, cash, wholesale, retail, in current order)
    ("VW001", "VT48100E-W", "5.12 kWh", round(PRICES_2027_USD["VW001"][0] * FX), round(PRICES_2027_USD["VW001"][1] * FX), round(PRICES_2027_USD["VW001"][2] * FX), False),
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
assert INV_PAYBACK_YEAR <= 2, "investor not repaid from profit share by the end of 2029"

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
