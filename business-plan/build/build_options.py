# -*- coding: utf-8 -*-
"""Investor options paper: USD 500,000 for 30% of NORCO Egypt (A) or a fixed 20% a year (B). English and Arabic."""
import os, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import model as M

HERE = os.path.dirname(os.path.abspath(__file__))
NAVY = RGBColor(0x0F, 0x29, 0x42); TEAL = RGBColor(0x0F, 0x6E, 0x6A)
GOLD = RGBColor(0xC8, 0x89, 0x2A); INK = RGBColor(0x1A, 0x1A, 0x19)
MUTED = RGBColor(0x5C, 0x5B, 0x57); WHITE = RGBColor(0xFF, 0xFF, 0xFF)
K = lambda v: f"{v:,.0f}"
KK = lambda v: f"{v/1e3:,.0f}"
YRS = ["2027", "2028", "2029", "2030", "2031"]
B = M.BUDGET; INT = M.OPT_B_INTEREST
A_CF, B_CF = M.OPT_A_CF, M.OPT_B_CF
A_DIVS = M.RET_A["rec"]["divs"]
SETUP = M.USE_OF_FUNDS[0][1]; CAPINC = M.USE_OF_FUNDS[1][1]; WORK = M.USE_OF_FUNDS[2][1] + M.USE_OF_FUNDS[3][1]   # incl. the reserve
CONT_COST = M.CIF_PC + M.IMPORT_PC + M.IMPORT_VAT_PC

