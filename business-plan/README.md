# NORCO Egypt — Haier Energy / Vestwoods Business Plan & Investor Package (v11)

Five-year plan (January 2027 – December 2031) for **NORCO Egypt (Norco Trade and Export)** only: Vestwoods (Haier Energy)
batteries and inverters sold installed and delivered through retail chains (Raya, B.TECH), electrical showrooms (I LOCK network),
dealers and the 6th October showroom. The investor invests in NORCO Egypt only.

**Sources:** the founder's v17 pricing & cost model (17 Dec 2026: per-container costs, installation per system, fixed costs);
the December 2026 price list; the founder's instructions (17–19 Dec 2026: invested capital, staff, shares, supplier terms,
Raya/chain payment terms); OjOMoney's services contract and partnership scenarios; market research (see below).

## Deliverables

| File | What it is |
|------|------------|
| **NORCO_Vestwoods_Business_Plan.docx** | 28-page plan: one-page investor pitch, summary, ownership & capital increase, money already invested, market analysis with market size & share, Egypt price study, products & channels, marketing strategy (Raya, B.TECH, I LOCK, showrooms) with a Year-1 monthly budget, sales plan & supplier terms, installation & warranty, staffing & running costs, financial plan, the investment, investor share, risks, roadmap. |
| **NORCO_Vestwoods_Investor_Model.xlsx** | 18 formula-driven sheets, incl. Invested Capital, Investment & Use of Funds, Sales & Orders, Price List, Market Prices, Unit Economics (per container), Market Size & Share, Staff Plan, Operating Costs, 5-Year P&L, Cash Flow Year 1, 5Y Cash Flow, Investor Shares, Sensitivity, Marketing Plan. |
| **Arabic versions (`*_AR`)** | Right-to-left Arabic copies of the business plan (`NORCO_Vestwoods_Business_Plan_AR.docx`), the workbook (`NORCO_Vestwoods_Investor_Model_AR.xlsx`, Arabic sheet names, identical figures and formulas) and the brief (`NORCO_Vestwoods_Investor_Brief_AR.html / .pdf`), with Arabic charts in `assets_ar/`. Built from the same model and builders with `NORCO_LANG=ar`. |
| **NORCO_Egypt_Marketing_Plan_AR.docx** | Arabic marketing plan (right-to-left, 4 pages): strategy, target partners (Raya, B.TECH, I LOCK, electrical showrooms), partner offer, Year-1 calendar, budget by activity and by month, budget by year, KPIs. Built by `build/build_marketing_ar.py` from the same model. |
| **NORCO_Vestwoods_Investor_Brief.html / .pdf** | Short visual brief (light/dark, phone-friendly; 4-page A4 PDF). |
| **assets/** | Eight charts. |

## Headline numbers (with the investment) — v12, founder 19 Dec 2026

- Containers arrive every two months: the first (already paid) mid-January 2027, then March, May, July, September, November… One at a time to Sep 2028, two from Nov 2028, three from Nov 2030 → **6, 7, 12, 13, 18** containers a year.
- Supplier: FOB USD 327,856 + freight 9,300 = CIF USD 337,156 a container (prices kept as they are). 2027 containers paid in full on delivery; from 2028 20% at order and 80% 60 days later.
- Egypt import costs (NORCO imports in its own name after the first container): duty 5% on batteries, 0% on inverters, handling 1.5%, VAT 14% recovered → landed USD 353,133 a container. An importing company would add 5% (not used).
- Sales mix: 70% Raya (cash-wholesale price, cash on delivery), 20% wholesale (60-day credit), 10% retail (cash). USD 5,000 a month for social media operations; after-sales service by OjOMoney. No cleaning company.
- OjOMoney (no shares) provides services: 2% of the B2B sales it signs, paid when the payment is collected; after-sales EGP 150,000/month; accounting EGP 40,000/month; auditor EGP 50,000/quarter; tax filings EGP 200,000/year; registrations & go-to-market and after-sales system development EGP 250,000 each, once. No in-house accountant (seven staff).
- Already invested by the founders **USD 501,616**: incl. first-shipment customs USD 50,000, CRM USD 40,000, social media set-up USD 10,000, after-sales system USD 5,000.
- Revenue **$3.2M → $9.5M** a year (**$29.5M** over 5 years); net profit after tax **$4.4M**. Profit paid out each December; the investor's 30% share returns the USD 650,000 by 2030 (USD 853K paid 2027–2030).
- Investment USD 650,000: USD 56,000 in December 2026, USD 594,000 in early February 2027. The two cars are bought in February 2027, after the second payment; lowest cash about USD 158,000 (January 2027).

## Market size and share

Egypt battery market USD 728M (2025), +18.4% a year (Next Move Strategy Consulting) → about USD 1.0B in 2027 and USD 2.0B in 2031.
Lithium storage for homes & businesses assumed at 15% → NORCO's share 2.1% (2027) to 3.2% (2031).

## The offer

- **Investor: USD 650,000 (Dec 2026 – Feb 2027) for 30%** of NORCO Egypt; implied value before the investment USD 1,516,667; 50% IRR, 5.7×.
- Shares after the investment: Nour Al Agha 60%, Mahmoud Sherif 5%, Mohamad Higazi 5%, investor 30%.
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
