"""Copies the engine, rules, model and examples into docs/ (the GitHub Pages site and the HF Space).

Run after any change to js/humscan.js or humscan/rules/*.json:  python scripts/build_site.py
CI fails if docs/ is out of date (python scripts/build_site.py --check).
"""
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
COPIES = {
    ROOT / "js" / "humscan.js": DOCS / "humscan.js",
    ROOT / "humscan" / "rules" / "fr.json": DOCS / "fr.json",
    ROOT / "humscan" / "rules" / "en.json": DOCS / "en.json",
    ROOT / "humscan" / "rules" / "model.json": DOCS / "model.json",
}
EXAMPLES = {
    "fr_ai": "tests/fixtures/fr_ai.md",
    "en_ai": "tests/fixtures/en_ai.md",
    "pair_before": "tests/fixtures/pair_fr_before.md",
    "pair_after": "tests/fixtures/pair_fr_after.md",
}


def rules_doc() -> str:
    out = ["# Rules / Règles", "",
           "Generated from `humscan/rules/*.json` by `scripts/build_site.py`. Do not edit by hand.",
           "Généré depuis `humscan/rules/*.json` par `scripts/build_site.py`. Ne pas modifier à la main.", "",
           "Severity 1, 2, 3 weighs 1, 2, 4 points. Allowance = occurrences per 1000 words before any penalty. "
           "Rules marked *web* only apply with `--profile web` (house style, not detection).", "",
           "Sévérité 1, 2, 3 = 1, 2, 4 points. Tolérance = occurrences admises par tranche de 1000 mots avant pénalité. "
           "Les règles *web* ne s'appliquent qu'avec `--profile web` (style maison, pas détection).", ""]
    for lang, title in (("fr", "Français"), ("en", "English")):
        data = json.loads((ROOT / "humscan" / "rules" / f"{lang}.json").read_text(encoding="utf-8"))
        out += [f"## {title} ({len(data['rules'])})", "", "| Rule | Category | Sev. | Allow. | EN | FR |", "|---|---|---|---|---|---|"]
        for r in data["rules"]:
            prof = " *web*" if r.get("profile") else ""
            cell = lambda t: t.replace("|", "\\|")
            out.append(f"| `{r['id']}`{prof} | {r['category']} | {r['severity']} | {r.get('allow_per_1000', 0)} | {cell(r['message']['en'])} | {cell(r['message']['fr'])} |")
        out.append("")
    return "\n".join(out)


def skill_rules_doc() -> str:
    out = ["# Catalogue des règles humscan", "",
           "Généré depuis `humscan/rules/*.json`. Sévérité : 1 faible, 2 moyenne, 3 forte (pèse 4 points). "
           "« Tolérance » = occurrences admises par tranche de 1000 mots avant pénalité.", ""]
    for lang, title in (("fr", "Français"), ("en", "Anglais")):
        data = json.loads((ROOT / "humscan" / "rules" / f"{lang}.json").read_text(encoding="utf-8"))
        out += [f"## {title} ({len(data['rules'])} règles)", "",
                "| Règle | Catégorie | Sév. | Tolérance | Ce qui est repéré | Correction |", "|---|---|---|---|---|---|"]
        for r in data["rules"]:
            prof = " (profil web)" if r.get("profile") else ""
            fix = (r.get("fix") or {}).get("fr", "")
            out.append(f"| `{r['id']}`{prof} | {r['category']} | {r['severity']} | {r.get('allow_per_1000', 0)} | {r['message']['fr']} | {fix} |")
        out.append("")
    return "\n".join(out)


def expected():
    out = {dst: src.read_bytes() for src, dst in COPIES.items()}
    out[ROOT / "RULES.md"] = rules_doc().encode("utf-8")
    out[ROOT / "skills" / "seo-humanizer" / "references" / "regles.md"] = skill_rules_doc().encode("utf-8")
    ex = {k: (ROOT / v).read_text(encoding="utf-8") for k, v in EXAMPLES.items()}
    out[DOCS / "examples.json"] = json.dumps(ex, ensure_ascii=False, indent=1).encode("utf-8")
    return out


def main():
    check = "--check" in sys.argv
    stale = []
    for dst, data in expected().items():
        if check:
            if not dst.exists() or dst.read_bytes() != data:
                stale.append(dst.relative_to(ROOT))
        else:
            dst.write_bytes(data)
    if check and stale:
        print("docs/ out of date, run: python scripts/build_site.py\n  " + "\n  ".join(map(str, stale)))
        return 1
    if not check:
        print("docs/ updated")
    return 0


if __name__ == "__main__":
    sys.exit(main())
