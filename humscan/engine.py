"""humscan engine: deterministic scan of AI-writing tells, FR and EN.

The JavaScript engine (js/humscan.js) implements the same algorithm step by step.
Any change here must be mirrored there; tests/test_parity.py checks both on the
fixtures.
"""
from __future__ import annotations

import json
import math
import re
import unicodedata
from pathlib import Path

RULES_DIR = Path(__file__).resolve().parent / "rules"

LETTERS = "A-Za-z0-9_\u00C0-\u00D6\u00D8-\u00F6\u00F8-\u00FF\u0152\u0153"
_L = "[" + LETTERS + "]"
_BOUNDARY = "(?:(?<!" + _L + ")(?=" + _L + ")|(?<=" + _L + ")(?!" + _L + "))"
WORD_RE = re.compile("[" + LETTERS + "]+(?:['-][" + LETTERS + "]+)*")
NUMBER_RE = re.compile(r"(?<![" + LETTERS + r"])\d+(?:[.,]\d+)?")
YEAR_RE = re.compile(r"(?<!\d)(?:19|20)\d\d(?!\d)")
SEVERITY_WEIGHT = {1: 1, 2: 2, 3: 4}
# Verdict thresholds, chosen on the calibration corpora (benchmark/README.md):
# below 30 flags 3-7% of human web pages and 6-7% of human news; 50 and up is reached by ~86% of human news
# and ~94% of human web pages (FR).
AI_BELOW = 30.0
HUMAN_AT = 50.0


def _r4(x: float) -> float:
    """Round half up to 4 decimals, identical to JS Math.round(x*1e4)/1e4."""
    return math.floor(x * 10000 + 0.5) / 10000


def _r1(x: float) -> float:
    return math.floor(x * 10 + 0.5) / 10

TRANSITIONS = {
    "fr": ["cependant", "néanmoins", "toutefois", "par ailleurs", "en outre", "de plus", "en effet",
           "ainsi", "par conséquent", "en revanche", "d'autre part", "d'une part", "premièrement",
           "deuxièmement", "troisièmement", "finalement", "enfin", "en conclusion", "pour conclure",
           "en résumé", "en somme", "de surcroît", "également", "aussi", "d'ailleurs", "certes",
           "en fin de compte", "dans ce contexte", "dans cette optique", "à cet égard"],
    "en": ["however", "moreover", "furthermore", "nevertheless", "therefore", "consequently",
           "additionally", "indeed", "thus", "hence", "firstly", "secondly", "thirdly", "finally",
           "in conclusion", "to summarize", "in summary", "in addition", "on the other hand",
           "as a result", "ultimately", "overall", "notably", "importantly", "that said"],
}
FIRST_PERSON = {
    "fr": ["je", "j'", "nous", "notre", "nos", "moi", "mon", "ma", "mes", "on"],
    "en": ["i", "i'm", "i've", "i'd", "we", "we're", "we've", "our", "us", "my", "me"],
}
STOPWORDS = {
    "fr": ["le", "la", "les", "des", "et", "est", "une", "dans", "pour", "que", "qui", "pas", "sur", "avec", "vous", "sont", "du", "au"],
    "en": ["the", "and", "is", "are", "of", "to", "in", "that", "for", "with", "you", "this", "it", "on", "be", "was", "as"],
}
TRIPLET = {
    "fr": "(?:%(w)s(?: %(w)s){0,2}), (?:%(w)s(?: %(w)s){0,2}),? (?:et|ou) %(w)s",
    "en": "(?:%(w)s(?: %(w)s){0,2}), (?:%(w)s(?: %(w)s){0,2}),? (?:and|or) %(w)s",
}
ABBREV = re.compile(r"(?<![" + LETTERS + r"])(M|Mme|Mlle|MM|Dr|Pr|St|Ste|Mr|Mrs|Ms|vs|cf|p|ex|etc|e\.g|i\.e|n°|No|Inc|Ltd|av|J\.-C)\.(?=\s)", re.I)
SENT_SPLIT = re.compile(r"(?<=[.!?…])\s+(?=[«\"'(\[]?\s?[A-Z\u00C0-\u00DE0-9])")


