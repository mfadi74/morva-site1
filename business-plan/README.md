# NORCO — Haier Energy / Vestwoods Business Plan & Investor Package (v9)

Five-year plan (January 2027 – December 2031) for the Haier Energy / Vestwoods project: NORCO Egypt (installed,
delivered and serviced sales through cash clients, wholesale dealers and showrooms) and NOR CO General Trading
L.L.C. (UAE, Meydan Free Zone), which supplies Egypt and sells wholesale to Sudan, Algeria and Libya.

**Sources, in order of precedence:** the founder's v11 pricing & cost model (Dec 2026); the founder's Dec 2026
instructions (OjOMoney 12–15%, first shipment, USD 57,000 customs, Scenarios A and B); the earlier V4 plan and
models (pre-operation investment, export markets and terms, supplier credit, cash-flow layout); the founder's
July 2026 export container counts.

## Deliverables

| File | What it is |
|------|------------|
| **NORCO_Vestwoods_Business_Plan.docx** | 24-page plan in 15 sections: summary, ownership & readiness, pre-operation investment, markets & SWOT, Egypt market price study, products & channels, marketing plan, operations & supplier terms, after-sales service, staffing, financial plan (P&L, Year-1 monthly and 5-year cash flow, sensitivity), budget, Scenarios A & B, risks, roadmap. |
| **NORCO_Vestwoods_Investor_Model.xlsx** | 18 formula-driven sheets, incl. Pre-Op Investment, Budget & Use of Funds, Market Prices, Export Markets, Staff Plan, 5-Year P&L, Cash Flow Year 1, 5Y Cash Flow, After-Sales Service, Scenario A, Scenario B, Sensitivity, Marketing Plan. |
| **NORCO_Vestwoods_Investor_Brief.html / .pdf** | Short visual brief (light/dark, phone-friendly; 4-page A4 PDF). |
| **assets/** | Eight charts. |

## Headline numbers (Scenario A)

- Founders' invested capital **USD 584,017** = pre-op 14,517 + first shipment at UAE price 512,500 (USD 400,000 × 1.025 × 1.25) + customs & handling 57,000.
- Revenue **$6.7M → $24.5M** a year (**$84.5M** over 5 years); net profit after tax **$20.4M**.
- Funding need (lowest cash, no outside money): **USD 792,058** in month 9.

## Scenarios

- **A — full budget USD 1,050,000 for a share of the project.** Suggested pre-money USD 7,580,000.0 (midpoint of cost basis 584,017 and 4× 2028 profit 14,580,000.0) → **12.2%**; 44% IRR, 5.1×. Includes the after-sales unit (feasible, profitable from Year 2).
- **B — order finance USD 900,000:** 10% after 6 months, 20% after a year (USD 360,000 over 24 months), capital returned month 24; partners fund the USD 83,300 set-up.

## Important finding — market prices

Egypt prices collected online and on social media (Ultra Solar Egypt list 27 Nov 2026, Solar Market Egypt, Power
Shop EG) show NORCO's v11 battery and 20 kW inverter prices at **about 1.6–2.2× comparable products** even after
removing installation and delivery. The plan keeps v11 prices; Egypt profit reaches zero at a price cut of about
20%. Cost and pricing actions are in Section 5.3 of the plan.

## Rebuilding

```bash
python3 -m pip install openpyxl python-docx matplotlib numpy
cd build
python3 model.py && python3 charts.py && python3 build_xlsx.py && python3 build_docx.py && python3 build_html.py
```

`build/model.py` is the single source of truth (60-month cash engine).
