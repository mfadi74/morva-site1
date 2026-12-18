# -*- coding: utf-8 -*-
"""Build the Arabic marketing plan for NORCO Egypt (right-to-left .docx). Figures come from model.py."""
import os
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import model as M

OUT = os.path.join(os.path.dirname(__file__), "..", "NORCO_Egypt_Marketing_Plan_AR.docx")
NAVY_HEX, GOLD_HEX = "1B2B5E", "C9A84C"                     # NORCO brand navy and gold
NAVY = RGBColor(0x1B, 0x2B, 0x5E); GOLD = RGBColor(0xC9, 0xA8, 0x4C)
INK = RGBColor(0x1A, 0x1A, 0x19); MUTED = RGBColor(0x5C, 0x5B, 0x57); WHITE = RGBColor(0xFF, 0xFF, 0xFF)
FONT = "Arial"

AR_MONTHS = ["يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو",
             "يوليو", "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر"]
AR_ACTIVITIES = [   # same order as M.MARKETING_Y1
    "وحدات العرض والتجربة في فروع الشركاء (راية ميجا ستور، الفروع الرئيسية لبي تك)",
    "إعلانات مشتركة مع الشركاء: الكتالوجات ومنشورات التواصل الاجتماعي وحملات التقسيط",
    "إعلانات رقمية توجّه المشترين إلى فروع الشركاء: ميتا وبحث جوجل بالعربية (800 دولار شهرياً)",
    "تدريب موظفي المبيعات في فروع الشركاء وحوافز البيع",
    "مواد نقاط البيع: بطاقات أرفف ولوحات قائمة وكتيبات بالعربية والإنجليزية",
    "معرض طاقة واحد في القاهرة (جناح ونظام تجريبي)",
    "إطلاق شبكة موزعي I LOCK: لقاءات مع الموزعين وعينات",
    "إعلان تلفزيوني: حملة صيفية لانقطاع الكهرباء، تشمل إنتاج إعلان مدته 30 ثانية",
    "منتجات ترويجية: باور بانك وقبعات وهدايا تحمل العلامة للشركاء والمشترين",
    "إعلانات الطرق والمطبوعات والراديو حول فروع الشركاء",
]
AR_SHORT = ["وحدات العرض", "إعلانات مشتركة", "إعلانات رقمية", "التدريب والحوافز", "مواد نقاط البيع", "المعرض", "إطلاق I LOCK",
            "إعلان تلفزيوني", "منتجات ترويجية", "طرق ومطبوعات وراديو"]
AR_SHORT_TABLE = AR_SHORT[:7] + ["الإعلان"]          # monthly table: TV, promotional products and outdoor in one column
AR_KPI = [  # same order as M.MARKETING_KPI
    "سلاسل التجزئة المتعاقد معها (راية، بي تك، وغيرها)",
    "فروع الشركاء التي بها ركن عرض لنوركو",
    "معارض الأدوات الكهربائية التي تبيع منتجات نوركو (منها شبكة I LOCK)",
    "موظفو مبيعات الشركاء المدرَّبون",
    "الوحدات المباعة شهرياً عبر السلاسل والمعارض",
    "العملاء المحتملون المؤهَّلون شهرياً (يُحالون إلى فروع الشركاء)",
    "تكلفة العميل المحتمل المؤهَّل (دولار)",
]
assert len(AR_ACTIVITIES) == len(M.MARKETING_Y1) == len(AR_SHORT) == len(M.MARKETING_MONTHLY_Y1)
assert len(AR_KPI) == len(M.MARKETING_KPI)

def K(v): return f"{v:,.0f}"
def ar_num(x): return x.replace("≤ ", "") + " كحد أقصى" if x.startswith("≤") else x

# ------------------------------------------------------------ RTL helpers
def _pPr_bidi(p):
    pPr = p._p.get_or_add_pPr()
    b = OxmlElement("w:bidi")
    pPr.insert_element_before(b, "w:adjustRightInd", "w:snapToGrid", "w:spacing", "w:ind", "w:contextualSpacing",
                              "w:mirrorIndents", "w:suppressOverlap", "w:jc", "w:textDirection", "w:textAlignment",
                              "w:textboxTightWrap", "w:outlineLvl", "w:divId", "w:cnfStyle", "w:rPr", "w:sectPr", "w:pPrChange")