# ----------------------------------------------------------------------------- regex

def compile_rule_pattern(pattern: str, case_sensitive: bool = False):
    """Rewrite \\b and \\w into Unicode-letter versions so FR accents behave the same
    in Python and JavaScript."""
    out = []
    i, in_class = 0, False
    while i < len(pattern):
        c = pattern[i]
        if c == "\\" and i + 1 < len(pattern):
            n = pattern[i + 1]
            if n == "b" and not in_class:
                out.append(_BOUNDARY)
            elif n == "w":
                out.append(LETTERS if in_class else _L)
            else:
                out.append(c + n)
            i += 2
            continue
        if c == "[" and not in_class:
            in_class = True
        elif c == "]" and in_class:
            in_class = False
        out.append(c)
        i += 1
    return re.compile("".join(out), 0 if case_sensitive else re.I)


# ----------------------------------------------------------------------------- text

def normalize(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    for a in ("\u2019", "\u2018", "\u02bc"):
        text = text.replace(a, "'")
    for s in ("\u00a0", "\u202f", "\u2009"):
        text = text.replace(s, " ")
    return text


def strip_accents(s: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


def html_to_markdown(html: str) -> str:
    h = html
    h = re.sub(r"(?is)<(script|style|noscript)[^>]*>.*?</\1>", " ", h)
    h = re.sub(r"(?is)<h([1-6])[^>]*>(.*?)</h\1>", lambda m: "\n\n" + "#" * int(m.group(1)) + " " + re.sub(r"\s+", " ", m.group(2)).strip() + "\n\n", h)
    h = re.sub(r"(?is)<a\s[^>]*href=[\"']([^\"']*)[\"'][^>]*>(.*?)</a>", lambda m: "[" + m.group(2) + "](" + m.group(1) + ")", h)
    h = re.sub(r"(?is)<li[^>]*>", "\n- ", h)
    h = re.sub(r"(?is)<(strong|b)>(.*?)</\1>", r"**\2**", h)
    h = re.sub(r"(?is)<tr[^>]*>", "\n|", h)
    h = re.sub(r"(?is)</t[dh]>", " |", h)
    h = re.sub(r"(?is)<br\s*/?>", "\n", h)
    h = re.sub(r"(?is)</?(p|div|section|article|ul|ol|table|tbody|thead|blockquote|header|footer|main)[^>]*>", "\n\n", h)
    h = re.sub(r"(?s)<[^>]+>", "", h)
    ents = {"&nbsp;": " ", "&amp;": "&", "&lt;": "<", "&gt;": ">", "&quot;": '"', "&#39;": "'", "&rsquo;": "'", "&laquo;": "«", "&raquo;": "»", "&mdash;": "—", "&ndash;": "–", "&hellip;": "…"}
    for k, v in ents.items():
        h = h.replace(k, v)
    h = re.sub(r"&#(\d+);", lambda m: chr(int(m.group(1))), h)
    return re.sub(r"\n{3,}", "\n\n", h)


def _blank_keep_lines(s: str) -> str:
    return "\n" * s.count("\n")


def clean_inline(s: str, links: list | None = None) -> str:
    s = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", s)

    def _link(m):
        if links is not None:
            links.append({"anchor": m.group(1).strip(), "url": m.group(2).strip()})
        return m.group(1)
    s = re.sub(r"\[([^\]]*)\]\(([^)\s]*)(?:\s+\"[^\"]*\")?\)", _link, s)
    def _auto(m):
        if links is not None:
            links.append({"anchor": m.group(1), "url": m.group(1)})
        return ""
    s = re.sub(r"<(https?://[^>]+)>", _auto, s)
    s = re.sub(r"https?://\S+", "", s)
    s = re.sub(r"`[^`]*`", "", s)
    s = re.sub(r"<[^>]+>", "", s)
    s = s.replace("**", "").replace("__", "").replace("~~", "")
    s = re.sub(r"(?<![" + LETTERS + r"])\*|\*(?![" + LETTERS + r"])", "", s)
    s = re.sub(r"[ \t]+", " ", s)
    return s.strip()


def parse(text: str, fmt: str = "auto") -> dict:
    text = normalize(text)
    if fmt == "html" or (fmt == "auto" and re.search(r"(?i)<(p|h[1-6]|div|article)[\s>]", text)):
        text = html_to_markdown(text)
    if text.startswith("---\n"):
        end = text.find("\n---\n", 4)
        if end != -1:
            text = _blank_keep_lines(text[: end + 5]) + text[end + 5:]
    text = re.sub(r"(?s)<!--.*?-->", lambda m: _blank_keep_lines(m.group(0)), text)
    lines = text.split("\n")
    in_fence = False
    for i, ln in enumerate(lines):
        if re.match(r"^\s*(```|~~~)", ln):
            in_fence = not in_fence
            lines[i] = ""
        elif in_fence:
            lines[i] = ""
    raw_lines = list(lines)

    blocks, links, tables = [], [], []
    para, para_line, cur_table = [], 0, None

    def flush():
        nonlocal para
        if para:
            t = clean_inline(" ".join(para), links)
            if t:
                blocks.append({"kind": "paragraph", "text": t, "line": para_line})
            para = []

    for idx, ln in enumerate(lines):
        n = idx + 1
        if not ln.strip():
            flush(); cur_table = None
            continue
        m = re.match(r"^\s{0,3}(#{1,6})\s+(.+?)\s*#*\s*$", ln)
        if m:
            flush(); cur_table = None
            blocks.append({"kind": "heading", "level": len(m.group(1)), "text": clean_inline(m.group(2), links), "line": n})
            continue
        if re.match(r"^\s*\|.*\|\s*$", ln):
            flush()
            cells = [c.strip() for c in ln.strip().strip("|").split("|")]
            if all(re.match(r"^:?-{2,}:?$", c) for c in cells if c) and any(cells):
                continue
            if cur_table is None:
                cur_table = {"line": n, "rows": []}
                tables.append(cur_table)
            cur_table["rows"].append([clean_inline(c, links) for c in cells])
            continue
        cur_table = None
        m = re.match(r"^\s{0,6}(?:[-*+]|\d{1,3}[.)])\s+(.+)$", ln)
        if m:
            flush()
            t = clean_inline(m.group(1), links)
            if t:
                blocks.append({"kind": "item", "text": t, "line": n})
            continue
        m = re.match(r"^\s*>\s?(.*)$", ln)
        if m:
            ln = m.group(1)
        if not para:
            para_line = n
        para.append(ln.strip())
    flush()
    return {"blocks": blocks, "links": links, "tables": tables, "raw_lines": raw_lines}


def split_sentences(text: str) -> list:
    protected = ABBREV.sub(lambda m: m.group(1) + "\u0001", text)
    parts = SENT_SPLIT.split(protected)
    return [p.replace("\u0001", ".").strip() for p in parts if p.strip()]


def words(text: str) -> list:
    return WORD_RE.findall(text)


def detect_lang(text: str) -> str:
    toks = [w.lower() for w in words(text)]
    fr = sum(1 for w in toks if w in STOPWORDS["fr"])
    en = sum(1 for w in toks if w in STOPWORDS["en"])
    return "fr" if fr >= en else "en"


# ----------------------------------------------------------------------------- stats

def _mean(xs):
    return sum(xs) / len(xs) if xs else 0.0


def _sd(xs):
    if len(xs) < 2:
        return 0.0
    m = _mean(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1))


def mattr(tokens: list, window: int) -> float:
    if not tokens:
        return 0.0
    if len(tokens) <= window:
        return len(set(tokens)) / len(tokens)
    counts = {}
    for t in tokens[:window]:
        counts[t] = counts.get(t, 0) + 1
    distinct = len(counts)
    total = distinct
    for i in range(window, len(tokens)):
        out_t, in_t = tokens[i - window], tokens[i]
        counts[out_t] -= 1
        if counts[out_t] == 0:
            del counts[out_t]
            distinct -= 1
        if in_t in counts:
            counts[in_t] += 1
        else:
            counts[in_t] = 1
            distinct += 1
        total += distinct
    return total / (len(tokens) - window + 1) / window


def _starts_with(sentence_lower: str, phrase: str) -> bool:
    if not sentence_lower.startswith(phrase):
        return False
    rest = sentence_lower[len(phrase):len(phrase) + 1]
    return rest == "" or not re.match("[" + LETTERS + "]", rest)


def compute_stats(doc: dict, lang: str) -> dict:
    prose = [b for b in doc["blocks"] if b["kind"] == "paragraph"]
    countable = [b for b in doc["blocks"] if b["kind"] in ("paragraph", "item", "heading")]
    all_words = [w for b in countable for w in words(b["text"])]
    n_words = len(all_words)
    sents = [s for b in prose for s in split_sentences(b["text"])]
    lens = [len(words(s)) for s in sents]
    lens = [x for x in lens if x > 0]
    mean_len = _mean(lens)
    cv = (_sd(lens) / mean_len) if mean_len else 0.0
    toks = [w.lower() for b in doc["blocks"] if b["kind"] in ("paragraph", "item") for w in words(b["text"])]
    window = 50 if len(toks) < 200 else 100
    trans = TRANSITIONS[lang]
    starts = 0
    opener_repeat = 0
    prev_first = None
    for s in sents:
        sl = s.lower().lstrip("«\"'( ")
        if any(_starts_with(sl, t) for t in trans):
            starts += 1
        fw = words(sl)[:1]
        first = fw[0] if fw else None
        if first is not None and first == prev_first:
            opener_repeat += 1
        prev_first = first
    para_lens = [len(words(b["text"])) for b in prose]
    para_lens = [x for x in para_lens if x > 0]
    para_cv = (_sd(para_lens) / _mean(para_lens)) if len(para_lens) >= 3 and _mean(para_lens) else None
    w = "[" + LETTERS + "'-]+"
    trip = re.compile(TRIPLET[lang] % {"w": w}, re.I)
    body = " \n ".join(b["text"] for b in doc["blocks"] if b["kind"] in ("paragraph", "item"))
    triplets = len(trip.findall(body))
    numbers = len(NUMBER_RE.findall(body))
    years = len(YEAR_RE.findall(body))
    fp = set(FIRST_PERSON[lang])
    first_person = sum(1 for t in toks if t in fp)
    named = 0
    for s in sents:
        ws = words(s)
        for tok in ws[1:]:
            if tok[0].isupper() and not (lang == "en" and tok in ("I", "I'm", "I've", "I'd")):
                named += 1
    headings = [b for b in doc["blocks"] if b["kind"] == "heading"]
    hq = sum(1 for h in headings if h["text"].rstrip().endswith("?"))
    first_words = {}
    for h in headings:
        hw = words(h["text"].lower())
        if hw:
            first_words[hw[0]] = first_words.get(hw[0], 0) + 1
    per_k = (1000.0 / n_words) if n_words else 0.0
    return {
        "words": n_words,
        "sentences": len(lens),
        "paragraphs": len(para_lens),
        "mean_sentence_len": _r4(mean_len),
        "sentence_len_cv": _r4(cv),
        "mattr": _r4(mattr(toks, window)),
        "transition_rate": _r4(starts / len(sents)) if sents else 0.0,
        "opener_repeat_rate": _r4(opener_repeat / len(sents)) if sents else 0.0,
        "paragraph_len_cv": _r4(para_cv) if para_cv is not None else None,
        "triplets_per_1000": _r4(triplets * per_k),
        "numbers_per_1000": _r4(numbers * per_k),
        "years": years,
        "first_person_per_1000": _r4(first_person * per_k),
        "named_per_1000": _r4(named * per_k),
        "links": len(doc["links"]),
        "tables": len(doc["tables"]),
        "headings": len(headings),
        "heading_question_share": _r4(hq / len(headings)) if headings else 0.0,
        "heading_same_first_word": _r4(max(first_words.values()) / len(headings)) if headings and first_words else 0.0,
    }


# ----------------------------------------------------------------------------- rules

_RULE_CACHE: dict = {}


def load_rules(lang: str, rules_dir: Path | None = None) -> dict:
    key = (lang, str(rules_dir))
    if key not in _RULE_CACHE:
        d = Path(rules_dir) if rules_dir else RULES_DIR
        data = json.loads((d / f"{lang}.json").read_text(encoding="utf-8"))
        for r in data["rules"]:
            r["_re"] = compile_rule_pattern(r["pattern"], case_sensitive=(r["scope"] == "heading_case"))
        _RULE_CACHE[key] = data
    return _RULE_CACHE[key]


def load_model(lang: str, rules_dir: Path | None = None) -> dict | None:
    d = Path(rules_dir) if rules_dir else RULES_DIR
    p = d / "model.json"
    if not p.exists():
        return None
    return json.loads(p.read_text(encoding="utf-8")).get(lang)


def _excerpt(text: str, start: int, end: int) -> str:
    a = max(0, start - 30)
    b = min(len(text), end + 30)
    return ("…" if a > 0 else "") + text[a:b].replace("\n", " ") + ("…" if b < len(text) else "")


def run_rules(doc: dict, lang: str, profile: str, n_words: int, rules_dir=None) -> list:
    data = load_rules(lang, rules_dir)
    findings = []
    prose_like = [b for b in doc["blocks"] if b["kind"] in ("paragraph", "item", "heading")]
    table_cells = [{"text": c, "line": t["line"]} for t in doc["tables"] for row in t["rows"] for c in row]
    sentences = [(s, b["line"]) for b in doc["blocks"] if b["kind"] in ("paragraph", "item") for s in split_sentences(b["text"])]
    headings = [b for b in doc["blocks"] if b["kind"] == "heading"]
    for r in data["rules"]:
        if r.get("profile") and r["profile"] != profile:
            continue
        rx, scope = r["_re"], r["scope"]
        hits = []
        if scope == "text":
            for b in prose_like + table_cells:
                for m in rx.finditer(b["text"]):
                    hits.append({"line": b["line"], "match": m.group(0), "excerpt": _excerpt(b["text"], m.start(), m.end())})
        elif scope == "sentence_start":
            for s, line in sentences:
                st = s.lstrip("«\"'( ")
                m = rx.match(st)
                if m:
                    hits.append({"line": line, "match": m.group(0), "excerpt": _excerpt(st, m.start(), m.end())})
        elif scope in ("heading", "heading_case"):
            for h in headings:
                m = rx.search(h["text"])
                if m:
                    hits.append({"line": h["line"], "match": m.group(0), "excerpt": h["text"]})
        elif scope == "raw":
            for i, ln in enumerate(doc["raw_lines"]):
                for m in rx.finditer(ln):
                    hits.append({"line": i + 1, "match": m.group(0), "excerpt": _excerpt(ln, m.start(), m.end())})
        if not hits:
            continue
        allow = r.get("allow_per_1000", 0)
        allowed = math.ceil(allow * max(n_words, 1) / 1000.0) if allow else 0
        excess = max(0, len(hits) - allowed)
        findings.append({
            "id": r["id"], "category": r["category"], "severity": r["severity"],
            "count": len(hits), "allowed": allowed, "excess": excess,
            "points": excess * SEVERITY_WEIGHT[r["severity"]],
            "message": r["message"], "fix": r.get("fix"), "hits": hits,
        })
    findings.sort(key=lambda f: (-f["points"], -f["severity"], f["id"]))
    return findings


# ----------------------------------------------------------------------------- score

FEATURES = ["lexical_density", "sentence_len_cv", "mattr", "transition_rate", "triplets_per_1000",
            "numbers_per_1000", "named_per_1000", "first_person_per_1000", "mean_sentence_len"]

DEFAULT_MODEL = {
    # Hand-set before calibration: positive weight = pushes toward "AI-like".
    "mean": [6.0, 0.45, 0.72, 0.12, 2.0, 8.0, 20.0, 8.0, 20.0],
    "std": [6.0, 0.15, 0.06, 0.10, 2.0, 8.0, 15.0, 10.0, 6.0],
    "coef": [1.2, -0.8, -0.5, 0.5, 0.4, -0.3, -0.3, -0.3, 0.2],
    "intercept": 0.0,
}


def feature_vector(stats: dict, lexical_density: float) -> list:
    v = []
    for f in FEATURES:
        if f == "lexical_density":
            v.append(lexical_density)
        elif f == "sentence_len_cv" and stats.get("sentences", 0) < 5:
            v.append(None)  # meaningless on fewer than 5 sentences
        else:
            v.append(stats.get(f))
    return v


def humanity_score(vec: list, model: dict | None) -> float:
    m = model or DEFAULT_MODEL
    z = m["intercept"]
    for i, x in enumerate(vec):
        if x is None:
            continue
        sd = m["std"][i] or 1.0
        z += m["coef"][i] * (x - m["mean"][i]) / sd
    z = max(-30.0, min(30.0, z))
    p_ai = 1.0 / (1.0 + math.exp(-z))
    return _r1(100.0 * (1.0 - p_ai))


def scan(text: str, lang: str = "auto", profile: str = "neutral", fmt: str = "auto", rules_dir=None) -> dict:
    doc = parse(text, fmt)
    body = " ".join(b["text"] for b in doc["blocks"])
    if lang == "auto":
        lang = detect_lang(body)
    stats = compute_stats(doc, lang)
    findings = run_rules(doc, lang, profile, stats["words"], rules_dir)
    points = sum(f["points"] for f in findings)
    lexical_density = _r4(points * 1000.0 / stats["words"]) if stats["words"] else 0.0
    model = load_model(lang, rules_dir)
    vec = feature_vector(stats, lexical_density)
    score = humanity_score(vec, model)
    warnings = []
    if stats["words"] < 150:
        warnings.append("short_text")
    if stats["sentences"] < 5:
        warnings.append("few_sentences")
    return {
        "lang": lang, "profile": profile, "score": score,
        "verdict": "human-like" if score >= HUMAN_AT else ("mixed" if score >= AI_BELOW else "ai-like"),
        "lexical_points": points, "lexical_density": lexical_density,
        "stats": stats, "findings": findings, "warnings": warnings,
        "model": "calibrated" if model else "default",
    }


# ----------------------------------------------------------------------------- SEO guard

def _norm_kw(s: str) -> str:
    return re.sub(r"\s+", " ", strip_accents(s.lower())).strip()


def _count_kw(text: str, kw: str) -> int:
    if not kw:
        return 0
    t = _norm_kw(text)
    rx = re.compile(r"(?<![a-z0-9])" + re.escape(kw) + r"(?![a-z0-9])")
    return len(rx.findall(t))


def lcs_len(a: list, b: list) -> int:
    if not a or not b:
        return 0
    if len(b) > len(a):
        a, b = b, a
    prev = [0] * (len(b) + 1)
    for x in a:
        cur = [0] * (len(b) + 1)
        for j, y in enumerate(b, 1):
            if x == y:
                cur[j] = prev[j - 1] + 1
            else:
                cur[j] = prev[j] if prev[j] >= cur[j - 1] else cur[j - 1]
        prev = cur
    return prev[-1]


def compare(before: str, after: str, keyword: str | None = None, lang: str = "auto", fmt: str = "auto") -> dict:
    d1, d2 = parse(before, fmt), parse(after, fmt)
    issues = []

    def text_of(d):
        return " ".join(b["text"] for b in d["blocks"])

    def heads(d):
        return [(b["level"], b["text"]) for b in d["blocks"] if b["kind"] == "heading"]
    w1 = [w.lower() for w in words(text_of(d1))]
    w2 = [w.lower() for w in words(text_of(d2))]
    kw = _norm_kw(keyword) if keyword else None
    res = {"keyword": keyword}
    if kw:
        def kwinfo(d):
            h1 = [t for lv, t in heads(d) if lv == 1]
            first100 = " ".join(words(text_of(d))[:100])
            return {
                "count": _count_kw(text_of(d), kw),
                "in_h1": any(_count_kw(t, kw) for t in h1),
                "in_first_100_words": _count_kw(first100, kw) > 0,
                "in_headings": sum(1 for lv, t in heads(d) if lv >= 2 and _count_kw(t, kw)),
            }
        k1, k2 = kwinfo(d1), kwinfo(d2)
        res["keyword_before"], res["keyword_after"] = k1, k2
        if k1["in_h1"] and not k2["in_h1"]:
            issues.append(("fail", "keyword_left_h1"))
        if k1["in_first_100_words"] and not k2["in_first_100_words"]:
            issues.append(("fail", "keyword_left_intro"))
        if k2["count"] < k1["count"] and k2["count"] < max(1, round(k1["count"] * 0.75)):
            issues.append(("warn", "keyword_count_dropped"))
        if k2["in_headings"] < k1["in_headings"]:
            issues.append(("warn", "keyword_fewer_headings"))
    h1, h2 = heads(d1), heads(d2)
    res["headings_before"], res["headings_after"] = len(h1), len(h2)
    if [lv for lv, _ in h1 if lv == 1] != [lv for lv, _ in h2 if lv == 1]:
        issues.append(("fail", "h1_count_changed"))
    if len(h2) < len(h1):
        issues.append(("warn", "headings_removed"))
    u1 = [l["url"] for l in d1["links"]]
    u2 = [l["url"] for l in d2["links"]]
    missing = [u for u in dict.fromkeys(u1) if u1.count(u) > u2.count(u)]
    added = [u for u in dict.fromkeys(u2) if u2.count(u) > u1.count(u)]
    anchors = []
    for l in d1["links"]:
        same = [x for x in d2["links"] if x["url"] == l["url"]]
        if same and l["anchor"] not in [x["anchor"] for x in same]:
            anchors.append({"url": l["url"], "before": l["anchor"], "after": same[0]["anchor"]})
    res["links_missing"], res["links_added"], res["anchors_changed"] = missing, added, anchors
    if missing:
        issues.append(("fail", "links_missing"))
    if added:
        issues.append(("warn", "links_added"))
    if anchors:
        issues.append(("warn", "anchors_changed"))
    n1 = NUMBER_RE.findall(text_of(d1))
    n2 = NUMBER_RE.findall(text_of(d2))
    res["numbers_missing"] = sorted(set(n for n in n1 if n1.count(n) > n2.count(n)))
    if res["numbers_missing"]:
        issues.append(("warn", "numbers_missing"))
    t1 = [len(t["rows"]) for t in d1["tables"]]
    t2 = [len(t["rows"]) for t in d2["tables"]]
    res["tables_before"], res["tables_after"] = t1, t2
    if len(t2) < len(t1) or any(b < a for a, b in zip(t1, t2)):
        issues.append(("fail", "table_lost"))
    res["words_before"], res["words_after"] = len(w1), len(w2)
    delta = (len(w2) - len(w1)) / len(w1) if w1 else 0.0
    res["words_delta"] = _r4(delta)
    if abs(delta) > 0.15:
        issues.append(("warn", "length_changed"))
    lcs = lcs_len(w1, w2)
    res["rewrite_ratio"] = _r4(1 - lcs / len(w1)) if w1 else 0.0
    res["issues"] = [{"level": a, "code": b} for a, b in issues]
    res["status"] = "fail" if any(a == "fail" for a, _ in issues) else ("warn" if issues else "pass")
    return res