def build(lang):
    AR = lang == "ar"
    T = AR_TEXT if AR else EN_TEXT
    doc = Document()
    sec = doc.sections[0]
    sec.left_margin = sec.right_margin = Inches(0.85); sec.top_margin = sec.bottom_margin = Inches(0.75)
    st = doc.styles["Normal"]; st.font.name = "Arial"; st.font.size = Pt(10.5)

    def run(p, text, size=10.5, bold=False, color=INK, italic=False):
        r = p.add_run(text); r.font.size = Pt(size); r.font.bold = bold; r.font.italic = italic
        r.font.color.rgb = color; r.font.name = "Arial"
        rpr = r._element.get_or_add_rPr(); rf = rpr.find(qn("w:rFonts"))
        if rf is None: rf = OxmlElement("w:rFonts"); rpr.insert(0, rf)
        for a in ("w:ascii", "w:hAnsi", "w:cs"): rf.set(qn(a), "Arial")
        if AR:
            sz = OxmlElement("w:szCs"); sz.set(qn("w:val"), str(int(size * 2))); rpr.append(sz)
        return r
    def para(text="", size=None, bold=False, color=INK, center=False, space_after=6, italic=False):
        size = size or (13 if AR else 10.5)
        p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(space_after)
        if center: p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        if text: run(p, text, size, bold, color, italic)
        return p
    def h1(text):
        p = doc.add_paragraph(); p.paragraph_format.space_before = Pt(14); p.paragraph_format.space_after = Pt(6)
        run(p, text, 15, True, NAVY)
    def bullet(label, body):
        p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.left_indent = Inches(0.2)
        sz = 13 if AR else 10.5
        run(p, "▪  ", sz, True, GOLD); run(p, label, sz, True, NAVY); run(p, body, sz)
    def shade(c, hexc):
        tcPr = c._element.get_or_add_tcPr(); s = OxmlElement("w:shd")
        s.set(qn("w:val"), "clear"); s.set(qn("w:color"), "auto"); s.set(qn("w:fill"), hexc); tcPr.append(s)
    def table(headers, rows, widths, num_from=1, bold_last=False, fs=9.5, head_fill="0F2942"):
        t = doc.add_table(rows=1, cols=len(headers)); t.alignment = WD_TABLE_ALIGNMENT.CENTER
        t.style = doc.styles["Table Grid"]
        for j, h in enumerate(headers):
            c = t.rows[0].cells[j]; shade(c, head_fill); p = c.paragraphs[0]
            if j >= num_from: p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            run(p, h, fs, True, WHITE)
        for i, rv in enumerate(rows):
            cells = t.add_row().cells; last = bold_last and i == len(rows) - 1
            for j, v in enumerate(rv):
                c = cells[j]; p = c.paragraphs[0]
                if last: shade(c, "E9EDF0")
                elif i % 2: shade(c, "F5F7F9")
                if j >= num_from: p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
                run(p, str(v), fs, last or j == 0 and len(rv) > 3 and False, NAVY if last else INK)
        for j, w in enumerate(widths):
            for r_ in t.rows: r_.cells[j].width = Inches(w)
        doc.add_paragraph().paragraph_format.space_after = Pt(2)

    # ---------------- cover band
    t = doc.add_table(rows=1, cols=1); t.alignment = WD_TABLE_ALIGNMENT.CENTER
    c = t.rows[0].cells[0]; shade(c, "0F2942")
    p = c.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run(p, "NORCO Egypt" if not AR else "نوركو مصر", 11, True, RGBColor(0xC7, 0xD3, 0xDE))
    p = c.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; run(p, T["title"], 20, True, WHITE)
    p = c.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; run(p, T["subtitle"], 11, False, RGBColor(0xFF, 0xF4, 0xDF))
    para(space_after=6)
    para(T["intro"])

    # ---------------- summary comparison
    h1(T["h_summary"])
    table([T["col_item"], T["col_a"], T["col_b"]], T["summary_rows"], [1.75, 2.45, 2.45], num_from=9, fs=9.5)

    # ---------------- year by year
    h1(T["h_years"])
    para(T["years_lead"])
    rows = [[T["r_a_profit"], *[K(v) for v in A_CF[1:5]], K(A_CF[5] - M.OPT_A_STAKE_VALUE)],
            [T["r_a_stake"], "–", "–", "–", "–", K(M.OPT_A_STAKE_VALUE)],
            [T["r_a_cum"], *[K(v) for v in M.OPT_A_CUM]],
            [T["r_b_int"], *[K(INT)] * 5],
            [T["r_b_back"], "–", "–", "–", "–", K(B)],
            [T["r_b_cum"], *[K(v) for v in M.OPT_B_CUM]]]
    table(["USD" if not AR else "دولار", *YRS], rows, [2.2, 0.9, 0.9, 0.9, 0.9, 0.9], fs=9)
    # chart
    png = os.path.join(HERE, "..", "assets_ar" if AR else "assets", "options_compare.png")
    fig, ax = plt.subplots(figsize=(8, 3.6)); x = list(range(5)); w = 0.36
    ax.bar([i - w / 2 for i in x], M.OPT_A_CUM, w, color="#0f2942", label=T["leg_a"], zorder=3)
    ax.bar([i + w / 2 for i in x], M.OPT_B_CUM, w, color="#c8892a", label=T["leg_b"], zorder=3)
    ax.axhline(B, color="#5c5b57", lw=1, ls="--"); ax.text(-0.45, B + 60000, T["chart_line"], fontsize=9, color="#5c5b57")
    ax.set_xticks(x); ax.set_xticklabels(YRS); ax.grid(axis="y", color="#e6e6e2", zorder=0)
    for sp in ("top", "right"): ax.spines[sp].set_visible(False)
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"${v/1e6:.1f}M" if v else "0"))
    ax.set_title(T["chart_title"], loc="right" if AR else "left", fontsize=12, fontweight="bold", color="#0f2942")
    ax.legend(frameon=False, loc="upper left", fontsize=9)
    fig.tight_layout(); fig.savefig(png, dpi=200); plt.close(fig)
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.add_run().add_picture(png, width=Inches(6.2))
    para(T["years_note"], 9 if not AR else 11, False, MUTED, italic=True)

    # ---------------- which suits whom
    h1(T["h_choose"])
    for lab, body in T["choose"]:
        bullet(lab, body)

    # ---------------- use of funds
    h1(T["h_use"])
    para(T["use_lead"])
    table([T["col_use"], "USD" if not AR else "دولار"],
          [[T["use1"], K(SETUP)], [T["use2"], K(CAPINC)], [T["use3"], K(WORK)], [T["use_tot"], K(B)]],
          [5.2, 1.4], bold_last=True)
    para(T["use_setup_items"], 9.5 if not AR else 12)
    para(T["use_note"], 9 if not AR else 11, False, MUTED, italic=True)

    # ---------------- minimum sales
    h1(T["h_min"])
    para(T["min_text"])
    table(["" , *YRS], [[T["r_cont"], *[f"{v:g}" for v in M.PA["cont_sold"]]],
                        [T["r_rev"], *[K(v) for v in M.PA["net_revenue"]]],
                        [T["r_np"], *[K(v) for v in M.PA["group_np"]]]],
          [2.2, 0.9, 0.9, 0.9, 0.9, 0.9], fs=9)
    para(T["closing"], 9 if not AR else 11, False, MUTED, italic=True)

    if AR:
        sys.path.insert(0, HERE)
        from rtl_docx import make_rtl
        make_rtl(doc)
    out = os.path.join(HERE, "..", "NORCO_Investment_Options_AR.docx" if AR else "NORCO_Investment_Options.docx")
    doc.save(out); print("written", out)


