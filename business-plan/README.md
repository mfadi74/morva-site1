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
| **NORCO_Vestwoods_Business_Plan.docx** | The written plan: 13 sections, 15 pages, including the investment case, partners & ownership, the five-year plan and both investor options. |
| **NORCO_Vestwoods_Investor_Model.xlsx** | 10-sheet financial model: ReadMe, Key Assumptions, Price List, Unit Economics, 5-Year P&L (formula-driven), Working Capital (monthly cash & funding need), Investor A – Equity (live IRR), Investor B – Trade Finance, Ownership, Dashboard. |
| **NORCO_Vestwoods_Investor_Brief.html / .pdf** | Short visual investor brief (browser, light/dark, phone-friendly; 4-page A4 PDF). |
| **assets/** | The seven charts as PNGs. |

## Headline numbers

- **Per order** (3 containers, 1,116 units): sales **$1.75M**, landed cost **$1.18M**, Egypt profit before tax
  **$362K (20.8%)**: ties 1:1 to the v11 Annual Plan. Only **$963K** of the landed cost is cash leaving the group
  (Vestwoods + freight $784K; Egypt duty & import costs $178K); the rest moves between NORCO companies.
- **Order plan**: one order every 2 months, building from 1 container (the first, already paid) to 3 in Year 1;
  containers ordered 12 → 18 → 21 → 24 → 27 a year. Revenue counted when units sell (months 2–5 after ordering).
- **Net revenue** $4.4M → $15.1M a year (**$55.3M** over 5 years). **Group net profit after tax** $1.0M → $3.8M (**$13.7M**).

## Funding need (month-by-month cash model)

- Lowest cash with no outside money: **~$676K** (base) / **~$784K** (slow sales, 90-day cheques, smaller Year-1 orders).
- **Raise: USD 1.0M**: $750K at signing + $250K at month 6. Lowest cash after the raise ~$223K.
- The previous $3.55M figure (3 full orders at landed value, no reuse of sales money) overstated the need.
- The trade-finance investor is paid 20%/yr only on money used ($200K/yr). v11 prices carry a 10% investor
  allowance on every order (~$80K/order); the surplus stays with NOR CO UAE (or could fund lower prices).

## Investor options (USD 1.0M)

- **Option A, Equity**: 11.9% of NORCO Egypt at an illustrative **$8.4M post-money** (~5× Egypt Year-2 profit);
  **~24% IRR / 2.5×** over 5 years (100% profit payout + sale of the stake at 5× Year-5 profit).
- **Option B, Trade finance** (as with Mr. Rashed Al Yafi): **$100K after 6 months, $200K a year**, capital returned
  each cycle. NORCO could repay from its own cash from Year 2.

## Partners (share of NORCO Egypt profit)

OjOMoney **15%** (revised from 20% in v11; agreed range 12–15%, runs all sales) · Mahmoud Sherif 10% ·
Mohamad Higazi 10% · Nour Al Agha / founding partner 65%. A new equity investor dilutes these pro-rata.

## Points to confirm

- Valuation and equity split are illustrative, subject to the shareholders' agreement.
- Egypt corporate tax (22.5%) and UAE tax (9%, conservative) are added here; v11 shows Egypt profit before tax.
- 5th Settlement rents are placeholders in v11; Egypt overhead is lean.
- The order plan and 4-month sell-through are this plan's assumptions; v11 models one steady year of 6 orders.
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
