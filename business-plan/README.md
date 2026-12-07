# NORCO — Haier Energy / Vestwoods Business Plan & Investor Package (v8)

Five-year investor package for **NORCO**, which imports **Vestwoods (Haier Energy)** lithium battery
storage through **NOR CO General Trading L.L.C.** (UAE, Meydan Free Zone) and sells it in Egypt,
installed and delivered, through three channels: multi-branch **cash clients** (65% of units),
**wholesale** (10%) and NORCO **retail showrooms** (25%).

Rebuilt on the founder's **v11 pricing & cost model** (`NORCO_Egypt_HaierEnergy_Pricing_Cost_Model_v11.xlsx`,
01/12/2026, FX 65 EGP/USD). The earlier v7 package (four export markets, FX 53) is preserved in git history.

## Deliverables

| File | What it is |
|------|------------|
| **NORCO_Vestwoods_Business_Plan.docx** | The written plan: 13 sections, 16 pages, including the investment case, partners & ownership, the five-year plan and both investor options. |
| **NORCO_Vestwoods_Investor_Model.xlsx** | 10-sheet financial model: ReadMe, Key Assumptions, Price List, Unit Economics, 5-Year P&L (formula-driven), Working Capital, Investor A – Equity (live IRR), Investor B – Trade Finance, Ownership, Dashboard. |
| **NORCO_Vestwoods_Investor_Brief.html / .pdf** | Short visual investor brief (browser, light/dark, phone-friendly; 4-page A4 PDF). |
| **assets/** | The six charts as PNGs. |

## Headline numbers

- **Per order** (3 containers, 1,116 units, one every 2 months): sales **$1.75M**, landed cost **$1.18M**,
  Egypt profit before tax **$362K (20.8%)**: ties 1:1 to the v11 Annual Plan.
- **Orders a year** 4 → 6 → 7 → 8 → 9 · net revenue **$7.0M → $15.7M** (**$59.3M** over 5 years).
- **Group net profit after tax** (Egypt after 22.5% tax + NOR CO UAE): **$1.3M → $3.3M**, **$12.1M** over 5 years.
- **Peak stock funding need**: **$3.55M** (3 orders in progress at once).
- **First order already paid**: about USD 400,000 (PO NORCO-IC-2026-001).

## Investor options

- **Option A, Equity**: a share of NORCO Egypt sized to the amount invested, at an illustrative
  **$10.5M post-money** value (~5× Year-2 group profit). USD 1.35M → 12.9%, **~20% IRR / 2.1×** over 5 years
  (100% profit payout + sale of the stake at 5× Year-5 profit).
- **Option B, Trade finance** (as with Mr. Rashed Al Yafi): fund import orders, **10% after 6 months or
  20% after 12 months**, money returned each cycle. The 10% is already inside the landed cost.

## Partners (share of NORCO Egypt profit)

OjOMoney **15%** (revised from 20% in v11; agreed range 12–15%, runs all sales) · Mahmoud Sherif 10% ·
Mohamad Higazi 10% · Nour Al Agha / founding partner 65%. A new equity investor dilutes these pro-rata.

## Points to confirm

- Valuation and equity split are illustrative, subject to the shareholders' agreement.
- Egypt corporate tax (22.5%) and UAE tax (9%, conservative) are added here; v11 shows Egypt profit before tax.
- 5th Settlement rents are placeholders in v11; Egypt overhead is lean.
- The 4–6–7–8–9 order path is this plan's assumption; v11 models one steady year of 6 orders.
- Competitor $/kWh prices are indicative.

## Rebuilding

```bash
python3 -m pip install openpyxl python-docx matplotlib numpy
cd build
python3 model.py         # self-check: ties to the v11 Annual Plan
python3 charts.py        # -> assets/*.png
python3 build_xlsx.py    # -> NORCO_Vestwoods_Investor_Model.xlsx
python3 build_docx.py    # -> NORCO_Vestwoods_Business_Plan.docx
python3 build_html.py    # -> NORCO_Vestwoods_Investor_Brief.html (PDF = Chromium print of this page)
```

`build/model.py` is the single source of truth for every number in all deliverables.
