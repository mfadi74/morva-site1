"""Draft cost-plus price build (founder, 26 Dec 2026): cash wholesale = cost x 1.15, wholesale = x 1.07, retail = x 1.25."""
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
import model as M

V17_ITEMS = [  # code, category, product, spec, install?, supplier FOB basis (v17 Price Build), units per container
    ("VW001", "Battery", "VT48100E-W", "5.12 kWh", "N", 616, 0), ("VW002", "Battery", "VE51100L", "5.12 kWh", "Y", 717.2, 70),
    ("VW003", "Battery", "VE51200L", "10.24 kWh", "Y", 1144, 24), ("VW004", "Battery", "VE51314L", "16.07 kWh", "Y", 1509.2, 32),
    ("VW005-01", "Inverter", "VEH-T20KA3-LV", "20 kW / PV 40 kW", "Y", 1939.3, 24), ("VW005-02", "Inverter", "VEH-T5KA3-LV", "5 kW / PV 10 kW", "Y", 1314.5, 0),
    ("VW005-03", "Inverter", "VEH-T6KA3-LV", "6 kW / PV 12 kW", "Y", 1355.2, 0), ("VW005-04", "Inverter", "VEH-T8KA3-LV", "8 kW / PV 16 kW", "Y", 1447.6, 0),
    ("VW005-05", "Inverter", "VEH-T10KA3-LV", "10 kW / PV 20 kW", "Y", 1509.2, 0), ("VW005-06", "Inverter", "VEH-T12KA3-LV", "12 kW / PV 24 kW", "Y", 1685.2, 0),
    ("VW005-07", "Inverter", "VEH-T15KA3-LV", "15 kW / PV 30 kW", "Y", 1685.2, 0), ("VW005-08", "Inverter", "VEH-T17KA3-LV", "17 kW / PV 34 kW", "Y", 1939.3, 0),
    ("VW006-01", "Inverter", "HEH-S6KB3-LV", "Hybrid 6 kW", "Y", 414.7, 102), ("VW006-02", "Inverter", "HEH-S8KB3-LV", "Hybrid 8 kW", "Y", 586.3, 0),
    ("VW006-03", "Inverter", "HEH-S10KB3-LV", "Hybrid 10 kW", "Y", 723.8, 0), ("VW023-01", "Inverter", "VEH-S5KA3-LV", "Hybrid 5 kW / PV 10 kW", "Y", 602.8, 0),
    ("VW023-02", "Inverter", "VEH-S6KA3-LV", "Hybrid 6 kW / PV 12 kW", "Y", 609.4, 0), ("VW023-03", "Inverter", "VEH-S8KA3-LV", "Hybrid 8 kW / PV 16 kW", "Y", 916.3, 0),
    ("VW007", "All-in-one", "VEP500W", "RESCUBE 500 W / 1 kWh", "N", 176, 40), ("VW008", "All-in-one", "VEP1K20", "RESCUBE 1 kW / 2 kWh", "N", 379.5, 80),
    ("VW009", "HV Box", "VCCU200-F05-SE", "64314, 20 kWh battery", "Y", 1400, 0), ("VW011", "Battery", "VEC64314SE (5~13)", "", "N", 160, 0),
    ("VW012", "C&I battery cabinet", "VEB 704-221KWh", "221 kWh", "Y", 27300, 0), ("VW013", "C&I battery cabinet", "VEB 832-261KWh", "261 kWh", "Y", 31350, 0),
    ("VW014", "Inverter", "S6-EH3P50K-H", "50 kW", "N", 3995, 0), ("VW015", "Inverter", "S6-EH3P125K10-NV-YD-H", "125 kW", "Y", 8800, 0),
    ("VW016", "Power system", "Integrated power system", "36 kW", "Y", 2426.25, 0), ("VW017", "Smart features", "GPS, Bluetooth, Gyro, LCD", "", "N", 103.75, 0),
    ("VW018", "Battery", "VT48100E", "48 V 100 Ah", "N", 562.5, 0), ("VW019", "Telecom battery cabinet", "Outdoor cabinet-1", "", "Y", 2738.75, 0),
    ("VW020", "Telecom battery cabinet", "Outdoor cabinet-2", "", "Y", 2555, 0), ("VW021", "Rectifier", "ZHS484KG-2", "4 kW", "N", 172.5, 0),
    ("VW022", "Solar", "ZHS483KG", "3 kW", "N", 180, 0),
]
DUTY0 = ("Inverter", "Rectifier", "Solar")          # 0% duty; everything else (batteries, cabinets, systems) 5%
assert abs(sum(f * q for *_, f, q in V17_ITEMS) - M.FOB_PO) < 1                      # ties to the plan's container

