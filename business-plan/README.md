# NORCO — Haier Energy / Vestwoods Business Plan & Investor Package (v10)

Five-year plan (January 2027 – December 2031) for the Haier Energy / Vestwoods project in Egypt: NORCO Egypt (installed,
delivered and serviced sales through cash clients, wholesale dealers and showrooms), supplied by NOR CO General Trading
L.L.C. (UAE, Meydan Free Zone). Exports to Sudan, Algeria and Libya are shown as upside only.

**Sources, in order of precedence:** the founder's v11 pricing & cost model (Dec 2026); the founder interview of
17 Dec 2026 (capital already invested, capital increase, sales plan, phased hiring, OjOMoney services for shares,
shares-only offer); OjOMoney's services contract (15 Dec 2026) and partnership scenarios (v26.1); the earlier V4 plan
and models (pre-operation investment, supplier credit, cash-flow layout).

## Deliverables

| File | What it is |
|------|------------|
| **NORCO_Vestwoods_Business_Plan.docx** | 26-page plan in 15 sections: summary, ownership, capital increase & readiness, money already invested, market & SWOT (exports as upside), Egypt market price study, products & channels, marketing plan, sales plan & supplier terms, after-sales service, staffing & running costs, financial plan (P&L, Year-1 monthly and 5-year cash flow, sensitivity), the investment needed, the investor's share & OjOMoney, risks, roadmap. |
| **NORCO_Vestwoods_Investor_Model.xlsx** | 20 formula-driven sheets, incl. Invested Capital, Investment & Use of Funds, Sales & Orders, Market Prices, Export Upside, Staff Plan, Operating Costs, 5-Year P&L, Cash Flow Year 1, 5Y Cash Flow, After-Sales Service, OjOMoney, Investor Shares, Sensitivity, Marketing Plan. |
| **NORCO_Vestwoods_Investor_Brief.html / .pdf** | Short visual brief (light/dark, phone-friendly; 4-page A4 PDF). |
| **assets/** | Eight charts. |

## Headline numbers (with the investment)

- Already invested by the founders **USD 434,231** = pre-op 14,517 + first shipment 347,637 (UAE price) + customs incl. VAT 26,000 + CRM 25,000 + Aug–Dec 2026 rent, manager salary and licences 21,077.
- Capital increase EGP 100,000 → 2,000,000 by end Dec 2026 (+ EGP 665,000 lawyer & paperwork), paid by the investor.
- Plan Jan 2027 – Dec 2031, Egypt only. Sales: 1 container every 2 months to Aug 2027, then 3 a quarter, +20% a year (containers sold 8.0, 14.4, 17.3, 20.7, 24.9).
- Staff phased: core team from Jan 2027; 5th Settlement showroom, its staff and rent from Sep 2027; small office EGP 25,000 a month.
- Revenue **$4.7M → $14.7M** a year (**$50.1M** over 5 years); net profit after tax **$12.3M**.
- Funding need (lowest cash, no outside money): **USD 444,617** in Oct-27.

## The offer (shares only)

- **Investor: USD 650,000 in December 2026 for 12%** of NORCO Egypt (implied company value before the investment USD 4,610,000; cost basis gives 52%, profit basis 7%); 43% IRR, 5.1×.
- **OjOMoney:** registrations, sales contracts, B2B, B2C for new shares (no cash fees). Services valued at USD 160,224 from OjOMoney's own fee list (its formula gives 3%).
- **Shares after the investment (agreed whole numbers):** Nour Al Agha 65%, Mahmoud Sherif 7%, Mohamad Higazi 7%, OjOMoney 9%, investor 12%. Registered today: 80 / 10 / 10.
- Exports (Sudan, Algeria, Libya) are upside only: 5-year profit would be $19.0M.

## Important finding — market prices

Egypt prices collected online and on social media (Ultra Solar Egypt list 27 Nov 2026, Solar Market Egypt, Power
Shop EG) show NORCO's v11 battery and 20 kW inverter prices at **about 1.6–2.2× comparable products** even after
removing installation and delivery. The plan keeps v11 prices; Egypt profit reaches zero at a price cut of about
18%. Cost and pricing actions are in Section 5.3 of the plan.

## Rebuilding

```bash
python3 -m pip install openpyxl python-docx matplotlib numpy
cd build
python3 model.py && python3 charts.py && python3 build_xlsx.py && python3 build_docx.py && python3 build_html.py
```

`build/model.py` is the single source of truth (60-month cash engine).