def run(p, text, size=11, bold=False, color=INK, rtl=True):
    r = p.add_run(text)
    r.font.name = FONT; r.font.size = Pt(size); r.font.bold = bold; r.font.color.rgb = color
    rPr = r._r.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    for att in ("w:ascii", "w:hAnsi", "w:cs"): rFonts.set(qn(att), FONT)
    if bold:
        rPr.append(OxmlElement("w:bCs"))
    szCs = OxmlElement("w:szCs"); szCs.set(qn("w:val"), str(int(size * 2))); rPr.append(szCs)
    if rtl:
        rPr.append(OxmlElement("w:rtl"))
    return r

def para(text="", size=11, bold=False, color=INK, space_after=6, center=False):
    p = doc.add_paragraph(); _pPr_bidi(p)
    p.paragraph_format.space_after = Pt(space_after)
    if center: p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if text: run(p, text, size, bold, color)
    return p

def h1(text):
    p = para(space_after=4); p.paragraph_format.space_before = Pt(14); p.paragraph_format.keep_with_next = True
    run(p, text, 16, True, NAVY)
    rule = para(space_after=6); pPr = rule._p.get_or_add_pPr()
    bdr = OxmlElement("w:pBdr"); bt = OxmlElement("w:bottom")
    for k, v in (("w:val", "single"), ("w:sz", "8"), ("w:space", "1"), ("w:color", GOLD_HEX)): bt.set(qn(k), v)
    bdr.append(bt); pPr.insert_element_before(bdr, "w:shd", "w:tabs", "w:suppressAutoHyphens", "w:bidi", "w:spacing", "w:jc")
    rule.paragraph_format.space_after = Pt(6); rule.paragraph_format.keep_with_next = True

def h2(text):
    p = para(space_after=3); p.paragraph_format.space_before = Pt(8); p.paragraph_format.keep_with_next = True
    run(p, text, 12.5, True, NAVY)

def bullet(label, body):
    p = para(space_after=3)
    p.paragraph_format.right_indent = Inches(0.25)
    run(p, "◂  ", 10, True, GOLD); run(p, label, 11, True, NAVY); run(p, body, 11)

def shade(cell, hex_color):
    tcPr = cell._tc.get_or_add_tcPr()
    sh = OxmlElement("w:shd"); sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), hex_color)
    tcPr.append(sh)

def cell_margins(cell, v=55, h=100):
    tcPr = cell._tc.get_or_add_tcPr(); m = OxmlElement("w:tcMar")
    for name, val in (("top", v), ("bottom", v), ("start", h), ("end", h)):
        e = OxmlElement(f"w:{name}"); e.set(qn("w:w"), str(val)); e.set(qn("w:type"), "dxa"); m.append(e)
    tcPr.append(m)

def table(headers, rows, widths, num_from=1, total_row=False, font_size=9.5):
    t = doc.add_table(rows=1, cols=len(headers)); t.alignment = WD_TABLE_ALIGNMENT.CENTER
    tblPr = t._tbl.tblPr
    tblPr.insert_element_before(OxmlElement("w:bidiVisual"), "w:tblStyleRowBandSize", "w:tblStyleColBandSize", "w:tblW",
                                "w:jc", "w:tblCellSpacing", "w:tblInd", "w:tblBorders", "w:shd", "w:tblLayout",
                                "w:tblCellMar", "w:tblLook")
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement(f"w:{edge}"); e.set(qn("w:val"), "single"); e.set(qn("w:sz"), "4"); e.set(qn("w:color"), "D5D9E0")
        borders.append(e)
    tblPr.append(borders)
    def fill(c, text, j, bold, color, bg):
        if bg: shade(c, bg)
        cell_margins(c)
        p = c.paragraphs[0]; _pPr_bidi(p); p.paragraph_format.space_after = Pt(0)
        if j >= num_from: p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run(p, str(text), font_size, bold, color)
    for j, htext in enumerate(headers):
        fill(t.rows[0].cells[j], htext, j, True, WHITE, NAVY_HEX)
    for i, vals in enumerate(rows):
        cells = t.add_row().cells; is_total = total_row and i == len(rows) - 1
        bg = "E8EBF3" if is_total else ("F6F4EE" if i % 2 else None)
        for j, v in enumerate(vals):
            fill(cells[j], v, j, is_total, NAVY if is_total else INK, bg)
    for j, w in enumerate(widths):
        for row_ in t.rows: row_.cells[j].width = Inches(w)
    para(space_after=2)
    return t