NAVY, GOLD, MUTED = "0F2942", "C8892A", "5C5B57"
INPUT = PatternFill("solid", fgColor="FFF4CC"); HEAD = PatternFill("solid", fgColor=NAVY); BAND = PatternFill("solid", fgColor="EEF2F6")
thin = Side(style="thin", color="D5D9DE"); BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
USD, USD0, EGP, PCT = '#,##0.00', '#,##0', '#,##0', '0.0%'
def c(ws, ref, v, bold=False, fmt=None, fill=None, color="1A1A19", wrap=False, align=None, size=10, border=True):
    x = ws[ref]; x.value = v; x.font = Font(name="Calibri", size=size, bold=bold, color=color)
    if fmt: x.number_format = fmt
    if fill: x.fill = fill
    if border: x.border = BOX
    x.alignment = Alignment(wrap_text=wrap, vertical="center", horizontal=align or ("right" if isinstance(v, (int, float)) or (isinstance(v, str) and v.startswith("=")) else "left"))
    return x

wb = openpyxl.Workbook()
# ---------------------------------------------------------------- Inputs
ws = wb.active; ws.title = "Inputs"
c(ws, "A1", "NORCO Egypt — draft price build from our costs", True, size=14, color=NAVY, border=False)
c(ws, "A2", "Draft for the founder to check (26 Dec 2026). Yellow cells are inputs; change them and every price updates.", size=9, color=MUTED, border=False)
inputs = [
    ("fx", "EGP per USD", M.FX, '0.00', "Plan rate"),
    ("sup", "Supplier mark-up on the FOB basis", M.SUPPLY_MARGIN, PCT, "FOB cost = basis x 1.30 (agreed supplier price)"),
    ("frt", "Sea freight & insurance per container (USD)", M.FREIGHT_PO, USD0, "Founder's cost model"),
    ("upc", "Units per container", M.UNITS_PER_CONTAINER, USD0, "Freight shared equally per unit"),
    ("dut", "Customs duty — batteries, cabinets, systems", M.DUTY_BATTERY, PCT, "On CIF; inverters, rectifiers and solar 0% (set per row on the next sheet)"),
    ("hdl", "Clearance & handling", M.HANDLING_RATE, PCT, "On CIF"),
    ("ins", "Installation per complete system (EGP)", 12500, EGP, "Battery + inverter; half charged to each installed unit"),
    ("dlv", "Delivery per unit (EGP)", 1500, EGP, "Every unit"),
    ("fix", "Year-1 running costs (USD): staff, premises, marketing", round(M.EGYPT_STAFF[0] + M.EGYPT_PREMISES[0] + M.MARKETING[0]), USD0, "From the plan (2027)"),
    ("lan", "Year-1 landed cost of goods (USD)", round(6 * M.LANDED_PO), USD0, "6 containers x landed cost"),
    ("ovh_on", "Include running costs in the cost? (1 = yes, 0 = no)", 1, '0', "Running costs spread as a % of landed cost"),
    ("m1", "Cash wholesale (Raya) mark-up on cost", 0.15, PCT, "Founder"),
    ("m2", "Wholesale mark-up on cash wholesale", 0.07, PCT, "Founder"),
    ("m3", "Retail mark-up on wholesale", 0.25, PCT, "Founder"),
    ("vat", "VAT added on top", M.VAT_RATE, PCT, "Founder: VAT on top of the prices"),
]
for i, h in enumerate(["Input", "Value", "Note"]): c(ws, f"{'ABC'[i]}4", h, True, fill=HEAD, color="FFFFFF")
REF = {}
for k, (key, lab, v, fm, note) in enumerate(inputs):
    r = 5 + k; c(ws, f"A{r}", lab); c(ws, f"B{r}", v, fmt=fm, fill=INPUT); c(ws, f"C{r}", note, size=9, color=MUTED)
    REF[key] = f"Inputs!$B${r}"
