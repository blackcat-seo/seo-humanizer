"""Command line: humscan FILE | humscan compare BEFORE AFTER."""
from __future__ import annotations

import argparse
import json
import sys

from . import __version__
from .engine import compare, scan

LABELS = {
    "en": {"score": "Humanity score", "verdict": "Verdict", "words": "Words", "issues": "Top issues",
           "none": "No rule above its allowance.", "stats": "Signals", "fix": "fix", "warn": "Warnings"},
    "fr": {"score": "Score d'humanité", "verdict": "Verdict", "words": "Mots", "issues": "Problèmes principaux",
           "none": "Aucune règle au-dessus de sa tolérance.", "stats": "Signaux", "fix": "correction", "warn": "Avertissements"},
}
VERDICTS = {"fr": {"human-like": "humain", "mixed": "mitigé", "ai-like": "marqué IA"},
            "en": {"human-like": "human-like", "mixed": "mixed", "ai-like": "AI-like"}}
STAT_LABELS = [
    ("sentence_len_cv", "sentence length variation (CV)", "variation des longueurs de phrase (CV)"),
    ("mattr", "lexical diversity (MATTR)", "diversité lexicale (MATTR)"),
    ("transition_rate", "sentences opening on a connector", "phrases ouvertes par un connecteur"),
    ("triplets_per_1000", "lists of three / 1000 words", "énumérations par trois / 1000 mots"),
    ("numbers_per_1000", "figures / 1000 words", "chiffres / 1000 mots"),
    ("named_per_1000", "named references / 1000 words", "références nommées / 1000 mots"),
    ("first_person_per_1000", "first person / 1000 words", "première personne / 1000 mots"),
    ("paragraph_len_cv", "paragraph length variation (CV)", "variation des longueurs de paragraphe (CV)"),
]


def _read(path: str) -> str:
    if path == "-":
        return sys.stdin.read()
    with open(path, encoding="utf-8") as f:
        return f.read()


def print_report(r: dict, ui: str, top: int) -> None:
    L = LABELS[ui]
    s = r["stats"]
    print(f"{L['score']}: {r['score']}/100  ({L['verdict']}: {VERDICTS[ui][r['verdict']]})  lang={r['lang']}  {L['words']}={s['words']}")
    if r["warnings"]:
        print(f"{L['warn']}: {', '.join(r['warnings'])}")
    print()
    active = [f for f in r["findings"] if f["excess"] > 0]
    print(L["issues"] + ":")
    if not active:
        print("  " + L["none"])
    for f in active[:top]:
        h = f["hits"][0]
        print(f"  [{f['severity']}] {f['id']}  x{f['count']} (+{f['points']})  {f['message'][ui]}")
        print(f"      l.{h['line']}: {h['excerpt']}")
        if f.get("fix") and f["fix"].get(ui):
            print(f"      {L['fix']}: {f['fix'][ui]}")
    print()
    print(L["stats"] + ":")
    for key, en, fr in STAT_LABELS:
        v = s.get(key)
        if v is not None:
            print(f"  {fr if ui == 'fr' else en}: {v}")


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] == "compare":
        p = argparse.ArgumentParser(prog="humscan compare", description="SEO guard: compare an original and its rewrite.")
        p.add_argument("before")
        p.add_argument("after")
        p.add_argument("--keyword", "-k")
        p.add_argument("--json", action="store_true")
        p.add_argument("--min-rewrite", type=float, default=None, help="fail if rewrite ratio is below this (e.g. 0.4)")
        a = p.parse_args(argv[1:])
        res = compare(_read(a.before), _read(a.after), keyword=a.keyword)
        if a.min_rewrite is not None and res["rewrite_ratio"] < a.min_rewrite:
            res["issues"].append({"level": "fail", "code": "rewrite_ratio_below_minimum"})
            res["status"] = "fail"
        if a.json:
            print(json.dumps(res, ensure_ascii=False, indent=1))
        else:
            print(f"status: {res['status']}  rewrite_ratio: {res['rewrite_ratio']}  words: {res['words_before']} -> {res['words_after']}")
            for i in res["issues"]:
                print(f"  {i['level']}: {i['code']}")
            for k in ("links_missing", "anchors_changed", "numbers_missing"):
                if res.get(k):
                    print(f"  {k}: {res[k]}")
            if res.get("keyword_before"):
                print(f"  keyword before: {res['keyword_before']}")
                print(f"  keyword after:  {res['keyword_after']}")
        return 1 if res["status"] == "fail" else 0

    p = argparse.ArgumentParser(prog="humscan", description="Scan text for AI-writing tells (FR/EN).")
    p.add_argument("files", nargs="+")
    p.add_argument("--lang", default="auto", choices=["auto", "fr", "en"])
    p.add_argument("--profile", default="neutral", choices=["web", "neutral"],
                   help="neutral (default): detection rules only. web: adds the BlackCat house-style rules (no em or en dashes).")
    p.add_argument("--format", default="auto", choices=["auto", "md", "html", "text"])
    p.add_argument("--json", action="store_true")
    p.add_argument("--ui", default=None, choices=["fr", "en"], help="report language (default: text language)")
    p.add_argument("--top", type=int, default=12)
    p.add_argument("--min-score", type=float, default=None, help="exit 1 if a file scores below this")
    p.add_argument("--version", action="version", version=__version__)
    a = p.parse_args(argv)
    code = 0
    results = []
    for path in a.files:
        r = scan(_read(path), lang=a.lang, profile=a.profile, fmt=a.format)
        r["file"] = path
        results.append(r)
        if a.min_score is not None and r["score"] < a.min_score:
            code = 1
    if a.json:
        print(json.dumps(results if len(results) > 1 else results[0], ensure_ascii=False, indent=1))
    else:
        for r in results:
            if len(results) > 1:
                print(f"== {r['file']}")
            print_report(r, a.ui or r["lang"], a.top)
            print()
    return code


if __name__ == "__main__":
    sys.exit(main())