# ------------------------------------------------------------ document
doc = Document()
st = doc.styles["Normal"]; st.font.name = FONT; st.font.size = Pt(11)
rpr = st.element.get_or_add_rPr(); rf = rpr.find(qn("w:rFonts"))
for att in ("w:ascii", "w:hAnsi", "w:cs"): rf.set(qn(att), FONT)
lang = OxmlElement("w:lang"); lang.set(qn("w:val"), "en-US"); lang.set(qn("w:bidi"), "ar-EG"); rpr.append(lang)
sec = doc.sections[0]
sec.left_margin = sec.right_margin = Inches(0.8); sec.top_margin = sec.bottom_margin = Inches(0.75)
sectPr = sec._sectPr
sectPr.insert_element_before(OxmlElement("w:bidi"), "w:rtlGutter", "w:docGrid", "w:printerSettings", "w:sectPrChange")
fp = sec.footer.paragraphs[0]; _pPr_bidi(fp); fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
run(fp, "نوركو للتجارة والتصدير — تجارة الكهربائيات وأنظمة تخزين الطاقة  ·  خطة التسويق 2027", 8, False, MUTED)

# Cover band
band = doc.add_table(rows=1, cols=1); band.alignment = WD_TABLE_ALIGNMENT.CENTER
c = band.rows[0].cells[0]; shade(c, NAVY_HEX); cell_margins(c, 260, 300); c.width = Inches(6.9)
p = c.paragraphs[0]; _pPr_bidi(p); p.paragraph_format.space_after = Pt(2)
run(p, "نوركو مصر  ·  NORCO Egypt", 11, True, GOLD)
p = c.add_paragraph(); _pPr_bidi(p); p.paragraph_format.space_after = Pt(4)
run(p, "خطة التسويق 2027–2031", 24, True, WHITE)
p = c.add_paragraph(); _pPr_bidi(p); p.paragraph_format.space_after = Pt(2)
run(p, "بطاريات ومحولات Vestwoods (Haier Energy) — البيع عبر سلاسل التجزئة ومعارض الأدوات الكهربائية", 11.5, False, WHITE)
p = c.add_paragraph(); _pPr_bidi(p); p.paragraph_format.space_after = Pt(0)
run(p, "ديسمبر 2026  ·  الإصدار 11  ·  نوركو للتجارة والتصدير، مدينة السادس من أكتوبر", 9.5, False, RGBColor(0xD6, 0xDC, 0xEA))
para(space_after=4)

peak_m = max(range(12), key=lambda m: M.MARKETING_MONTH_TOTAL_Y1[m])
kpi = doc.add_table(rows=2, cols=4); kpi.alignment = WD_TABLE_ALIGNMENT.CENTER
kpi._tbl.tblPr.insert_element_before(OxmlElement("w:bidiVisual"), "w:tblStyleRowBandSize", "w:tblW", "w:jc", "w:tblLook")
for j, (val, lab) in enumerate([
        (f"{K(M.MARKETING[0])} دولار", "ميزانية التسويق في 2027"),
        (f"{K(M.MARKETING[0] / 12)} دولار", "متوسط الإنفاق الشهري في 2027"),
        (f"{K(M.MARKETING_MONTH_TOTAL_Y1[peak_m])} دولار", f"أعلى شهر: {AR_MONTHS[peak_m]} (المعرض والتوسع)"),
        (f"{K(sum(M.MARKETING))} دولار", "ميزانية التسويق لخمس سنوات")]):
    for i, (txt, size, col) in enumerate(((val, 16, NAVY), (lab, 8.5, MUTED))):
        cc = kpi.rows[i].cells[j]; shade(cc, "F6F4EE"); cell_margins(cc, 70, 80); cc.width = Inches(1.72)
        pp = cc.paragraphs[0]; _pPr_bidi(pp); pp.alignment = WD_ALIGN_PARAGRAPH.CENTER; pp.paragraph_format.space_after = Pt(0)
        run(pp, txt, size, i == 0, col)
