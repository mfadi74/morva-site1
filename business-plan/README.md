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
- Plan Jan 2027 – Dec 2031, Egypt only. Sales: 1 container every 2 months to Aug 2027, then 3 a quarter, +20% a year; October 2027 order cut by 1 container (containers sold 7.7, 13.7, 17.3, 20.7, 24.9). Raya (70% of chain sales) pays cash on delivery; B.TECH and other showrooms 60 days.
- Staff (18 Dec 2026): CEO USD 6,000, CFO USD 4,000, COO USD 2,500, sales executive EGP 25,000, accountant EGP 15,000 (USD 158,769 a year). Installation & after-sales outsourced under one service contract; cleaning company EGP 21,500.0 a month (official minimum wage EGP 8,500 + insurance, margin, VAT); small office EGP 25,000; no 5th Settlement showroom.
- New price list (18 Dec 2026): about 6.7% less revenue per order than v11. Revenue **$4.2M → $13.7M** a year (**$46.3M** over 5 years); net profit after tax **$9.6M**.
- Funding need (lowest cash, no outside money): **USD 514,127** in Oct-27; the USD 650,000 investment leaves a USD 135,873 cushion.

## The offer (shares only)

- **Investor: USD 650,000 in December 2026 for 30%** (founder, 18 Dec 2026); implied company value before the investment USD 1,360,000; 67% IRR, 9.9×.
- **OjOMoney:** registrations, sales contracts, B2B, B2C for new shares (no cash fees). Services valued at USD 154,874 from OjOMoney's own fee list (its formula gives 10%).
- **Shares after the investment (agreed 18 Dec 2026):** Nour Al Agha 55%, Mahmoud Sherif 5%, Mohamad Higazi 5%, OjOMoney 5%, investor 30%. Registered today: 80 / 10 / 10.
- Exports (Sudan, Algeria, Libya) are upside only: 5-year profit would be $16.5M.
- **Marketing:** sell mainly through retail chains and electrical showrooms — Raya (62 branches), B.TECH (instalment offers), the I LOCK dealer network (contact: Mena) and independent showrooms; Year-1 budget USD 60,000.

## Important finding — market prices

Egypt prices collected online and on social media (Ultra Solar Egypt list 27 Nov 2026, Solar Market Egypt, Power
Shop EG) show NORCO's battery and 20 kW inverter prices at **about 1.5–1.7× comparable products** even after
removing installation and delivery. The plan uses the new price list (Dec 2026); Egypt profit reaches zero at a price cut of about
12%. Cost and pricing actions are in Section 5.3 of the plan.

## Rebuilding

```bash
python3 -m pip install openpyxl python-docx matplotlib numpy
cd build
python3 model.py && python3 charts.py && python3 build_xlsx.py && python3 build_docx.py && python3 build_html.py
```

`build/model.py` is the single source of truth (60-month cash engine).