r = 5 + len(inputs)
c(ws, f"A{r}", "Running costs as % of landed cost (used in the cost)", True); c(ws, f"B{r}", f"={REF['fix']}/{REF['lan']}*{REF['ovh_on']}", True, fmt=PCT)
c(ws, f"C{r}", "Year-1 running costs ÷ Year-1 landed cost", size=9, color=MUTED); REF["ovh"] = f"Inputs!$B${r}"
ws.column_dimensions["A"].width = 52; ws.column_dimensions["B"].width = 14; ws.column_dimensions["C"].width = 62

# ---------------------------------------------------------------- Price Build
ws = wb.create_sheet("Price Build")
c(ws, "A1", "Price build per unit — USD, then EGP", True, size=14, color=NAVY, border=False)
c(ws, "A2", "Cost = FOB cost + freight + duty + handling + installation & delivery + share of running costs. Import VAT is recovered, so it is not a cost. "
             "Cash wholesale = cost x 1.15 · Wholesale = cash wholesale x 1.07 · Retail = wholesale x 1.25. Prices before VAT unless marked.", size=9, color=MUTED, border=False)
H = ["Code", "Category", "Product", "Spec", "Units / container", "Installed? (Y/N)", "FOB cost (supplier)", "Freight", "CIF", "Duty rate",
     "Duty", "Handling", "Landed cost", "Installation & delivery", "Running costs share", "TOTAL COST",
     "Cash wholesale USD", "Wholesale USD", "Retail USD", "Cash wholesale EGP", "Wholesale EGP", "Retail EGP",
     "Retail EGP incl. VAT", "Profit / unit, cash wholesale (USD)"]
for i, h in enumerate(H): c(ws, f"{get_column_letter(i+1)}4", h, True, fill=HEAD, color="FFFFFF", wrap=True, align="center", size=9)
ws.row_dimensions[4].height = 42
first = 5
for k, (code, cat, prod, spec, inst, fob, q) in enumerate(V17_ITEMS):
    r = first + k; fill = BAND if q else None
    for col, v in zip("ABCD", (code, cat, prod, spec)): c(ws, f"{col}{r}", v, fill=fill, size=9)
    c(ws, f"E{r}", q, fmt='0', size=9, fill=fill)
    c(ws, f"F{r}", inst, fill=INPUT, size=9, align="center")
    c(ws, f"G{r}", f"={fob}*(1+{REF['sup']})", fmt=USD, size=9)
    c(ws, f"H{r}", f"={REF['frt']}/{REF['upc']}", fmt=USD, size=9)
    c(ws, f"I{r}", f"=G{r}+H{r}", fmt=USD, size=9)
    c(ws, f"J{r}", 0 if cat in DUTY0 else f"={REF['dut']}", fmt='0%', fill=INPUT, size=9)
    c(ws, f"K{r}", f"=I{r}*J{r}", fmt=USD, size=9)
    c(ws, f"L{r}", f"=I{r}*{REF['hdl']}", fmt=USD, size=9)
    c(ws, f"M{r}", f"=I{r}+K{r}+L{r}", fmt=USD, size=9)
    c(ws, f"N{r}", f"=(IF(F{r}=\"Y\",{REF['ins']}/2,0)+{REF['dlv']})/{REF['fx']}", fmt=USD, size=9)
    c(ws, f"O{r}", f"=M{r}*{REF['ovh']}", fmt=USD, size=9)
    c(ws, f"P{r}", f"=M{r}+N{r}+O{r}", True, fmt=USD, size=9)
    c(ws, f"Q{r}", f"=P{r}*(1+{REF['m1']})", True, fmt=USD, size=9)
    c(ws, f"R{r}", f"=Q{r}*(1+{REF['m2']})", fmt=USD, size=9)
    c(ws, f"S{r}", f"=R{r}*(1+{REF['m3']})", fmt=USD, size=9)
    for col, src in (("T", "Q"), ("U", "R"), ("V", "S")): c(ws, f"{col}{r}", f"=ROUND({src}{r}*{REF['fx']},-1)", True, fmt=EGP, size=9)
    c(ws, f"W{r}", f"=ROUND(V{r}*(1+{REF['vat']}),-1)", fmt=EGP, size=9)
    c(ws, f"X{r}", f"=Q{r}-P{r}", fmt=USD, size=9)