para(f"جميع المبالغ بالدولار الأمريكي ما لم يُذكر غير ذلك؛ سعر الصرف المستخدم: {K(M.FX)} جنيهاً للدولار.", 9, False, MUTED, space_after=2)

# 1. Strategy
h1("1. الاستراتيجية")
para("تبيع نوركو بصورة أساسية عبر شبكات التجزئة الراسخة للإلكترونيات والأدوات الكهربائية في مصر بدلاً من بناء سلسلة معارض "
     "خاصة بها. يملك تاجر التجزئة العميل وأرض المعرض وعرض التقسيط؛ وتورّد نوركو البضاعة بسعر الجملة النقدي، وتتولى توصيل كل "
     "نظام وتركيبه وصيانته عبر شريك الخدمة، وتدير الضمان مع Vestwoods. وبذلك يبقى فريق نوركو خمسة أشخاص فقط، وتصل بطاريات "
     "Haier Energy إلى المشترين في المولات والشوارع التجارية في أنحاء مصر منذ الأشهر الأولى.")
para("«احمِ بيتك من انقطاع الكهرباء»  ·  «شغّل بيتك... وامتلك طاقتك»", 12, True, NAVY, space_after=6)

# 2. Partners
h1("2. الشركاء المستهدفون")
table(["الشريك", "الشبكة", "لماذا يناسب", "الهدف"], [
    ["راية (راية شوب / راية ميجا ستور)",
     "62 فرعاً في 15 محافظة (ديسمبر 2026)، منها متاجر سامسونج؛ القاهرة 25 والجيزة 14 والإسكندرية 8",
     "عملاء الإلكترونيات والأجهزة المنزلية في المولات والشوارع الرئيسية؛ حضور قوي في القاهرة الكبرى",
     "العرض في 10 فروع ميجا ستور بحلول الشهر السادس، و30 فرعاً بحلول الشهر الثاني عشر"],
    ["بي تك (B.TECH)", "سلسلة إلكترونيات وأجهزة منزلية على مستوى الجمهورية",
     "تبيع المنتجات مرتفعة الثمن بالتقسيط (بطاقات بنكية بدون فوائد لمدة من 12 إلى 18 شهراً؛ وشركات تمويل استهلاكي مثل TRU حتى 60 شهراً، وسهولة)",
     "تجربة في 5 فروع (من الشهر 3 إلى الشهر 6)؛ و20 فرعاً بحلول الشهر الثاني عشر"],
    ["I LOCK (جهة الاتصال: مينا)",
     "علامة مصرية لمستلزمات الكهرباء (مشتركات وبرايز) تُباع عبر محلات الكهرباء وعلى الإنترنت",
     "علاقات وزيارات قائمة لمعارض الأدوات الكهربائية في أنحاء الجمهورية؛ عرض مشترك مع حماية I LOCK من ارتفاع الجهد",
     "اتفاق بحلول الشهر الثاني؛ تنضم نوركو إلى زيارات موزعي I LOCK وكتالوجها"],
    ["معارض الأدوات الكهربائية الأخرى",
     "محلات الكهرباء والإضاءة والطاقة الشمسية المستقلة في القاهرة والجيزة والإسكندرية والدلتا والصعيد",
     "موثوقة محلياً، ويسألها العملاء عن حلول الكهرباء الاحتياطية", "80 معرضاً تبيع منتجات نوركو بحلول الشهر الثاني عشر"],
], widths=[1.35, 1.95, 2.15, 1.45], num_from=9, font_size=8.5)

