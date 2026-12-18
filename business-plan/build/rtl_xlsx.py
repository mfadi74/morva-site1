# -*- coding: utf-8 -*-
"""Right-to-left Arabic workbook: sheet views, translated sheet names (formula references follow), Arabic formula texts."""
import re

def make_rtl(wb, tr):
    names = {ws.title: tr(ws.title)[:31] for ws in wb.worksheets}
    for ws in wb.worksheets:
        ws.sheet_view.rightToLeft = True
        for row in ws.iter_rows():
            for c in row:
                v = c.value
                if isinstance(v, str) and v.startswith("="):
                    for old, new in names.items():
                        v = v.replace(f"'{old}'!", f"'{new}'!")
                        v = re.sub(rf"(?<![\w']){re.escape(old)}!", f"'{new}'!", v)
                    v = re.sub(r'"([^"]*[A-Za-z][^"]*)"', lambda m: '"' + tr(m.group(1)) + '"', v)
                    c.value = v
    for ws in wb.worksheets:
        ws.title = names[ws.title]
