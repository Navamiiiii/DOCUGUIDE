"""Checks for i18n.py. Run from the project root:  python tests/test_i18n.py"""
import ast
import os
import string
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import i18n
from i18n import STRINGS, LANG_CHOICES, DEFAULT_LANG, lang_code, t

FORBIDDEN = {"app", "chatbot", "data_manager", "nlp"}
# Notes that are intentionally empty in English and shown only in Kannada
EN_MAY_BE_EMPTY = {"data_note", "chat_note"}


def placeholders(text):
    return {name for _, name, _, _ in string.Formatter().parse(text) if name}


def test_same_keys():
    en, kn = set(STRINGS["en"]), set(STRINGS["kn"])
    assert en == kn, f"Only in en: {sorted(en - kn)}  Only in kn: {sorted(kn - en)}"


def test_same_placeholders():
    for key in STRINGS["en"]:
        a = placeholders(STRINGS["en"][key])
        b = placeholders(STRINGS["kn"][key])
        assert a == b, f"Placeholder mismatch in '{key}': en={a} kn={b}"


def test_no_empty_kannada():
    for key, value in STRINGS["en"].items():
        if value.strip() and key not in EN_MAY_BE_EMPTY:
            assert STRINGS["kn"][key].strip(), f"Kannada text empty for '{key}'"


def test_language_choices():
    assert [code for _, code in LANG_CHOICES] == list(STRINGS)


def test_lang_code():
    assert lang_code("kn") == "kn"
    assert lang_code(LANG_CHOICES[1][0]) == "kn"  # the Kannada-script label
    assert lang_code(" Kannada ") == "kn"
    assert lang_code("English") == DEFAULT_LANG
    assert lang_code(None) == DEFAULT_LANG
    assert lang_code("xyz") == DEFAULT_LANG


def test_t_behaviour():
    assert t("tab_home", "en") == "Home"
    assert t("tab_home", "kn") != "Home"
    assert t("no_such_key", "kn") == "no_such_key"
    assert "3" in t("search_many", "en", count=3)
    assert "3" in t("search_many", "kn", count=3)


def test_no_forbidden_imports():
    with open(i18n.__file__, encoding="utf-8") as f:
        tree = ast.parse(f.read())
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names = [n.name.split(".")[0] for n in node.names]
        elif isinstance(node, ast.ImportFrom):
            names = [(node.module or "").split(".")[0]]
        else:
            continue
        bad = FORBIDDEN.intersection(names)
        assert not bad, f"i18n.py must not import {bad}"


if __name__ == "__main__":
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    failed = 0
    for fn in tests:
        try:
            fn()
            print("PASS", fn.__name__)
        except AssertionError as err:
            failed += 1
            print("FAIL", fn.__name__, "-", err)
    print("\nAll i18n checks passed." if not failed else f"\n{failed} check(s) failed.")
    sys.exit(1 if failed else 0)
