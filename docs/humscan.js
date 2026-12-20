/* humscan.js - JavaScript port of humscan/engine.py (same algorithm, same results).
 * Works in Node (require) and in the browser (window.humscan).
 * Any change must be mirrored in humscan/engine.py; tests/test_parity.py compares both.
 * License: MIT. https://github.com/blackcat-seo/seo-humanizer
 */
(function (root, factory) {
  if (typeof module === "object" && module.exports) module.exports = factory();
  else root.humscan = factory();
})(typeof self !== "undefined" ? self : this, function () {
  "use strict";

  var LETTERS = "A-Za-z0-9_\u00C0-\u00D6\u00D8-\u00F6\u00F8-\u00FF\u0152\u0153";
  var L = "[" + LETTERS + "]";
  var BOUNDARY = "(?:(?<!" + L + ")(?=" + L + ")|(?<=" + L + ")(?!" + L + "))";
  var WORD_SRC = "[" + LETTERS + "]+(?:['-][" + LETTERS + "]+)*";
  var NUMBER_SRC = "(?<![" + LETTERS + "])\\d+(?:[.,]\\d+)?";
  var YEAR_SRC = "(?<!\\d)(?:19|20)\\d\\d(?!\\d)";
  var SEVERITY_WEIGHT = { 1: 1, 2: 2, 3: 4 };
  var AI_BELOW = 30, HUMAN_AT = 50; // see humscan/engine.py

  var TRANSITIONS = {
    fr: ["cependant", "néanmoins", "toutefois", "par ailleurs", "en outre", "de plus", "en effet",
      "ainsi", "par conséquent", "en revanche", "d'autre part", "d'une part", "premièrement",
      "deuxièmement", "troisièmement", "finalement", "enfin", "en conclusion", "pour conclure",
      "en résumé", "en somme", "de surcroît", "également", "aussi", "d'ailleurs", "certes",
      "en fin de compte", "dans ce contexte", "dans cette optique", "à cet égard"],
    en: ["however", "moreover", "furthermore", "nevertheless", "therefore", "consequently",
      "additionally", "indeed", "thus", "hence", "firstly", "secondly", "thirdly", "finally",
      "in conclusion", "to summarize", "in summary", "in addition", "on the other hand",
      "as a result", "ultimately", "overall", "notably", "importantly", "that said"]
  };
  var FIRST_PERSON = {
    fr: ["je", "j'", "nous", "notre", "nos", "moi", "mon", "ma", "mes", "on"],
    en: ["i", "i'm", "i've", "i'd", "we", "we're", "we've", "our", "us", "my", "me"]
  };
  var STOPWORDS = {
    fr: ["le", "la", "les", "des", "et", "est", "une", "dans", "pour", "que", "qui", "pas", "sur", "avec", "vous", "sont", "du", "au"],
    en: ["the", "and", "is", "are", "of", "to", "in", "that", "for", "with", "you", "this", "it", "on", "be", "was", "as"]
  };
  var TRIPLET = {
    fr: "(?:W(?: W){0,2}), (?:W(?: W){0,2}),? (?:et|ou) W",
    en: "(?:W(?: W){0,2}), (?:W(?: W){0,2}),? (?:and|or) W"
  };
  var ABBREV_SRC = "(?<![" + LETTERS + "])(M|Mme|Mlle|MM|Dr|Pr|St|Ste|Mr|Mrs|Ms|vs|cf|p|ex|etc|e\\.g|i\\.e|n°|No|Inc|Ltd|av|J\\.-C)\\.(?=\\s)";
  var SENT_SPLIT = /(?<=[.!?…])\s+(?=[«"'(\[]?\s?[A-Z\u00C0-\u00DE0-9])/;

  function r4(x) { return Math.round(x * 10000) / 10000; }
  function r1(x) { return Math.round(x * 10) / 10; }
  function words(text) { return text.match(new RegExp(WORD_SRC, "g")) || []; }
  function countMatches(src, flags, text) { var m = text.match(new RegExp(src, flags)); return m ? m.length : 0; }

  // --------------------------------------------------------------------------- regex
  function compileRulePattern(pattern, caseSensitive) {
    var out = "", i = 0, inClass = false;
    while (i < pattern.length) {
      var c = pattern[i];
      if (c === "\\" && i + 1 < pattern.length) {
        var n = pattern[i + 1];
        if (n === "b" && !inClass) out += BOUNDARY;
        else if (n === "w") out += inClass ? LETTERS : L;
        else out += c + n;
        i += 2;
        continue;
      }
      if (c === "[" && !inClass) inClass = true;
      else if (c === "]" && inClass) inClass = false;
      out += c;
      i += 1;
    }
    return new RegExp(out, caseSensitive ? "g" : "gi");
  }

  // --------------------------------------------------------------------------- text
  function normalize(text) {
    text = text.replace(/\r\n/g, "\n").replace(/\r/g, "\n");
    text = text.replace(/[\u2019\u2018\u02bc]/g, "'");
    text = text.replace(/[\u00a0\u202f\u2009]/g, " ");
    return text;
  }
  function stripAccents(s) { return s.normalize("NFD").replace(/[\u0300-\u036f]/g, ""); }

  function htmlToMarkdown(html) {
    var h = html;
    h = h.replace(/<(script|style|noscript)[^>]*>[\s\S]*?<\/\1>/gi, " ");
    h = h.replace(/<h([1-6])[^>]*>([\s\S]*?)<\/h\1>/gi, function (m, lv, t) {
      return "\n\n" + "#".repeat(parseInt(lv, 10)) + " " + t.replace(/\s+/g, " ").trim() + "\n\n";
    });
    h = h.replace(/<a\s[^>]*href=["']([^"']*)["'][^>]*>([\s\S]*?)<\/a>/gi, function (m, u, t) { return "[" + t + "](" + u + ")"; });
    h = h.replace(/<li[^>]*>/gi, "\n- ");
    h = h.replace(/<(strong|b)>([\s\S]*?)<\/\1>/gi, "**$2**");
    h = h.replace(/<tr[^>]*>/gi, "\n|");
    h = h.replace(/<\/t[dh]>/gi, " |");
    h = h.replace(/<br\s*\/?>/gi, "\n");
    h = h.replace(/<\/?(p|div|section|article|ul|ol|table|tbody|thead|blockquote|header|footer|main)[^>]*>/gi, "\n\n");
    h = h.replace(/<[^>]+>/g, "");
    var ents = { "&nbsp;": " ", "&amp;": "&", "&lt;": "<", "&gt;": ">", "&quot;": '"', "&#39;": "'", "&rsquo;": "'", "&laquo;": "«", "&raquo;": "»", "&mdash;": "—", "&ndash;": "–", "&hellip;": "…" };
    Object.keys(ents).forEach(function (k) { h = h.split(k).join(ents[k]); });
    h = h.replace(/&#(\d+);/g, function (m, d) { return String.fromCodePoint(parseInt(d, 10)); });
    return h.replace(/\n{3,}/g, "\n\n");
  }

  function blankKeepLines(s) { var n = (s.match(/\n/g) || []).length; return "\n".repeat(n); }

  function cleanInline(s, links) {
    s = s.replace(/!\[[^\]]*\]\([^)]*\)/g, "");
    s = s.replace(/\[([^\]]*)\]\(([^)\s]*)(?:\s+"[^"]*")?\)/g, function (m, a, u) {
      if (links) links.push({ anchor: a.trim(), url: u.trim() });
      return a;
    });
    s = s.replace(/<(https?:\/\/[^>]+)>/g, function (m, u) { if (links) links.push({ anchor: u, url: u }); return ""; });
    s = s.replace(/https?:\/\/\S+/g, "");
    s = s.replace(/`[^`]*`/g, "");
    s = s.replace(/<[^>]+>/g, "");
    s = s.split("**").join("").split("__").join("").split("~~").join("");
    s = s.replace(new RegExp("(?<![" + LETTERS + "])\\*|\\*(?![" + LETTERS + "])", "g"), "");
    s = s.replace(/[ \t]+/g, " ");
    return s.trim();
  }

  function parse(text, fmt) {
    fmt = fmt || "auto";
    text = normalize(text);
    if (fmt === "html" || (fmt === "auto" && /<(p|h[1-6]|div|article)[\s>]/i.test(text))) text = htmlToMarkdown(text);
    if (text.indexOf("---\n") === 0) {
      var end = text.indexOf("\n---\n", 4);
      if (end !== -1) text = blankKeepLines(text.slice(0, end + 5)) + text.slice(end + 5);
    }
    text = text.replace(/<!--[\s\S]*?-->/g, function (m) { return blankKeepLines(m); });
    var lines = text.split("\n"), inFence = false, i;
    for (i = 0; i < lines.length; i++) {
      if (/^\s*(```|~~~)/.test(lines[i])) { inFence = !inFence; lines[i] = ""; }
      else if (inFence) lines[i] = "";
    }
    var rawLines = lines.slice();
    var blocks = [], links = [], tables = [], para = [], paraLine = 0, curTable = null;
    function flush() {
      if (para.length) {
        var t = cleanInline(para.join(" "), links);
        if (t) blocks.push({ kind: "paragraph", text: t, line: paraLine });
        para = [];
      }
    }
    for (var idx = 0; idx < lines.length; idx++) {
      var ln = lines[idx], n = idx + 1, m;
      if (!ln.trim()) { flush(); curTable = null; continue; }
      m = ln.match(/^\s{0,3}(#{1,6})\s+(.+?)\s*#*\s*$/);
      if (m) {
        flush(); curTable = null;
        blocks.push({ kind: "heading", level: m[1].length, text: cleanInline(m[2], links), line: n });
        continue;
      }
      if (/^\s*\|.*\|\s*$/.test(ln)) {
        flush();
        var cells = ln.trim().replace(/^\|+|\|+$/g, "").split("|").map(function (c) { return c.trim(); });
        var nonEmpty = cells.filter(function (c) { return c; });
        if (nonEmpty.every(function (c) { return /^:?-{2,}:?$/.test(c); }) && cells.some(function (c) { return c; })) continue;
        if (curTable === null) { curTable = { line: n, rows: [] }; tables.push(curTable); }
        curTable.rows.push(cells.map(function (c) { return cleanInline(c, links); }));
        continue;
      }
      curTable = null;
      m = ln.match(/^\s{0,6}(?:[-*+]|\d{1,3}[.)])\s+(.+)$/);
      if (m) {
        flush();
        var t = cleanInline(m[1], links);
        if (t) blocks.push({ kind: "item", text: t, line: n });
        continue;
      }
      m = ln.match(/^\s*>\s?(.*)$/);
      if (m) ln = m[1];
      if (!para.length) paraLine = n;
      para.push(ln.trim());
    }
    flush();
    return { blocks: blocks, links: links, tables: tables, raw_lines: rawLines };
  }

  function splitSentences(text) {
    var protectedText = text.replace(new RegExp(ABBREV_SRC, "gi"), function (m, a) { return a + "\u0001"; });
    return protectedText.split(SENT_SPLIT).map(function (p) { return p.split("\u0001").join(".").trim(); }).filter(function (p) { return p; });
  }

  function detectLang(text) {
    var toks = words(text).map(function (w) { return w.toLowerCase(); });
    var fr = 0, en = 0;
    toks.forEach(function (w) { if (STOPWORDS.fr.indexOf(w) >= 0) fr++; if (STOPWORDS.en.indexOf(w) >= 0) en++; });
    return fr >= en ? "fr" : "en";
  }

  // --------------------------------------------------------------------------- stats
  function mean(xs) { if (!xs.length) return 0; var s = 0; xs.forEach(function (x) { s += x; }); return s / xs.length; }
  function sd(xs) {
    if (xs.length < 2) return 0;
    var m = mean(xs), s = 0;
    xs.forEach(function (x) { s += (x - m) * (x - m); });
    return Math.sqrt(s / (xs.length - 1));
  }
  function mattr(tokens, windowSize) {
    if (!tokens.length) return 0;
    if (tokens.length <= windowSize) return new Set(tokens).size / tokens.length;
    var counts = new Map(), i;
    for (i = 0; i < windowSize; i++) counts.set(tokens[i], (counts.get(tokens[i]) || 0) + 1);
    var distinct = counts.size, total = distinct;
    for (i = windowSize; i < tokens.length; i++) {
      var o = tokens[i - windowSize], inn = tokens[i];
      counts.set(o, counts.get(o) - 1);
      if (counts.get(o) === 0) { counts.delete(o); distinct--; }
      if (counts.has(inn)) counts.set(inn, counts.get(inn) + 1);
      else { counts.set(inn, 1); distinct++; }
      total += distinct;
    }
    return total / (tokens.length - windowSize + 1) / windowSize;
  }
  var LETTER_RE = new RegExp("[" + LETTERS + "]");
  function startsWithPhrase(s, phrase) {
    if (s.indexOf(phrase) !== 0) return false;
    var rest = s.slice(phrase.length, phrase.length + 1);
    return rest === "" || !LETTER_RE.test(rest);
  }
  function isUpper(ch) { return ch !== ch.toLowerCase() && ch === ch.toUpperCase(); }

  function computeStats(doc, lang) {
    var prose = doc.blocks.filter(function (b) { return b.kind === "paragraph"; });
    var countable = doc.blocks.filter(function (b) { return b.kind === "paragraph" || b.kind === "item" || b.kind === "heading"; });
    var nWords = 0;
    countable.forEach(function (b) { nWords += words(b.text).length; });
    var sents = [];
    prose.forEach(function (b) { splitSentences(b.text).forEach(function (s) { sents.push(s); }); });
    var lens = sents.map(function (s) { return words(s).length; }).filter(function (x) { return x > 0; });
    var meanLen = mean(lens);
    var cv = meanLen ? sd(lens) / meanLen : 0;
    var toks = [];
    doc.blocks.forEach(function (b) { if (b.kind === "paragraph" || b.kind === "item") words(b.text).forEach(function (w) { toks.push(w.toLowerCase()); }); });
    var windowSize = toks.length < 200 ? 50 : 100;
    var trans = TRANSITIONS[lang], starts = 0, openerRepeat = 0, prevFirst = null;
    sents.forEach(function (s) {
      var sl = s.toLowerCase().replace(/^[«"'( ]+/, "");
      if (trans.some(function (t) { return startsWithPhrase(sl, t); })) starts++;
      var fw = words(sl);
      var first = fw.length ? fw[0] : null;
      if (first !== null && first === prevFirst) openerRepeat++;
      prevFirst = first;
    });
    var paraLens = prose.map(function (b) { return words(b.text).length; }).filter(function (x) { return x > 0; });
    var paraCv = (paraLens.length >= 3 && mean(paraLens)) ? sd(paraLens) / mean(paraLens) : null;
    var w = "[" + LETTERS + "'-]+";
    var tripSrc = TRIPLET[lang].split("W").join(w);
    var body = doc.blocks.filter(function (b) { return b.kind === "paragraph" || b.kind === "item"; }).map(function (b) { return b.text; }).join(" \n ");
    var triplets = countMatches(tripSrc, "gi", body);
    var numbers = countMatches(NUMBER_SRC, "g", body);
    var years = countMatches(YEAR_SRC, "g", body);
    var fp = FIRST_PERSON[lang], firstPerson = 0;
    toks.forEach(function (t) { if (fp.indexOf(t) >= 0) firstPerson++; });
    var named = 0;
    sents.forEach(function (s) {
      var ws = words(s);
      for (var k = 1; k < ws.length; k++) {
        var tok = ws[k];
        if (isUpper(tok[0]) && !(lang === "en" && ["I", "I'm", "I've", "I'd"].indexOf(tok) >= 0)) named++;
      }
    });
    var headings = doc.blocks.filter(function (b) { return b.kind === "heading"; });
    var hq = headings.filter(function (h) { return h.text.replace(/\s+$/, "").slice(-1) === "?"; }).length;
    var firstWords = {};
    headings.forEach(function (h) { var hw = words(h.text.toLowerCase()); if (hw.length) firstWords[hw[0]] = (firstWords[hw[0]] || 0) + 1; });
    var fwVals = Object.keys(firstWords).map(function (k) { return firstWords[k]; });
    var perK = nWords ? 1000 / nWords : 0;
    return {
      words: nWords,
      sentences: lens.length,
      paragraphs: paraLens.length,
      mean_sentence_len: r4(meanLen),
      sentence_len_cv: r4(cv),
      mattr: r4(mattr(toks, windowSize)),
      transition_rate: sents.length ? r4(starts / sents.length) : 0,
      opener_repeat_rate: sents.length ? r4(openerRepeat / sents.length) : 0,
      paragraph_len_cv: paraCv === null ? null : r4(paraCv),
      triplets_per_1000: r4(triplets * perK),
      numbers_per_1000: r4(numbers * perK),
      years: years,
      first_person_per_1000: r4(firstPerson * perK),
      named_per_1000: r4(named * perK),
      links: doc.links.length,
      tables: doc.tables.length,
      headings: headings.length,
      heading_question_share: headings.length ? r4(hq / headings.length) : 0,
      heading_same_first_word: (headings.length && fwVals.length) ? r4(Math.max.apply(null, fwVals) / headings.length) : 0
    };
  }

  // --------------------------------------------------------------------------- rules
  var compiled = new WeakMap();
  function prepared(ruleset) {
    if (!compiled.has(ruleset)) {
      compiled.set(ruleset, ruleset.rules.map(function (r) {
        return Object.assign({}, r, { _re: compileRulePattern(r.pattern, r.scope === "heading_case") });
      }));
    }
    return compiled.get(ruleset);
  }
  function excerpt(text, start, end) {
    var a = Math.max(0, start - 30), b = Math.min(text.length, end + 30);
    return (a > 0 ? "…" : "") + text.slice(a, b).replace(/\n/g, " ") + (b < text.length ? "…" : "");
  }
  function allMatches(rx, text) {
    rx.lastIndex = 0;
    var out = [], m;
    while ((m = rx.exec(text)) !== null) {
      out.push({ index: m.index, text: m[0] });
      if (m[0] === "") rx.lastIndex++;
    }
    return out;
  }

  function runRules(doc, ruleset, profile, nWords) {
    var rules = prepared(ruleset), findings = [];
    var proseLike = doc.blocks.filter(function (b) { return b.kind === "paragraph" || b.kind === "item" || b.kind === "heading"; });
    var cells = [];
    doc.tables.forEach(function (t) { t.rows.forEach(function (row) { row.forEach(function (c) { cells.push({ text: c, line: t.line }); }); }); });
    var sentences = [];
    doc.blocks.forEach(function (b) { if (b.kind === "paragraph" || b.kind === "item") splitSentences(b.text).forEach(function (s) { sentences.push([s, b.line]); }); });
    var headings = doc.blocks.filter(function (b) { return b.kind === "heading"; });
    rules.forEach(function (r) {
      if (r.profile && r.profile !== profile) return;
      var rx = r._re, scope = r.scope, hits = [];
      if (scope === "text") {
        proseLike.concat(cells).forEach(function (b) {
          allMatches(rx, b.text).forEach(function (m) { hits.push({ line: b.line, match: m.text, excerpt: excerpt(b.text, m.index, m.index + m.text.length) }); });
        });
      } else if (scope === "sentence_start") {
        sentences.forEach(function (pair) {
          var st = pair[0].replace(/^[«"'( ]+/, "");
          rx.lastIndex = 0;
          var m = rx.exec(st);
          if (m && m.index === 0) hits.push({ line: pair[1], match: m[0], excerpt: excerpt(st, 0, m[0].length) });
        });
      } else if (scope === "heading" || scope === "heading_case") {
        headings.forEach(function (h) {
          rx.lastIndex = 0;
          var m = rx.exec(h.text);
          if (m) hits.push({ line: h.line, match: m[0], excerpt: h.text });
        });
      } else if (scope === "raw") {
        doc.raw_lines.forEach(function (ln, i) {
          allMatches(rx, ln).forEach(function (m) { hits.push({ line: i + 1, match: m.text, excerpt: excerpt(ln, m.index, m.index + m.text.length) }); });
        });
      }
      if (!hits.length) return;
      var allow = r.allow_per_1000 || 0;
      var allowed = allow ? Math.ceil(allow * Math.max(nWords, 1) / 1000) : 0;
      var excess = Math.max(0, hits.length - allowed);
      findings.push({
        id: r.id, category: r.category, severity: r.severity, count: hits.length, allowed: allowed, excess: excess,
        points: excess * SEVERITY_WEIGHT[r.severity], message: r.message, fix: r.fix || null, hits: hits
      });
    });
    findings.sort(function (a, b) {
      if (a.points !== b.points) return b.points - a.points;
      if (a.severity !== b.severity) return b.severity - a.severity;
      return a.id < b.id ? -1 : a.id > b.id ? 1 : 0;
    });
    return findings;
  }

  // --------------------------------------------------------------------------- score
  var FEATURES = ["lexical_density", "sentence_len_cv", "mattr", "transition_rate", "triplets_per_1000",
    "numbers_per_1000", "named_per_1000", "first_person_per_1000", "mean_sentence_len"];
  var DEFAULT_MODEL = {
    mean: [6.0, 0.45, 0.72, 0.12, 2.0, 8.0, 20.0, 8.0, 20.0],
    std: [6.0, 0.15, 0.06, 0.10, 2.0, 8.0, 15.0, 10.0, 6.0],
    coef: [1.2, -0.8, -0.5, 0.5, 0.4, -0.3, -0.3, -0.3, 0.2],
    intercept: 0.0
  };
  function featureVector(stats, lexicalDensity) {
    return FEATURES.map(function (f) {
      if (f === "lexical_density") return lexicalDensity;
      if (f === "sentence_len_cv" && (stats.sentences || 0) < 5) return null; // meaningless on fewer than 5 sentences
      return stats[f] === undefined ? null : stats[f];
    });
  }
  function humanityScore(vec, model) {
    var m = model || DEFAULT_MODEL, z = m.intercept;
    vec.forEach(function (x, i) {
      if (x === null) return;
      var s = m.std[i] || 1;
      z += m.coef[i] * (x - m.mean[i]) / s;
    });
    z = Math.max(-30, Math.min(30, z));
    var pAi = 1 / (1 + Math.exp(-z));
    return r1(100 * (1 - pAi));
  }

  var NODE_RULES = null;
  function nodeLoad(lang, what) {
    if (typeof require !== "function") return null;
    try {
      var fs = require("fs"), path = require("path");
      var p = path.join(__dirname, "..", "humscan", "rules", what === "model" ? "model.json" : lang + ".json");
      if (!fs.existsSync(p)) return null;
      var data = JSON.parse(fs.readFileSync(p, "utf8"));
      return what === "model" ? (data[lang] || null) : data;
    } catch (e) { return null; }
  }

  function scan(text, opts) {
    opts = opts || {};
    var lang = opts.lang || "auto", profile = opts.profile || "neutral", fmt = opts.format || "auto";
    var doc = parse(text, fmt);
    var body = doc.blocks.map(function (b) { return b.text; }).join(" ");
    if (lang === "auto") lang = detectLang(body);
    var ruleset = (opts.rules && opts.rules[lang]) || nodeLoad(lang, "rules");
    if (!ruleset) throw new Error("no rules for " + lang);
    var model = opts.models ? (opts.models[lang] || null) : nodeLoad(lang, "model");
    var stats = computeStats(doc, lang);
    var findings = runRules(doc, ruleset, profile, stats.words);
    var points = 0;
    findings.forEach(function (f) { points += f.points; });
    var lexicalDensity = stats.words ? r4(points * 1000 / stats.words) : 0;
    var score = humanityScore(featureVector(stats, lexicalDensity), model);
    var warnings = [];
    if (stats.words < 150) warnings.push("short_text");
    if (stats.sentences < 5) warnings.push("few_sentences");
    return {
      lang: lang, profile: profile, score: score,
      verdict: score >= HUMAN_AT ? "human-like" : (score >= AI_BELOW ? "mixed" : "ai-like"),
      lexical_points: points, lexical_density: lexicalDensity,
      stats: stats, findings: findings, warnings: warnings, model: model ? "calibrated" : "default"
    };
  }

  // --------------------------------------------------------------------------- SEO guard
  function normKw(s) { return stripAccents(s.toLowerCase()).replace(/\s+/g, " ").trim(); }
  function escapeRe(s) { return s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"); }
  function countKw(text, kw) {
    if (!kw) return 0;
    return countMatches("(?<![a-z0-9])" + escapeRe(kw) + "(?![a-z0-9])", "g", normKw(text));
  }
  function lcsLen(a, b) {
    if (!a.length || !b.length) return 0;
    if (b.length > a.length) { var t = a; a = b; b = t; }
    var prev = new Array(b.length + 1).fill(0);
    for (var i = 0; i < a.length; i++) {
      var cur = new Array(b.length + 1).fill(0);
      for (var j = 1; j <= b.length; j++) {
        if (a[i] === b[j - 1]) cur[j] = prev[j - 1] + 1;
        else cur[j] = prev[j] >= cur[j - 1] ? prev[j] : cur[j - 1];
      }
      prev = cur;
    }
    return prev[b.length];
  }
  function countIn(arr, x) { var c = 0; arr.forEach(function (y) { if (y === x) c++; }); return c; }
  function uniq(arr) { return Array.from(new Set(arr)); }

  function compare(before, after, opts) {
    opts = opts || {};
    var keyword = opts.keyword || null, fmt = opts.format || "auto";
    var d1 = parse(before, fmt), d2 = parse(after, fmt), issues = [];
    function textOf(d) { return d.blocks.map(function (b) { return b.text; }).join(" "); }
    function heads(d) { return d.blocks.filter(function (b) { return b.kind === "heading"; }).map(function (b) { return [b.level, b.text]; }); }
    var w1 = words(textOf(d1)).map(function (w) { return w.toLowerCase(); });
    var w2 = words(textOf(d2)).map(function (w) { return w.toLowerCase(); });
    var kw = keyword ? normKw(keyword) : null;
    var res = { keyword: keyword };
    if (kw) {
      var kwinfo = function (d) {
        var h1 = heads(d).filter(function (h) { return h[0] === 1; }).map(function (h) { return h[1]; });
        var first100 = words(textOf(d)).slice(0, 100).join(" ");
        return {
          count: countKw(textOf(d), kw),
          in_h1: h1.some(function (t) { return countKw(t, kw) > 0; }),
          in_first_100_words: countKw(first100, kw) > 0,
          in_headings: heads(d).filter(function (h) { return h[0] >= 2 && countKw(h[1], kw) > 0; }).length
        };
      };
      var k1 = kwinfo(d1), k2 = kwinfo(d2);
      res.keyword_before = k1; res.keyword_after = k2;
      if (k1.in_h1 && !k2.in_h1) issues.push(["fail", "keyword_left_h1"]);
      if (k1.in_first_100_words && !k2.in_first_100_words) issues.push(["fail", "keyword_left_intro"]);
      if (k2.count < k1.count && k2.count < Math.max(1, pyRound(k1.count * 0.75))) issues.push(["warn", "keyword_count_dropped"]);
      if (k2.in_headings < k1.in_headings) issues.push(["warn", "keyword_fewer_headings"]);
    }
    var h1 = heads(d1), h2 = heads(d2);
    res.headings_before = h1.length; res.headings_after = h2.length;
    var lv1 = h1.filter(function (h) { return h[0] === 1; }).length, lv2 = h2.filter(function (h) { return h[0] === 1; }).length;
    if (lv1 !== lv2) issues.push(["fail", "h1_count_changed"]);
    if (h2.length < h1.length) issues.push(["warn", "headings_removed"]);
    var u1 = d1.links.map(function (l) { return l.url; }), u2 = d2.links.map(function (l) { return l.url; });
    var missing = uniq(u1).filter(function (u) { return countIn(u1, u) > countIn(u2, u); });
    var added = uniq(u2).filter(function (u) { return countIn(u2, u) > countIn(u1, u); });
    var anchors = [];
    d1.links.forEach(function (l) {
      var same = d2.links.filter(function (x) { return x.url === l.url; });
      if (same.length && same.map(function (x) { return x.anchor; }).indexOf(l.anchor) < 0) anchors.push({ url: l.url, before: l.anchor, after: same[0].anchor });
    });
    res.links_missing = missing; res.links_added = added; res.anchors_changed = anchors;
    if (missing.length) issues.push(["fail", "links_missing"]);
    if (added.length) issues.push(["warn", "links_added"]);
    if (anchors.length) issues.push(["warn", "anchors_changed"]);
    var n1 = textOf(d1).match(new RegExp(NUMBER_SRC, "g")) || [], n2 = textOf(d2).match(new RegExp(NUMBER_SRC, "g")) || [];
    res.numbers_missing = uniq(n1.filter(function (n) { return countIn(n1, n) > countIn(n2, n); })).sort();
    if (res.numbers_missing.length) issues.push(["warn", "numbers_missing"]);
    var t1 = d1.tables.map(function (t) { return t.rows.length; }), t2 = d2.tables.map(function (t) { return t.rows.length; });
    res.tables_before = t1; res.tables_after = t2;
    var lost = t2.length < t1.length;
    for (var i = 0; i < Math.min(t1.length, t2.length); i++) if (t2[i] < t1[i]) lost = true;
    if (lost) issues.push(["fail", "table_lost"]);
    res.words_before = w1.length; res.words_after = w2.length;
    var delta = w1.length ? (w2.length - w1.length) / w1.length : 0;
    res.words_delta = r4(delta);
    if (Math.abs(delta) > 0.15) issues.push(["warn", "length_changed"]);
    res.rewrite_ratio = w1.length ? r4(1 - lcsLen(w1, w2) / w1.length) : 0;
    res.issues = issues.map(function (x) { return { level: x[0], code: x[1] }; });
    res.status = issues.some(function (x) { return x[0] === "fail"; }) ? "fail" : (issues.length ? "warn" : "pass");
    return res;
  }
  // Python round(): half to even
  function pyRound(x) {
    var f = Math.floor(x), d = x - f;
    if (d > 0.5) return f + 1;
    if (d < 0.5) return f;
    return f % 2 === 0 ? f : f + 1;
  }

  return {
    version: "0.1.0",
    scan: scan, compare: compare, parse: parse, splitSentences: splitSentences, words: words,
    computeStats: computeStats, detectLang: detectLang, compileRulePattern: compileRulePattern,
    FEATURES: FEATURES, DEFAULT_MODEL: DEFAULT_MODEL, featureVector: featureVector, humanityScore: humanityScore
  };
});
