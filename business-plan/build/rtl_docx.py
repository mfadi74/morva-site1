# -*- coding: utf-8 -*-
"""Turn a finished python-docx Document into a right-to-left Arabic document."""
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

FONT = "Arial"
PPR_AFTER_BIDI = ("w:adjustRightInd", "w:snapToGrid", "w:spacing", "w:ind", "w:contextualSpacing", "w:mirrorIndents",
                  "w:suppressOverlap", "w:jc", "w:textDirection", "w:textAlignment", "w:textboxTightWrap",
                  "w:outlineLvl", "w:divId", "w:cnfStyle", "w:rPr", "w:sectPr", "w:pPrChange")

def _para(p):
    pPr = p.get_or_add_pPr()
    if pPr.find(qn("w:bidi")) is None:
        pPr.insert_element_before(OxmlElement("w:bidi"), *PPR_AFTER_BIDI)
    jc = pPr.find(qn("w:jc"))
    if jc is not None and jc.get(qn("w:val")) == "right":      # number columns: align to the far (left) side in RTL
        jc.set(qn("w:val"), "left")
    ind = pPr.find(qn("w:ind"))                                  # indents swap sides
    if ind is not None:
        l, r = ind.get(qn("w:left")), ind.get(qn("w:right"))
        for att in ("w:left", "w:right"):
            if ind.get(qn(att)) is not None: del ind.attrib[qn(att)]
        if l: ind.set(qn("w:right"), l)
        if r: ind.set(qn("w:left"), r)
    for r in p.iter(qn("w:r")):
        rPr = r.find(qn("w:rPr"))
        if rPr is None:
            rPr = OxmlElement("w:rPr"); r.insert(0, rPr)
        rf = rPr.find(qn("w:rFonts"))
        if rf is None:
            rf = OxmlElement("w:rFonts"); rPr.insert(0, rf)
        for att in ("w:ascii", "w:hAnsi", "w:cs"): rf.set(qn(att), FONT)
        for src, dst in (("w:b", "w:bCs"), ("w:i", "w:iCs")):       # complex-script bold/italic follow the Latin setting
            e = rPr.find(qn(src))
            if e is not None and rPr.find(qn(dst)) is None:
                cs = OxmlElement(dst)
                if e.get(qn("w:val")) is not None: cs.set(qn("w:val"), e.get(qn("w:val")))
                rPr.append(cs)
        sz = rPr.find(qn("w:sz"))
        if sz is not None and rPr.find(qn("w:szCs")) is None:
            e = OxmlElement("w:szCs"); e.set(qn("w:val"), sz.get(qn("w:val"))); rPr.append(e)
        if rPr.find(qn("w:rtl")) is None: rPr.append(OxmlElement("w:rtl"))

def _page_breaks_to_before(body):
    """A paragraph holding only a page break becomes 'page break before' on the next paragraph, so a table that
    ends at the foot of a page cannot leave an empty page behind it."""
    for p in list(body.iter(qn("w:p"))):
        brs = p.findall(".//" + qn("w:br"))
        texts = "".join(t.text or "" for t in p.iter(qn("w:t")))
        if len(brs) == 1 and brs[0].get(qn("w:type")) == "page" and not texts.strip():
            nxt = p.getnext()
            while nxt is not None and nxt.tag != qn("w:p"):
                nxt = nxt.getnext()
            if nxt is None:
                continue
            pPr = nxt.get_or_add_pPr() if hasattr(nxt, "get_or_add_pPr") else None
            if pPr is None:
                continue
            if pPr.find(qn("w:pageBreakBefore")) is None:
                pPr.insert_element_before(OxmlElement("w:pageBreakBefore"), "w:framePr", "w:widowControl", "w:numPr",
                                          "w:suppressLineNumbers", "w:pBdr", "w:shd", "w:tabs", "w:suppressAutoHyphens",
                                          "w:kinsoku", "w:wordWrap", "w:overflowPunct", "w:topLinePunct", "w:autoSpaceDE",
                                          "w:autoSpaceDN", "w:bidi", "w:adjustRightInd", "w:snapToGrid", "w:spacing",
                                          "w:ind", "w:jc")
            prev = p.getprevious()                                   # drop the empty spacer paragraph a table leaves
            p.getparent().remove(p)

def make_rtl(doc):
    _page_breaks_to_before(doc.element.body)
    parts = [doc.element.body] + [s.footer._element for s in doc.sections] + [s.header._element for s in doc.sections]
    for part in parts:
        for p in part.iter(qn("w:p")): _para(p)
        for tbl in part.iter(qn("w:tbl")):
            tblPr = tbl.find(qn("w:tblPr"))
            if tblPr.find(qn("w:bidiVisual")) is None:
                tblPr.insert_element_before(OxmlElement("w:bidiVisual"), "w:tblStyleRowBandSize", "w:tblStyleColBandSize",
                                            "w:tblW", "w:jc", "w:tblCellSpacing", "w:tblInd", "w:tblBorders", "w:shd",
                                            "w:tblLayout", "w:tblCellMar", "w:tblLook")
    for tbl in doc.element.body.iter(qn("w:tbl")):                  # keep tables from splitting off their header
        rows = tbl.findall(qn("w:tr"))
        if not rows: continue
        trPr = rows[0].find(qn("w:trPr"))
        if trPr is None:
            trPr = OxmlElement("w:trPr"); rows[0].insert(0, trPr)
        if trPr.find(qn("w:tblHeader")) is None: trPr.append(OxmlElement("w:tblHeader"))
        keep_rows = rows[:-1] if len(rows) <= 22 else rows[:2]
        for tr in keep_rows:
            for p in tr.iter(qn("w:p")):
                pPr = p.get_or_add_pPr()
                if pPr.find(qn("w:keepNext")) is None:
                    pPr.insert_element_before(OxmlElement("w:keepNext"), "w:keepLines", "w:pageBreakBefore", "w:framePr",
                                              "w:widowControl", "w:numPr", "w:suppressLineNumbers", "w:pBdr", "w:shd",
                                              "w:tabs", "w:suppressAutoHyphens", "w:kinsoku", "w:wordWrap", "w:overflowPunct",
                                              "w:topLinePunct", "w:autoSpaceDE", "w:autoSpaceDN", "w:bidi", "w:adjustRightInd",
                                              "w:snapToGrid", "w:spacing", "w:ind", "w:jc")
    for s in doc.sections:
        sp = s._sectPr
        if sp.find(qn("w:bidi")) is None:
            sp.insert_element_before(OxmlElement("w:bidi"), "w:rtlGutter", "w:docGrid", "w:printerSettings", "w:sectPrChange")
    st = doc.styles["Normal"].element.get_or_add_rPr()
    rf = st.find(qn("w:rFonts"))
    if rf is None:
        rf = OxmlElement("w:rFonts"); st.insert(0, rf)
    for att in ("w:ascii", "w:hAnsi", "w:cs"): rf.set(qn(att), FONT)
    lang = OxmlElement("w:lang"); lang.set(qn("w:val"), "ar-EG"); lang.set(qn("w:bidi"), "ar-EG"); st.append(lang)
