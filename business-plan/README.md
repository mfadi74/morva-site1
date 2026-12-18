# NORCO Egypt — Haier Energy / Vestwoods Business Plan & Investor Package (v11)

Five-year plan (January 2027 – December 2031) for **NORCO Egypt (Norco Trade and Export)** only: Vestwoods (Haier Energy)
batteries and inverters sold installed and serviced through retail chains (Raya, B.TECH), electrical showrooms (I LOCK network),
dealers and the 6th October showroom. The investor invests in NORCO Egypt only.

**Sources:** the founder's v17 pricing & cost model (17 Dec 2026: per-container costs, installation per system, fixed costs);
the December 2026 price list; the founder's instructions (17–19 Dec 2026: invested capital, staff, shares, supplier terms,
Raya/chain payment terms); OjOMoney's services contract and partnership scenarios; market research (see below).

## Deliverables

| File | What it is |
|------|------------|
| **NORCO_Vestwoods_Business_Plan.docx** | 28-page plan: one-page investor pitch, summary, ownership & capital increase, money already invested, market analysis with market size & share, Egypt price study, products & channels, marketing strategy (Raya, B.TECH, I LOCK, showrooms) with a Year-1 monthly budget, sales plan & supplier terms, installation & after-sales contract, staffing & running costs, financial plan, the investment, investor share & OjOMoney, risks, roadmap. |
| **NORCO_Vestwoods_Investor_Model.xlsx** | 20 formula-driven sheets, incl. Invested Capital, Investment & Use of Funds, Sales & Orders, Price List, Market Prices, Unit Economics (per container), Market Size & Share, Staff Plan, Operating Costs, 5-Year P&L, Cash Flow Year 1, 5Y Cash Flow, After-Sales Service, OjOMoney, Investor Shares, Sensitivity, Marketing Plan. |
| **Arabic versions (`*_AR`)** | Right-to-left Arabic copies of the business plan (`NORCO_Vestwoods_Business_Plan_AR.docx`), the workbook (`NORCO_Vestwoods_Investor_Model_AR.xlsx`, Arabic sheet names, identical figures and formulas) and the brief (`NORCO_Vestwoods_Investor_Brief_AR.html / .pdf`), with Arabic charts in `assets_ar/`. Built from the same model and builders with `NORCO_LANG=ar`. |
| **NORCO_Egypt_Marketing_Plan_AR.docx** | Arabic marketing plan (right-to-left, 4 pages): strategy, target partners (Raya, B.TECH, I LOCK, electrical showrooms), partner offer, Year-1 calendar, budget by activity and by month, budget by year, KPIs. Built by `build/build_marketing_ar.py` from the same model. |
| **NORCO_Vestwoods_Investor_Brief.html / .pdf** | Short visual brief (light/dark, phone-friendly; 4-page A4 PDF). |
| **assets/** | Eight charts. |

## Headline numbers (with the investment)

- FOB cost (supplier price) USD 327,856 a container + freight USD 9,300 = CIF cost USD 337,156; + Egypt import costs → landed USD 380,074 a container (v17). Supplier credit: 10% at order, 90% after 90 days from January 2027.
- Already invested by the founders **USD 491,616**: pre-op 10,433; first shipment 325,806 FOB + 9,300 freight (335,106 CIF) + 70,000 customs (incl. VAT) + 10,000 handling; other one-time costs 20,000; CRM 25,000; Aug–Dec 2026 costs 21,077.
- Sales: 1 container every 2 months; 2 every 2 months from Oct 2028; 3 every 2 months from Oct 2030 (containers sold 6, 7.5, 12, 13.5, 18). Raya (70% of chain sales) pays cash; others 60 days.
- Staff: CEO USD 6,000, CFO USD 4,000, COO USD 2,500, sales executive EGP 25,000, accountant EGP 15,000. Fixed costs per v17 plus small office (EGP 25,000) and cleaning company (EGP 21,500.0).
- Revenue **$3.3M → $9.9M** a year (**$31.3M** over 5 years); net profit after tax **$4.2M** (NORCO Egypt only). Profit is paid out each December: the investor's 30% share returns the full USD 650,000 by 2030 (Year 4; USD 819K paid 2027–2030).
- Office rent about EGP 500,000 a year. Costs added 18 Dec 2026: an administrative assistant (EGP 18,000), a driver (EGP 12,000) and an office boy (EGP 6,000) a month; office furniture & computers USD 25,000; two company cars (Toyota Land Cruiser and Corolla) USD 140,000 plus about EGP 30,000 a month to run; marketing USD 60,000 / 100,000 / 100,000 / 120,000 / 150,000 a year; from 2028 incl. TV, promotional products and outdoor, print & radio.
- Funding need (lowest cash, no outside money): **USD 265,270** in Apr-27; with the USD 650,000 investment, cash stays above USD 112,509 after the December profit payouts (lowest Jan-29).

## Market size and share

Egypt battery market USD 728M (2025), +18.4% a year (Next Move Strategy Consulting) → about USD 1.0B in 2027 and USD 2.0B in 2031.
Lithium storage for homes & businesses assumed at 15% → NORCO's share 2.8% (2027) to 4.5% (2031).

## The offer

- **Investor: USD 650,000 in December 2026 for 30%** of NORCO Egypt; implied value before the investment USD 1,390,000; 48% IRR, 5.3×.
- Shares after the investment: Nour Al Agha 55%, Mahmoud Sherif 5%, Mohamad Higazi 5%, OjOMoney 5%, investor 30%.
- **Investor pitch:** one-page pitch at the front of the business plan, and a 13-slide pitch deck (Slides artifact).

## Important finding — market prices

Egypt prices collected online and on social media (Ultra Solar Egypt list 27 Nov 2026, Solar Market Egypt, Power
Shop EG) show NORCO's battery and 20 kW inverter prices at **about 1.5–1.7× comparable products** even after
removing installation and delivery. The plan uses the new price list (Dec 2026); Egypt profit reaches zero at a price cut of about
19%. Cost and pricing actions are in Section 5.3 of the plan.

## Rebuilding

```bash
python3 -m pip install openpyxl python-docx matplotlib numpy
cd build
python3 model.py && python3 charts.py && python3 build_xlsx.py && python3 build_docx.py && python3 build_html.py
# Arabic, right-to-left versions (needs matplotlib 3.11+ for Arabic chart text):
for b in charts build_xlsx build_docx build_html; do NORCO_LANG=ar python3 $b.py; done
```

`build/model.py` is the single source of truth (60-month cash engine).

### Arabic translations

Every text in the plan, workbook, brief and charts passes through `build/i18n.py`. With `NORCO_LANG=ar` it is looked up in `build/ar_text.py`, keyed by the English text with each number as a slot (`⟦0⟧`), so the Arabic picks up new figures by itself. If an English sentence changes or a new one is added, the Arabic build stops and lists it in `build/ar_missing.json`: add its Arabic in a file under `build/ar_parts/` (keyed by the English text) and run `python3 merge_ar.py <keys.json>`, or add it to `ar_text.py` directly. `rtl_docx.py`, `rtl_xlsx.py` and `rtl_html.py` turn the outputs right to left.