# ============================================================ TEXTS
a_irr, a_moic = M.RET_A["rec"]["irr"], M.RET_A["rec"]["moic"]
EN_TEXT = dict(
    title=f"USD {K(B)}: two ways to invest",
    subtitle="Option A: 30% of NORCO Egypt   ·   Option B: a fixed 20% a year",
    intro=(f"The investor puts USD {K(B)} into NORCO Egypt: USD {K(M.INVEST_SCHEDULE[0][1])} in December 2026 and "
           f"USD {K(M.INVEST_SCHEDULE[1][1])} in early February 2027. The money is used in the same way in both options (Section 4). "
           "What changes is what the investor receives in return. This paper compares the two, using the figures of the business plan."),
    h_summary="1. The two options side by side",
    col_item="", col_a="Option A — 30% of the company", col_b="Option B — 20% a year",
    summary_rows=[
        ["What the investor gets", f"30% of NORCO Egypt as new shares, for as long as the shares are held",
         f"USD {K(INT)} a year (20% of USD {K(B)}), plus the USD {K(B)} back at the end of Year 5"],
        ["How it is paid", f"At least 20% (USD {K(M.INV_PAYOUTS[0])}) in December 2027, then 30% of the profit paid out each December", f"USD {K(INT)} each December, 2027–2031, whatever the profit"],
        ["Received over five years", f"USD {K(A_DIVS)} of profit share, plus a 30% stake worth about USD {K(M.OPT_A_STAKE_VALUE)} at the end of 2031",
         f"USD {K(INT * 5)} of returns plus USD {K(B)} repaid: USD {K(sum(B_CF[1:]))}"],
        ["Total value after five years", f"About USD {K(sum(A_CF[1:]))} ({a_moic:.1f}× the money)", f"USD {K(sum(B_CF[1:]))} ({M.OPT_B_MOIC:.1f}× the money)"],
        ["Return a year", f"About {a_irr*100:.0f}% if the plan is met", "20%, fixed"],
        ["Money back", f"By {2027 + M.INV_PAYBACK_YEAR} from the profit share alone", f"USD {K(INT)} a year; the USD {K(B)} is returned in December 2031"],
        ["Ownership and votes", "Shareholder with 30%; a seat at the table on major decisions", "No shares and no votes; the investor is a lender to the company"],
        ["Risk", "Returns rise and fall with the company's profit", "Paid before the owners take any profit; does not depend on how much profit is made"],
        ["After Year 5", "Keeps the 30% stake and its share of future profit", "Nothing further once the money is repaid"],
    ],
    h_years="2. What the investor receives, year by year",
    years_lead="Option A depends on the plan's profit; Option B is fixed. Cumulative means everything received up to the end of that year.",
    r_a_profit="A — 30% profit share paid", r_a_stake="A — value of the 30% stake (5 × 2031 profit)", r_a_cum="A — cumulative",
    r_b_int="B — 20% a year", r_b_back=f"B — USD {K(B)} repaid", r_b_cum="B — cumulative",
    leg_a="Option A — 30% of the company", leg_b="Option B — 20% a year", chart_line=f"USD {K(B)} invested",
    chart_title="What the investor has received by the end of each year (USD)",
    years_note=(f"Option A assumes each year's profit after tax is paid out in December (keeping the USD {K(M.CASH_RESERVE)} reserve plus the next April's tax in the bank), "
                f"with at least 20% to the investor in 2027 (USD {K(M.INV_Y1_TOPUP)} of it from the partners' part of that payout), "
                "and values the 30% stake at five times 2031 profit. If profit is lower, Option A pays less; Option B is paid first in any case. "
                "Under Option B the company still keeps cash above USD " + K(M.OPT_B_LOW) + f" in every month and repays the USD {K(B)} from its cash at the end of 2031."),
    h_choose="3. Which option suits which investor",
    choose=[
        ("Option A — for growth. ", f"The investor shares in the company's success. On the plan's figures it returns about {a_moic:.1f} times the money over five years "
                                    f"and keeps a 30% stake afterwards. It carries the business risk: weaker sales mean smaller payouts."),
        ("Option B — for a fixed income. ", f"USD {K(INT)} every December for five years and the USD {K(B)} back at the end: "
                                            f"{M.OPT_B_MOIC:.1f} times the money, with no ownership. It is paid before the owners' profit, but it does not grow if the company does better."),
        ("For the company. ", "Option A brings in a partner and costs nothing if profits are low; Option B keeps 100% of the shares with the founders "
                              "but commits the company to fixed payments and a repayment in 2031."),
    ],
    h_use=f"4. Where the USD {K(B)} is used",
    use_lead="The money is used the same way under both options:",
    col_use="Use", use1="Set-up: lawyer and paperwork, registrations, deposits, warehouse equipment, office furniture and computers, one company car and display screens",
    use2="Capital increase to EGP 2,000,000, paid in and kept in the company's bank account (needed to import in NORCO Egypt's own name)",
    use3=f"Working capital and the USD {K(M.CASH_RESERVE)} cash reserve kept in the bank: in 2027 each container (about USD {K(CONT_COST)} with customs and import VAT) is paid in full on delivery, before it is sold; running costs until sales cover them",
    use_tot="Total",
    use_setup_items=("The company car (USD 85,000) is bought in February 2027, after the second payment. The first container is already paid "
                     f"by the founders (USD {K(M.FOUNDERS_INVESTED)} invested so far), so the investor's money pays for the containers from March 2027."),
    use_note="Under Option B the money is a loan to the company, so the EGP 1,900,000 capital increase is subscribed by the existing partners from these funds; the use of the money is unchanged.",
    h_min="5. These are minimum sales",
    min_text=("The plan covers only residential and commercial customers: homes, shops, offices and small businesses, sold through Raya, "
              "wholesale buyers and NORCO's own showroom. It does not include industrial customers or telecom sites, which are an additional "
              "line of sales for NORCO with larger systems. The sales and profit below are therefore the minimum the company expects."),
    r_cont="Containers sold", r_rev="Net revenue (USD)", r_np="Net profit after tax (USD)",
    closing="All figures in US dollars at EGP 65 per dollar, from the NORCO Egypt business plan (December 2026). Final terms are subject to a signed agreement.",
)
AR_TEXT = dict(
    title=f"{K(B)} دولار: طريقتان للاستثمار",
    subtitle="الخيار (أ): 30% من نوركو مصر   ·   الخيار (ب): عائد ثابت 20% سنوياً",
    intro=(f"يضع المستثمر {K(B)} دولار في نوركو مصر: {K(M.INVEST_SCHEDULE[0][1])} دولار في ديسمبر 2026 و{K(M.INVEST_SCHEDULE[1][1])} دولار "
           "في أوائل فبراير 2027. وتُستخدم الأموال بالطريقة نفسها في الخيارين (القسم 4)، ويختلف فقط ما يحصل عليه المستثمر في المقابل. "
           "وتقارن هذه الورقة بين الخيارين بأرقام خطة العمل."),
    h_summary="1. مقارنة الخيارين",
    col_item="", col_a="الخيار (أ) — 30% من الشركة", col_b="الخيار (ب) — 20% سنوياً",
    summary_rows=[
        ["ما يحصل عليه المستثمر", "30% من نوركو مصر كأسهم جديدة، طوال فترة احتفاظه بها",
         f"{K(INT)} دولار سنوياً (20% من {K(B)} دولار)، ويُعاد إليه مبلغ {K(B)} دولار في نهاية السنة الخامسة"],
        ["طريقة الدفع", f"20% على الأقل ({K(M.INV_PAYOUTS[0])} دولار) في ديسمبر 2027، ثم 30% من الأرباح الموزعة كل ديسمبر", f"{K(INT)} دولار كل ديسمبر من 2027 إلى 2031، أياً كان الربح"],
        ["ما يحصل عليه خلال خمس سنوات", f"{K(A_DIVS)} دولار حصة أرباح، زائد حصة 30% تبلغ قيمتها نحو {K(M.OPT_A_STAKE_VALUE)} دولار في نهاية 2031",
         f"{K(INT * 5)} دولار عائد زائد {K(B)} دولار تُعاد: {K(sum(B_CF[1:]))} دولار"],
        ["القيمة الإجمالية بعد خمس سنوات", f"نحو {K(sum(A_CF[1:]))} دولار ({a_moic:.1f} ضعف المبلغ)", f"{K(sum(B_CF[1:]))} دولار ({M.OPT_B_MOIC:.1f} ضعف المبلغ)"],
        ["العائد السنوي", f"نحو {a_irr*100:.0f}% إذا تحققت الخطة", "20% ثابتة"],
        ["استرداد المبلغ", f"بحلول {2027 + M.INV_PAYBACK_YEAR} من حصة الأرباح وحدها", f"{K(INT)} دولار سنوياً؛ ويُعاد مبلغ {K(B)} دولار في ديسمبر 2031"],
        ["الملكية والتصويت", "شريك بنسبة 30%، وله رأي في القرارات الكبرى", "لا أسهم ولا تصويت؛ المستثمر مُقرض للشركة"],
        ["المخاطر", "يرتفع العائد وينخفض مع ربح الشركة", "يُدفع قبل أن يحصل الملاك على أي ربح، ولا يعتمد على حجم الربح"],
        ["بعد السنة الخامسة", "يحتفظ بحصة 30% ونصيبها من الأرباح المستقبلية", "لا شيء بعد استرداد المبلغ"],
    ],
    h_years="2. ما يحصل عليه المستثمر سنة بسنة",
    years_lead="يعتمد الخيار (أ) على ربح الخطة؛ والخيار (ب) ثابت. ويعني «التراكمي» كل ما تم استلامه حتى نهاية تلك السنة.",
    r_a_profit="(أ) — حصة 30% من الأرباح الموزعة", r_a_stake="(أ) — قيمة حصة 30% (5 × ربح 2031)", r_a_cum="(أ) — التراكمي",
    r_b_int="(ب) — 20% سنوياً", r_b_back=f"(ب) — إعادة {K(B)} دولار", r_b_cum="(ب) — التراكمي",
    leg_a="الخيار (أ) — 30% من الشركة", leg_b="الخيار (ب) — 20% سنوياً", chart_line=f"{K(B)} دولار مستثمرة",
    chart_title="ما يحصل عليه المستثمر حتى نهاية كل سنة (دولار)",
    years_note=(f"يفترض الخيار (أ) توزيع صافي ربح كل سنة في ديسمبر (مع الإبقاء على الاحتياطي البالغ {K(M.CASH_RESERVE)} دولار وضريبة أبريل التالي في البنك)، "
                f"مع حصول المستثمر على 20% على الأقل في 2027 (منها {K(M.INV_Y1_TOPUP)} دولار من نصيب الشركاء في توزيع تلك السنة)، ويقيّم حصة 30% "
                "بخمسة أضعاف ربح 2031. وإذا انخفض الربح يدفع الخيار (أ) أقل؛ أما الخيار (ب) فيُدفع أولاً في كل الأحوال. وفي الخيار (ب) يبقى رصيد الشركة "
                "النقدي فوق " + K(M.OPT_B_LOW) + f" دولار في كل شهر، وتعيد الشركة مبلغ {K(B)} دولار من رصيدها في نهاية 2031."),
    h_choose="3. أي خيار يناسب أي مستثمر",
    choose=[
        ("الخيار (أ) — للنمو. ", f"يشارك المستثمر في نجاح الشركة. وبأرقام الخطة يعيد نحو {a_moic:.1f} ضعف المبلغ خلال خمس سنوات، "
                                  "ويحتفظ بحصة 30% بعدها. ويتحمل مخاطر النشاط: فانخفاض المبيعات يعني توزيعات أقل."),
        ("الخيار (ب) — لدخل ثابت. ", f"{K(INT)} دولار كل ديسمبر لمدة خمس سنوات واسترداد {K(B)} دولار في النهاية: "
                                      f"{M.OPT_B_MOIC:.1f} ضعف المبلغ دون ملكية. ويُدفع قبل أرباح الملاك، لكنه لا يزيد إذا حققت الشركة نتائج أفضل."),
        ("بالنسبة للشركة. ", "يجلب الخيار (أ) شريكاً ولا يكلّف شيئاً إذا انخفضت الأرباح؛ ويُبقي الخيار (ب) كامل الأسهم مع المؤسسين "
                              "لكنه يُلزم الشركة بدفعات ثابتة وبإعادة المبلغ في 2031."),
    ],
    h_use=f"4. أين تُستخدم الـ {K(B)} دولار",
    use_lead="تُستخدم الأموال بالطريقة نفسها في الخيارين:",
    col_use="الاستخدام",
    use1="التأسيس: المحامي والأوراق، والتسجيلات، والتأمينات، ومعدات المستودع، وأثاث المكتب وأجهزة الكمبيوتر، وسيارة الشركة، وشاشات العرض",
    use2="زيادة رأس المال إلى 2,000,000 جنيه، تُدفع وتبقى في حساب الشركة البنكي (لازمة للاستيراد باسم نوركو مصر)",
    use3=f"رأس المال العامل والاحتياطي النقدي البالغ {K(M.CASH_RESERVE)} دولار الذي يبقى في البنك: في 2027 تُدفع كل حاوية (نحو {K(CONT_COST)} دولار شاملة الجمارك وضريبة القيمة المضافة على الواردات) بالكامل عند التسليم قبل بيعها؛ والتكاليف التشغيلية حتى تغطيها المبيعات",
    use_tot="الإجمالي",
    use_setup_items=("تُشترى سيارة الشركة (85,000 دولار) في فبراير 2027 بعد الدفعة الثانية. والحاوية الأولى مدفوعة بالفعل من المؤسسين "
                     f"({K(M.FOUNDERS_INVESTED)} دولار استُثمرت حتى الآن)، لذلك تموّل أموال المستثمر الحاويات اعتباراً من مارس 2027."),
    use_note="في الخيار (ب) تكون الأموال قرضاً للشركة، لذلك يكتتب الشركاء الحاليون في زيادة رأس المال البالغة 1,900,000 جنيه من هذه الأموال؛ ولا يتغير استخدام المبلغ.",
    h_min="5. هذه هي المبيعات في حدها الأدنى",
    min_text=("تغطي الخطة العملاء السكنيين والتجاريين فقط: المنازل والمحلات والمكاتب والشركات الصغيرة، عبر راية ومشتري الجملة ومعرض نوركو. "
              "ولا تشمل العملاء الصناعيين ولا مواقع الاتصالات، وهي خط مبيعات إضافي لنوركو بأنظمة أكبر. لذلك فإن المبيعات والأرباح أدناه "
              "هي الحد الأدنى الذي تتوقعه الشركة."),
    r_cont="الحاويات المباعة", r_rev="صافي الإيرادات (دولار)", r_np="صافي الربح بعد الضرائب (دولار)",
    closing="جميع الأرقام بالدولار الأمريكي بسعر 65 جنيهاً للدولار، من خطة عمل نوركو مصر (ديسمبر 2026). والشروط النهائية رهن اتفاق موقّع.",
)

if __name__ == "__main__":
    build("en"); build("ar")