# 3. Offer to partners
h1("3. ما تقدمه نوركو للشركاء")
code, model_, cap, cash_w, _wh, retail = M.PRICE_LIST[1][:6]
mg = retail / cash_w - 1
for lab, body in [
    ("الهامش: ", f"يشتري الشركاء بسعر الجملة النقدي ويبيعون بسعر التجزئة المعلن من نوركو، أي بزيادة نحو {mg*100:.0f}% "
                 f"(مثال: البطارية {model_}، من {K(cash_w)} جنيه إلى {K(retail)} جنيه)."),
    ("لا حاجة إلى فنيين: ", "كل نظام يُباع في فرع شريك يتولى شريك الخدمة لدى نوركو توصيله وتركيبه وصيانته، وتمر مطالبات الضمان عبر نوركو."),
    ("العرض والتدريب: ", "وحدة تجريبية ومواد نقاط بيع في كل فرع شريك، وتدريب لموظفي المبيعات مع دليل بسيط لاختيار السعة (أي بطارية لأي منزل)."),
    ("توريد سريع: ", "إعادة التوريد من مستودع السادس من أكتوبر خلال 48 ساعة في القاهرة الكبرى."),
    ("التقسيط: ", "إدراج أنظمة نوركو في حملات التقسيط لدى الشركاء (البنوك وشركات التمويل الاستهلاكي)، فيصبح ثمن نظام "
                  "قيمته من 95,000 إلى 280,000 جنيه بضعة آلاف من الجنيهات شهرياً."),
    ("التسويق المشترك: ", "صفحات مشتركة في الكتالوجات ومنشورات على وسائل التواصل وأيام إطلاق تُموَّل من ميزانية تسويق نوركو."),
]:
    bullet(lab, body)

# 4. Bringing buyers
h1("4. جذب المشترين إلى فروع الشركاء")
for lab, body in [
    ("رقمياً: ", "إعلانات بالعربية على فيسبوك وإنستغرام وبحث جوجل (بطارية ليثيوم، انفرتر شمسي) توضح مكان الشراء: "
                 "«متوفر لدى راية وبي تك»، مع خدمة تحديد أقرب فرع عبر واتساب."),
    ("واتساب للأعمال: ", "رقم واحد للاستفسارات؛ يُحال كل عميل محتمل إلى أقرب فرع شريك ويُتابَع في نظام CRM الخاص بنوركو."),
    ("المعرض: ", "يبقى معرض السادس من أكتوبر مركزاً للعرض والتدريب لموظفي الشركاء والفنيين."),
    ("المشروعات: ", "يبيع مسؤول المبيعات أيضاً مباشرةً للشركات متعددة الفروع ولشركات تركيب الطاقة الشمسية (بسعر الجملة وبشيكات)."),
]:
    bullet(lab, body)

# 5. Calendar
h1("5. الجدول الزمني للسنة الأولى (2027)")
table(["الفترة", "النشاط"], [
    ["يناير–فبراير", "اتفاق مع I LOCK (مينا)؛ عروض لمديري الفئات في راية وبي تك؛ قائمة أسعار الشركاء ودليل اختيار السعة ومجموعة مواد نقاط البيع"],
    ["مارس–أبريل", "أول أركان عرض في راية ميجا ستور؛ تجربة بي تك في 5 فروع؛ تدريب موظفي الفروع؛ إعلانات رقمية توجّه إلى الشركاء"],
    ["مايو–أغسطس", "حملة صيفية لانقطاع الكهرباء: إعلان تلفزيوني من مايو إلى يوليو، وإعلانات الطرق والراديو، وأركان العرض في فروع الشركاء؛ أول معارض كهربائية من شبكة I LOCK؛ عروض التقسيط"],
    ["سبتمبر–أكتوبر", "التوسع مع ارتفاع المبيعات إلى 3 حاويات كل ربع سنة: 20 فرعاً لراية و10 فروع لبي تك؛ معرض القاهرة"],
    ["نوفمبر–ديسمبر", "مراجعة الشركاء (المبيعات لكل فرع، المرتجعات، الخدمة)؛ الإدراج لدى سلاسل كهربائية أخرى للسنة الثانية"],
], widths=[1.3, 5.6], num_from=9, font_size=9.5)

