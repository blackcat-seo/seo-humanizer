"""Python and JavaScript engines must agree on every fixture.

Run: python -m pytest tests  (or python tests/test_parity.py)
Needs node on PATH.
"""
import glob
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from humscan.engine import compare, scan  # noqa: E402

JS = r"""
const h = require(process.argv[1]);
const fs = require('fs');
const files = JSON.parse(process.argv[2]);
const out = {};
for (const f of files) {
  const t = fs.readFileSync(f, 'utf8');
  out[f] = {web: h.scan(t, {profile: 'web'}), neutral: h.scan(t, {profile: 'neutral'})};
}
const pairs = JSON.parse(process.argv[3]);
out.__pairs = pairs.map(([a, b, k]) => h.compare(fs.readFileSync(a, 'utf8'), fs.readFileSync(b, 'utf8'), {keyword: k}));
process.stdout.write(JSON.stringify(out));
"""

PAIRS_FILE = os.path.join(ROOT, "tests", "fixtures", "pairs.json")


def summarize(r):
    return {
        "lang": r["lang"], "score": r["score"], "lexical_points": r["lexical_points"],
        "lexical_density": r["lexical_density"], "stats": r["stats"], "warnings": r["warnings"],
        "findings": [(f["id"], f["count"], f["allowed"], f["points"], [h["line"] for h in f["hits"]], [h["match"] for h in f["hits"]]) for f in r["findings"]],
    }


def run():
    files = sorted(glob.glob(os.path.join(ROOT, "tests", "fixtures", "*.md")) + glob.glob(os.path.join(ROOT, "tests", "fixtures", "*.html")))
    pairs = json.load(open(PAIRS_FILE)) if os.path.exists(PAIRS_FILE) else []
    pairs = [[os.path.join(ROOT, a), os.path.join(ROOT, b), k] for a, b, k in pairs]
    js = subprocess.run(["node", "-e", JS, os.path.join(ROOT, "js", "humscan.js"), json.dumps(files), json.dumps(pairs)],
                        capture_output=True, text=True, check=True)
    jr = json.loads(js.stdout)
    errors = []
    for f in files:
        text = open(f, encoding="utf-8").read()
        for prof in ("web", "neutral"):
            py = summarize(scan(text, profile=prof))
            jj = json.loads(json.dumps(summarize(jr[f][prof])))
            py = json.loads(json.dumps(py))
            if py != jj:
                for k in py:
                    if py[k] != jj[k]:
                        errors.append(f"{os.path.basename(f)} [{prof}] {k}:\n  py={py[k]}\n  js={jj[k]}")
    for (a, b, k), jcmp in zip(pairs, jr["__pairs"]):
        pc = json.loads(json.dumps(compare(open(a).read(), open(b).read(), keyword=k)))
        if pc != jcmp:
            errors.append(f"compare {os.path.basename(a)}: py={pc} js={jcmp}")
    return files, errors


def test_parity():
    files, errors = run()
    assert files
    assert not errors, "\n".join(errors)


if __name__ == "__main__":
    files, errors = run()
    print(f"{len(files)} fixtures")
    print("\n".join(errors) if errors else "parity OK")
    sys.exit(1 if errors else 0)
