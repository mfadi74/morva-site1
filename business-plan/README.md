# NORCO — Haier Energy / Vestwoods Business Plan & Investor Package (v9)

Five-year plan (February 2027 – January 2032; plan years run February–January) for the Haier Energy / Vestwoods project: NORCO Egypt (installed,
delivered and serviced sales through cash clients, wholesale dealers and showrooms) and NOR CO General Trading
L.L.C. (UAE, Meydan Free Zone), which supplies Egypt and sells wholesale to Sudan, Algeria and Libya.

**Sources, in order of precedence:** the founder's v11 pricing & cost model (Dec 2026); the founder's Dec 2026
instructions (OjOMoney 12–15%, first shipment, customs & handling, Scenarios A and B); the earlier V4 plan and
models (pre-operation investment, export markets and terms, supplier credit, cash-flow layout); the founder's
Dec 2026 instructions on staffing, first order, order cadence and export start.

## Deliverables

| File | What it is |
|------|------------|
| **NORCO_Vestwoods_Business_Plan.docx** | 24-page plan in 15 sections: summary, ownership & readiness, pre-operation investment, markets & SWOT, Egypt market price study, products & channels, marketing plan, operations & supplier terms, after-sales service, staffing, financial plan (P&L, Year-1 monthly and 5-year cash flow, sensitivity), budget, Scenarios A & B, risks, roadmap. |
| **NORCO_Vestwoods_Investor_Model.xlsx** | 18 formula-driven sheets, incl. Pre-Op Investment, Budget & Use of Funds, Market Prices, Export Markets, Staff Plan, 5-Year P&L, Cash Flow Year 1, 5Y Cash Flow, After-Sales Service, Scenario A, Scenario B, Sensitivity, Marketing Plan. |
| **NORCO_Vestwoods_Investor_Brief.html / .pdf** | Short visual brief (light/dark, phone-friendly; 4-page A4 PDF). |
| **assets/** | Eight charts. |

## Headline numbers (Scenario A)

- Founders' invested capital **USD 438,409** = pre-op 14,517 + first shipment at UAE price 350,892 (USD 259,920 CIF Egypt + 35%) + customs & handling 73,000.
- Egypt orders every 3 months: 2 containers in Year 1 rising to 4 by Year 4 (containers ordered 7.0, 12.0, 14.0, 16.0, 16.0).
- Sudan, Algeria, Libya from Year 2 (Feb 2028): 2 containers every 3 months each (24 a year).
- Staff: CEO USD 6,000, CFO 4,000, Sales Manager 2,500, Operations Manager 2,500 a month + Egypt team incl. receptionist (15 people in Year 1; USD 212,227 a year).
- Monthly running costs (showrooms, warehouse, office, utilities, insurance, audit, car, travel): EGP 223,000 a month in Year 1 (USD 41,169 a year) — Operating Costs sheet.
- One-time set-up USD 110,846, including USD 8,000 factory registration (GOEIC).
- Revenue **$3.2M → $17.9M** a year (**$68.6M** over 5 years); net profit after tax **$15.2M**.
- Funding need (lowest cash, no outside money): **USD 577,206** in month 7 (Aug-27).

## Scenarios

- **A — full budget USD 800,000 for a share of the project.** Suggested pre-money USD 6,110,000 (midpoint of cost basis 438,409 and 4× Year-2 profit 11,790,000) → **11.6%**; 40% IRR, 4.6×.
- **B — order finance USD 650,000:** 10% after 6 months, 20% after a year (USD 260,000 over 24 months), capital returned month 24; partners fund the USD 110,846 set-up.

## Important finding — market prices

Egypt prices collected online and on social media (Ultra Solar Egypt list 27 Nov 2026, Solar Market Egypt, Power
Shop EG) show NORCO's v11 battery and 20 kW inverter prices at **about 1.6–2.2× comparable products** even after
removing installation and delivery. The plan keeps v11 prices; Egypt profit reaches zero at a price cut of about
16%. Cost and pricing actions are in Section 5.3 of the plan.

## Rebuilding

```bash
python3 -m pip install openpyxl python-docx matplotlib numpy
cd build
python3 model.py && python3 charts.py && python3 build_xlsx.py && python3 build_docx.py && python3 build_html.py
```

`build/model.py` is the single source of truth (60-month cash engine).
