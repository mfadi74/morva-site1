# -*- coding: utf-8 -*-
"""Translate the text of the brief's HTML and add right-to-left styling."""
import html, re

def translate_html(body, tr):
    def text_node(m):
        raw = m.group(1)
        if not raw.strip():
            return m.group(0)
        return ">" + html.escape(tr(html.unescape(raw)), quote=False) + "<"
    body = re.sub(r">([^<]+)<", text_node, body)
    body = re.sub(r'alt="([^"]*)"', lambda m: 'alt="' + html.escape(tr(html.unescape(m.group(1)))) + '"', body)
    return body

RTL_CSS = """
<style>
  .brief, .brief *{font-family:'Noto Naskh Arabic','Noto Sans Arabic',Tahoma,Arial,sans-serif !important;}
  .brief{direction:rtl;text-align:right;}
  table.t th, table.t td{text-align:left;}
  table.t th:first-child, table.t td:first-child{text-align:right;}
  .alert{border-left:none;border-right:5px solid var(--gold);}
  .offer ul{padding-left:0;padding-right:18px;}
  .kpi:nth-child(2n){border-right:inherit;}
  .mkt::before{left:auto;right:0;}
  .eyebrow, .phase .p, .mkt .c{letter-spacing:0;}
</style>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Naskh+Arabic:wght@400;700&display=swap">
"""