# 6. Budget
h1("6. الميزانية والأهداف")
h2("6.1 ميزانية السنة الأولى حسب النشاط")
table(["النشاط", "دولار"], [[a, K(v)] for a, (_n, v) in zip(AR_ACTIVITIES, M.MARKETING_Y1)] + [["إجمالي السنة الأولى", K(M.MARKETING[0])]],
      widths=[5.7, 1.2], total_row=True, font_size=9.5)

h2("6.2 ميزانية السنة الأولى حسب الشهر (دولار)")
para("يتبع الإنفاق الجدول الزمني في القسم 5: إطلاق I LOCK في يناير–مارس، وأول أركان العرض في راية وبي تك من مارس، وإنتاج "
     "الإعلان التلفزيوني في أبريل وعرضه من مايو إلى يوليو مع الحملة الصيفية لانقطاع الكهرباء، والتوسع في سبتمبر–أكتوبر، ومعرض "
     "القاهرة في أكتوبر. ويجمع عمود «الإعلان» التلفزيون والمنتجات الترويجية والطرق والمطبوعات والراديو.", 10, space_after=4)
_cols = [r_ for r_ in M.MARKETING_MONTHLY_Y1[:7]] + [[sum(r_[m] for r_ in M.MARKETING_MONTHLY_Y1[7:]) for m in range(12)]]
rows = []
for m in range(12):
    rows.append([f"{AR_MONTHS[m]} 2027", *[K(c_[m]) if c_[m] else "–" for c_ in _cols], K(M.MARKETING_MONTH_TOTAL_Y1[m])])
rows.append(["إجمالي 2027", *[K(sum(c_)) for c_ in _cols], K(M.MARKETING[0])])
table(["الشهر", *AR_SHORT_TABLE, "الإجمالي"], rows, widths=[0.9, 0.66, 0.68, 0.62, 0.7, 0.68, 0.56, 0.66, 0.66, 0.68],
      total_row=True, font_size=7.5)
assert sum(M.MARKETING_MONTH_TOTAL_Y1) == M.MARKETING[0]

h2("6.3 الميزانية حسب السنة")
para("السنوات 2–5: تُوزَّع الميزانية بالتساوي على الأشهر: " + "، و".join(
     f"{K(M.MARKETING[y] / 12)} دولار شهرياً في {2027 + y}" for y in range(1, 5))
     + "، بنفس توزيع الأنشطة في 2027، مع تخطيط المعرض والحملة الصيفية في الأشهر نفسها كل عام.", 10, space_after=4)
years = [str(2027 + y) for y in range(5)]
table(["", *years], [
    ["ميزانية التسويق (دولار)", *[K(v) for v in M.MARKETING]],
    ["متوسط شهري (دولار)", *[K(v / 12) for v in M.MARKETING]],
    ["نسبة من الإيرادات", *[f"{M.MARKETING[i] / M.PA['group_revenue'][i] * 100:.1f}%" for i in range(5)]],
], widths=[2.0, 0.98, 0.98, 0.98, 0.98, 0.98], font_size=9.5)

h2("6.4 مؤشرات الأداء")
table(["المؤشر", "الشهر 3", "الشهر 6", "الشهر 12"],
      [[ar, *[ar_num(x) for x in (a, b, c_)]] for ar, (_k, a, b, c_) in zip(AR_KPI, M.MARKETING_KPI)],
      widths=[4.0, 0.95, 0.95, 1.0], font_size=9.5)
para(f"شروط الدفع (المؤسس، ديسمبر 2026): تدفع راية نقداً عند التسليم وتستحوذ على {M.RAYA_SHARE*100:.0f}% من مبيعات السلاسل "
     "والمعارض؛ وتدفع بي تك وشبكة I LOCK والمعارض الأخرى خلال 60 يوماً. وإذا انخفضت حصة راية أو طالت مدد السداد، تزداد "
     "الأموال المطلوبة.", 9.5, False, MUTED)

doc.save(OUT)
print("Arabic marketing plan written:", OUT)
