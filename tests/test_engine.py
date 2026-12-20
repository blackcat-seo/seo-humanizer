"""Behaviour tests for the Python engine. Run: python tests/test_engine.py (or pytest)."""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from humscan.engine import compare, compile_rule_pattern, parse, scan  # noqa: E402

FX = os.path.join(ROOT, "tests", "fixtures")


def read(name):
    with open(os.path.join(FX, name), encoding="utf-8") as f:
        return f.read()


def test_rules_compile_and_are_unique():
    for lang in ("fr", "en"):
        data = json.load(open(os.path.join(ROOT, "humscan", "rules", f"{lang}.json"), encoding="utf-8"))
        ids = [r["id"] for r in data["rules"]]
        assert len(ids) == len(set(ids)), lang
        for r in data["rules"]:
            assert r["id"].startswith(lang + "."), r["id"]
            assert r["severity"] in (1, 2, 3), r["id"]
            assert r["scope"] in ("text", "sentence_start", "heading", "heading_case", "raw"), r["id"]
            assert r["message"]["en"] and r["message"]["fr"], r["id"]
            compile_rule_pattern(r["pattern"])


def test_unicode_boundary():
    rx = compile_rule_pattern(r"\bessentiel\b")
    assert rx.search("C'est essentiel.")
    assert not rx.search("essentielle")       # accented-language boundary, not ASCII \b
    assert not rx.search("inessentiel")


def test_ai_fixtures_score_low():
    assert scan(read("fr_ai.md"))["score"] < 35
    assert scan(read("en_ai.md"))["score"] < 35


def test_human_fixtures_have_no_rule_above_allowance():
    for f in ("fr_human.md", "en_human.md"):
        r = scan(read(f))
        assert not [x for x in r["findings"] if x["excess"] > 0], f
        assert r["score"] >= 60, (f, r["score"])


def test_language_detection():
    assert scan(read("fr_ai.md"))["lang"] == "fr"
    assert scan(read("en_ai.md"))["lang"] == "en"


def test_markdown_parsing_edges():
    d = parse(read("edge_markdown.md"))
    text = " ".join(b["text"] for b in d["blocks"])
    assert "print(" not in text                     # fenced code ignored
    assert "commentaire" not in text                # HTML comment ignored
    assert "front matter" not in text               # front matter ignored
    assert len(d["links"]) == 2                     # markdown link with title + autolink
    assert len(d["tables"]) == 1 and len(d["tables"][0]["rows"]) == 3
    assert any(b["text"].startswith("M. Tremblay") or "M. Tremblay" in b["text"] for b in d["blocks"])
    r = scan(read("edge_markdown.md"))
    assert "short_text" in r["warnings"]
    assert not [f for f in r["findings"] if f["id"] == "fr.opener.il-convient"]


def test_html_input():
    r = scan(read("edge_html.html"))
    assert r["lang"] == "en"
    ids = {f["id"] for f in r["findings"]}
    assert "en.opener.world-where" in ids and "en.vocab.key-role" in ids and "en.syntax.not-x-but-y" in ids
    d = parse(read("edge_html.html"))
    assert [l["url"] for l in d["links"]] == ["https://www.hubspot.com/", "https://www.pipedrive.com/"]


def test_profiles():
    t = "Le délai est court — trois jours. " * 30
    assert any(f["id"] == "fr.typo.tiret-cadratin" for f in scan(t, profile="web")["findings"])
    assert not any(f["id"] == "fr.typo.tiret-cadratin" for f in scan(t, profile="neutral")["findings"])


def test_seo_guard():
    good = compare(read("pair_fr_before.md"), read("pair_fr_after.md"), keyword="audit SEO technique")
    assert good["status"] == "pass", good["issues"]
    assert 0.3 < good["rewrite_ratio"] < 0.8
    bad = compare(read("pair_fr_before.md"), read("pair_fr_after_bad.md"), keyword="audit SEO technique")
    codes = {i["code"] for i in bad["issues"]}
    assert bad["status"] == "fail"
    assert {"keyword_left_h1", "keyword_left_intro", "links_missing", "table_lost"} <= codes
    assert "62" in bad["numbers_missing"]


if __name__ == "__main__":
    fails = 0
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            try:
                fn()
                print("ok  ", name)
            except AssertionError as e:
                fails += 1
                print("FAIL", name, e)
    sys.exit(1 if fails else 0)