last = first + len(V17_ITEMS) - 1
r = last + 2
c(ws, f"A{r}", "Shaded rows are the products in the current container (372 units). The FOB basis per item is the founder's v17 cost model; the container total ties to the plan.", size=9, color=MUTED, border=False)
c(ws, f"A{r+1}", "Duty: 5% on batteries, cabinets and systems, 0% on inverters, rectifiers and solar controllers — change per row in column J if a product code differs.", size=9, color=MUTED, border=False)
c(ws, f"A{r+2}", "Not in the cost: the 2.5% sales commission on wholesale and retail sales (paid from the margin), and corporate tax.", size=9, color=MUTED, border=False)
for col, w in zip("ABCDEFGHIJKLMNOPQRSTUVWX", [10, 16, 20, 18, 9, 9, 11, 9, 11, 7, 9, 9, 11, 11, 11, 12, 12, 12, 12, 12, 12, 12, 12, 12]):
    ws.column_dimensions[col].width = w
ws.freeze_panes = "E5"

# ---------------------------------------------------------------- Container check
ws = wb.create_sheet("Container Check")
c(ws, "A1", "One container (372 units) at the draft prices", True, size=14, color=NAVY, border=False)
c(ws, "A2", "Sales mix as in the plan: 70% Raya at the cash-wholesale price, 20% wholesale, 10% retail. Compared with the plan's current figures.", size=9, color=MUTED, border=False)
for i, h in enumerate(["USD per container", "Draft prices", "Plan now (New Price2027)", "Difference"]):
    c(ws, f"{'ABCD'[i]}4", h, True, fill=HEAD, color="FFFFFF", wrap=True, align="center")
PB = "'Price Build'!"
rng = lambda col: f"{PB}${col}${first}:${col}${last}"
rows = [
    ("Sales — Raya, cash wholesale (70%)", f"=0.7*SUMPRODUCT({rng('E')},{rng('Q')})", M.PC["rev_cash"]),
    ("Sales — wholesale (20%)", f"=0.2*SUMPRODUCT({rng('E')},{rng('R')})", M.PC["rev_wholesale"]),
    ("Sales — retail (10%)", f"=0.1*SUMPRODUCT({rng('E')},{rng('S')})", M.PC["rev_retail"]),
    ("Net sales (before VAT)", "=SUM(B5:B7)", M.PC["net_revenue"]),
    ("Landed cost of goods", f"=-SUMPRODUCT({rng('E')},{rng('M')})", -M.LANDED_PO),
    ("Installation & delivery", f"=-SUMPRODUCT({rng('E')},{rng('N')})", -(M.PC["installation"] + M.PC["delivery"])),
    ("Sales commission (2.5% of wholesale and retail)", "=-0.025*(B6+B7)", -M.PC["ojo_fee"]),
    ("Contribution before running costs", "=SUM(B8:B11)", M.PC["gross_contrib"]),
    ("Running costs share (in the cost)", f"=-SUMPRODUCT({rng('E')},{rng('O')})", None),
    ("Profit after running costs, before tax", "=B12+B13", None),
]
for k, (lab, f, plan) in enumerate(rows):
    r = 5 + k; bold = lab.startswith(("Net", "Contribution", "Profit"))
    c(ws, f"A{r}", lab, bold); c(ws, f"B{r}", f, bold, fmt=USD0)
    c(ws, f"C{r}", round(plan) if plan is not None else "", bold, fmt=USD0)
    c(ws, f"D{r}", f"=B{r}-C{r}" if plan is not None else "", bold, fmt=USD0)
r = 5 + len(rows) + 1
c(ws, f"A{r}", "Margin on net sales, after running costs", True); c(ws, f"B{r}", "=B14/B8", True, fmt=PCT)
c(ws, f"A{r+2}", "The plan's current figures use the New Price2027 sheet prices (before VAT). In the plan, running costs are counted once a year, not per unit.", size=9, color=MUTED, border=False)
ws.column_dimensions["A"].width = 50
for col in "BCD": ws.column_dimensions[col].width = 18

OUT = "../NORCO_Price_Build_Draft.xlsx"
wb.save(OUT); print("saved", OUT)
