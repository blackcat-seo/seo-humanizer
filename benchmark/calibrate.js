/* calibrate.js - fits the humscan scoring model and measures it.
 * Runs in a browser or Node, on top of humscan.js. Input: corpora of {text, y} where
 * y = 1 for AI-generated, 0 for human. Deterministic (seeded shuffle, plain gradient descent).
 *
 *   const out = calibrate.run({fr: {news: [...], qa: [...]}, en: {...}}, {rules, profile: 'neutral'});
 *
 * See benchmark/README.md for the corpora and the results.
 */
(function (root, factory) {
  if (typeof module === "object" && module.exports) module.exports = factory(require("../js/humscan.js"));
  else root.calibrate = factory(root.humscan);
})(typeof self !== "undefined" ? self : this, function (humscan) {
  "use strict";

  function rng(seed) { // mulberry32
    return function () {
      seed |= 0; seed = seed + 0x6D2B79F5 | 0;
      var t = Math.imul(seed ^ seed >>> 15, 1 | seed);
      t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
      return ((t ^ t >>> 14) >>> 0) / 4294967296;
    };
  }
  function shuffle(a, seed) {
    var r = rng(seed), b = a.slice();
    for (var i = b.length - 1; i > 0; i--) { var j = Math.floor(r() * (i + 1)); var t = b[i]; b[i] = b[j]; b[j] = t; }
    return b;
  }
  function auc(scores, ys) {
    var p = scores.map(function (v, i) { return [v, ys[i]]; }).sort(function (a, b) { return a[0] - b[0]; });
    var rank = new Array(p.length), i = 0;
    while (i < p.length) { var j = i; while (j < p.length && p[j][0] === p[i][0]) j++; var avg = (i + j + 1) / 2; for (var k = i; k < j; k++) rank[k] = avg; i = j; }
    var n1 = 0, n0 = 0, sr = 0;
    p.forEach(function (a, idx) { if (a[1]) { n1++; sr += rank[idx]; } else n0++; });
    return n1 && n0 ? (sr - n1 * (n1 + 1) / 2) / (n1 * n0) : NaN;
  }

  function featurize(items, lang, opts) {
    var rows = [];
    items.forEach(function (d) {
      if (humscan.words(d.text).length < (opts.minWords || 80)) return;
      var r = humscan.scan(d.text, { lang: lang, profile: opts.profile || "neutral", rules: opts.rules, models: {} });
      rows.push({ y: d.y, src: d.src || "", x: humscan.featureVector(r.stats, r.lexical_density), hits: r.findings.map(function (f) { return f.id; }) });
    });
    return rows;
  }

  function fit(rows, opts) {
    opts = opts || {};
    var F = humscan.FEATURES.length, n = rows.length;
    var mean = new Array(F).fill(0), cnt = new Array(F).fill(0), std = new Array(F).fill(0);
    rows.forEach(function (r) { r.x.forEach(function (v, i) { if (v !== null) { mean[i] += v; cnt[i]++; } }); });
    mean = mean.map(function (s, i) { return cnt[i] ? s / cnt[i] : 0; });
    rows.forEach(function (r) { r.x.forEach(function (v, i) { if (v !== null) std[i] += (v - mean[i]) * (v - mean[i]); }); });
    std = std.map(function (s, i) { return cnt[i] > 1 ? Math.sqrt(s / (cnt[i] - 1)) || 1 : 1; });
    var Z = rows.map(function (r) { return r.x.map(function (v, i) { return v === null ? 0 : (v - mean[i]) / std[i]; }); });
    // class-balanced weights
    var n1 = rows.filter(function (r) { return r.y; }).length, n0 = n - n1;
    var w = rows.map(function (r) { return r.y ? n / (2 * n1) : n / (2 * n0); });
    var coef = new Array(F).fill(0), b = 0, lr = opts.lr || 0.2, lambda = opts.l2 === undefined ? 0.01 : opts.l2;
    for (var it = 0; it < (opts.iters || 3000); it++) {
      var g = new Array(F).fill(0), gb = 0;
      for (var k = 0; k < n; k++) {
        var z = b; for (var i = 0; i < F; i++) z += coef[i] * Z[k][i];
        var p = 1 / (1 + Math.exp(-z)), e = (p - rows[k].y) * w[k];
        for (i = 0; i < F; i++) g[i] += e * Z[k][i];
        gb += e;
      }
      for (i = 0; i < F; i++) coef[i] -= lr * (g[i] / n + lambda * coef[i]);
      b -= lr * gb / n;
    }
    var r6 = function (x) { return Math.round(x * 1e6) / 1e6; };
    return { features: humscan.FEATURES.slice(), mean: mean.map(r6), std: std.map(r6), coef: coef.map(r6), intercept: r6(b) };
  }

  function scoreRows(rows, model) {
    return rows.map(function (r) { return humscan.humanityScore(r.x, model); });
  }
  function metrics(rows, model) {
    var s = scoreRows(rows, model), y = rows.map(function (r) { return r.y; });
    var hum = s.filter(function (v, i) { return !y[i]; }), ai = s.filter(function (v, i) { return y[i]; });
    var pct = function (arr, f) { return arr.length ? Math.round(1000 * arr.filter(f).length / arr.length) / 10 : null; };
    var med = function (arr) { var a = arr.slice().sort(function (p, q) { return p - q; }); return a.length ? a[a.length >> 1] : null; };
    return {
      n_ai: ai.length, n_human: hum.length,
      auc: Math.round(1000 * auc(s.map(function (v) { return -v; }), y)) / 1000,
      human_flagged_ai_like: pct(hum, function (v) { return v < 40; }),
      human_below_70: pct(hum, function (v) { return v < 70; }),
      ai_detected_below_70: pct(ai, function (v) { return v < 70; }),
      median_score_ai: med(ai), median_score_human: med(hum)
    };
  }
  function crossval(rows, k, seed, opts) {
    var sh = shuffle(rows, seed), scores = [], ys = [];
    for (var f = 0; f < k; f++) {
      var test = sh.filter(function (r, i) { return i % k === f; }), train = sh.filter(function (r, i) { return i % k !== f; });
      var m = fit(train, opts);
      scoreRows(test, m).forEach(function (s, i) { scores.push(-s); ys.push(test[i].y); });
    }
    return Math.round(1000 * auc(scores, ys)) / 1000;
  }
  function featureAuc(rows) {
    var y = rows.map(function (r) { return r.y; }), out = {};
    humscan.FEATURES.forEach(function (f, i) {
      var pairs = rows.filter(function (r) { return r.x[i] !== null; });
      out[f] = Math.round(1000 * auc(pairs.map(function (r) { return r.x[i]; }), pairs.map(function (r) { return r.y; }))) / 1000;
    });
    return out;
  }
  function ruleRates(rows) {
    var n1 = rows.filter(function (r) { return r.y; }).length, n0 = rows.length - n1, c = {};
    rows.forEach(function (r) { Array.from(new Set(r.hits)).forEach(function (h) { c[h] = c[h] || [0, 0]; c[h][r.y ? 0 : 1]++; }); });
    var out = {};
    Object.keys(c).sort().forEach(function (k) { out[k] = { ai_pct: Math.round(1000 * c[k][0] / n1) / 10, human_pct: Math.round(1000 * c[k][1] / n0) / 10 }; });
    return out;
  }

  function run(corpora, opts) {
    var res = { features: humscan.FEATURES.slice(), langs: {} }, models = {};
    Object.keys(corpora).forEach(function (lang) {
      var L = { corpora: {} }, all = [];
      var feats = {};
      Object.keys(corpora[lang]).forEach(function (name) {
        feats[name] = featurize(corpora[lang][name], lang, opts);
        all = all.concat(feats[name]);
      });
      var model = fit(all, opts);
      models[lang] = model;
      Object.keys(feats).forEach(function (name) {
        var rows = feats[name];
        var others = Object.keys(feats).filter(function (k) { return k !== name; }).reduce(function (a, k) { return a.concat(feats[k]); }, []);
        L.corpora[name] = {
          default_model: metrics(rows, null),
          calibrated_model_in_sample: metrics(rows, model),
          calibrated_model_5fold_auc: crossval(rows, 5, 42, opts),
          trained_on_other_corpora_auc: others.length ? metrics(rows, fit(others, opts)).auc : null,
          feature_auc: featureAuc(rows),
          rule_hit_rates: ruleRates(rows)
        };
      });
      L.model = model;
      res.langs[lang] = L;
    });
    res.models = models;
    return res;
  }

  return { run: run, fit: fit, metrics: metrics, featurize: featurize, auc: auc, crossval: crossval };
});
