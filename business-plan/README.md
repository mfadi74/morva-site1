# NORCO — Haier Energy / Vestwoods Business Plan & Investor Package (v9)

Five-year plan (January 2027 – December 2031) for the Haier Energy / Vestwoods project: NORCO Egypt (installed,
delivered and serviced sales through cash clients, wholesale dealers and showrooms) and NOR CO General Trading
L.L.C. (UAE, Meydan Free Zone), which supplies Egypt and sells wholesale to Sudan, Algeria and Libya.

**Sources, in order of precedence:** the founder's v11 pricing & cost model (Dec 2026); the founder's Dec 2026
instructions (OjOMoney 12–15%, first shipment, USD 57,000 customs, Scenarios A and B); the earlier V4 plan and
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

- Founders' invested capital **USD 471,009** = pre-op 14,517 + first shipment at UAE price 399,492 (USD 295,920 factory price CIF + 35%) + customs & handling 57,000.
- Egypt orders every 3 months: 2 containers in 2027 rising to 4 by 2030 (containers ordered 7.1, 12.0, 14.0, 16.0, 16.0).
- Sudan, Algeria, Libya from 2028: 2 containers every 3 months each (24 a year).
- Staff: CEO USD 6,000, CFO 4,000, Sales Manager 2,500, Operations Manager 2,500 a month + Egypt team (14 people in 2027; USD 207,404 a year).
- Revenue **$3.3M → $17.9M** a year (**$68.7M** over 5 years); net profit after tax **$15.4M**.
- Funding need (lowest cash, no outside money): **USD 464,338** in month 7.

## Scenarios

- **A — full budget USD 700,000 for a share of the project.** Suggested pre-money USD 6,180,000.0 (midpoint of cost basis 471,009 and 4× 2028 profit 11,890,000.0) → **10.2%**; 40% IRR, 4.6×. Includes the after-sales unit (feasible, profitable from Year 2).
- **B — order finance USD 550,000:** 10% after 6 months, 20% after a year (USD 220,000 over 24 months), capital returned month 24; partners fund the USD 83,300 set-up.

## Important finding — market prices

Egypt prices collected online and on social media (Ultra Solar Egypt list 27 Nov 2026, Solar Market Egypt, Power
Shop EG) show NORCO's v11 battery and 20 kW inverter prices at **about 1.6–2.2× comparable products** even after
removing installation and delivery. The plan keeps v11 prices; Egypt profit reaches zero at a price cut of about
17%. Cost and pricing actions are in Section 5.3 of the plan.

## Rebuilding

```bash
python3 -m pip install openpyxl python-docx matplotlib numpy
cd build
python3 model.py && python3 charts.py && python3 build_xlsx.py && python3 build_docx.py && python3 build_html.py
```

`build/model.py` is the single source of truth (60-month cash engine).
