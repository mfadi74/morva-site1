# -*- coding: utf-8 -*-
"""Arabic translation layer for the NORCO builders.

Run a builder with NORCO_LANG=ar to produce the Arabic, right-to-left version. Every piece of text is looked up
in ar_text.AR by a key in which each number is replaced by a numbered slot (⟦0⟧, ⟦1⟧, ...), so the Arabic stays
correct when the model's figures change. A text with no translation is reported at the end of the build
(NORCO_LANG=ar and a missing key makes the build fail, so nothing goes out half-translated).
"""
import json, os, re, sys, atexit

LANG = os.environ.get("NORCO_LANG", "en")
AR = LANG == "ar"
EXTRACT = os.environ.get("NORCO_EXTRACT")          # path: write every key seen (for translating)
NUM = re.compile(r"\d+(?:,\d{3})*(?:\.\d+)?")
LATIN = re.compile(r"[A-Za-z]")

_seen, _missing = [], []

def key_of(s):
    nums = NUM.findall(s)
    it = iter(range(len(nums)))
    return NUM.sub(lambda m: f"⟦{next(it)}⟧", s), nums

def _load():
    if not AR and not EXTRACT:
        return {}
    try:
        from ar_text import AR as table
    except ImportError:
        table = {}
    return table

_TABLE = _load()

def tr(s):
    """Translate one piece of text (English in, Arabic out when NORCO_LANG=ar)."""
    if not isinstance(s, str) or not (AR or EXTRACT) or not LATIN.search(s):
        return s
    core = s.strip()
    lead, trail = s[:len(s) - len(s.lstrip())], s[len(s.rstrip()):]
    k, nums = key_of(core)
    if EXTRACT and k not in _seen:
        _seen.append(k)
    if not AR:
        return s
    if k not in _TABLE:
        if k not in _missing:
            _missing.append(k)
        return s
    out = _TABLE[k]
    for i, n in enumerate(nums):
        out = out.replace(f"⟦{i}⟧", n)
    return lead + out + trail

def _report():
    if EXTRACT:
        old = []
        if os.path.exists(EXTRACT):
            with open(EXTRACT, encoding="utf-8") as f:
                old = json.load(f)
        merged = old + [k for k in _seen if k not in old]
        with open(EXTRACT, "w", encoding="utf-8") as f:
            json.dump(merged, f, ensure_ascii=False, indent=0)
    if AR and _missing:
        with open(os.path.join(os.path.dirname(__file__), "ar_missing.json"), "w", encoding="utf-8") as f:
            json.dump(_missing, f, ensure_ascii=False, indent=0)
        sys.stderr.write(f"\n[i18n] {len(_missing)} text(s) without an Arabic translation — see build/ar_missing.json\n")
        os._exit(3)

atexit.register(_report)
