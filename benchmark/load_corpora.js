/* load_corpora.js - downloads the calibration corpora in a browser opened on huggingface.co
 * (same origin, so the dataset files can be read without CORS issues).
 * Returns {fr: {news, qa}, en: {news, qa}}, each an array of {text, y, src} (y = 1 for AI).
 *
 *   const corpora = await loadCorpora();
 *
 * Corpora (see benchmark/README.md for licences and caveats):
 *   fr.news  French news, human ("Unchanged") vs AI rewrites ("Rewritten") by Aya-23 and Command R+
 *            https://huggingface.co/datasets/kanwal-mehreen18/Multilingual_Machine_Generated_Text_Detection
 *   fr.qa    HC3 French: native French ChatGPT and BingGPT answers vs native French FAQ answers
 *            https://huggingface.co/datasets/almanach/hc3_french_ood
 *   en.news  RAID news, attack "none": human vs llama-chat and mistral-chat
 *            https://huggingface.co/datasets/liamdugan/raid
 *   en.qa    HC3 English test split (shipped in the same archive as HC3 French)
 */
async function loadCorpora(log) {
  log = log || function () {};
  function parseCSV(s) {
    var rows = [], row = [], f = "", q = false;
    for (var i = 0; i < s.length; i++) {
      var c = s[i];
      if (q) { if (c === '"') { if (s[i + 1] === '"') { f += '"'; i++; } else q = false; } else f += c; }
      else if (c === '"') q = true;
      else if (c === ",") { row.push(f); f = ""; }
      else if (c === "\n") { row.push(f); rows.push(row); row = []; f = ""; }
      else if (c !== "\r") f += c;
    }
    return rows;
  }
  var T = function (v) { return Array.isArray(v) ? v.join("\n\n") : (v == null ? "" : String(v)); };
  var pj = function (s) { return s.trim().split("\n").filter(Boolean).map(function (l) { return JSON.parse(l.replace(/: NaN/g, ": null")); }); };

  // --- HC3 French archive (also holds HC3 English): stream-untar only the files we need
  log("hc3");
  var want = /(test_qa_examples_chatgpt|qa_binggpt|qa_binglikehuman|faq_fr_gouv|faq_fr_random)\.jsonl$|hc3_en\/test_qa_examples\.json$/;
  var res = await fetch("/datasets/almanach/hc3_french_ood/resolve/main/data.tar.gz");
  var rd = res.body.pipeThrough(new DecompressionStream("gzip")).getReader();
  var dec = new TextDecoder(), files = {}, buf = new Uint8Array(0), state = "hdr", cur = null, parts = [], remain = 0, pad = 0;
  function cat(a, b) { var c = new Uint8Array(a.length + b.length); c.set(a); c.set(b, a.length); return c; }
  for (;;) {
    var chunk = await rd.read();
    if (chunk.done) break;
    buf = buf.length ? cat(buf, chunk.value) : chunk.value;
    for (;;) {
      if (state === "hdr") {
        if (buf.length < 512) break;
        var h = buf.subarray(0, 512);
        if (h.every(function (x) { return x === 0; })) { buf = buf.subarray(512); continue; }
        var name = dec.decode(h.subarray(0, 100)).replace(/\0[\s\S]*$/, "");
        var prefix = dec.decode(h.subarray(345, 500)).replace(/\0[\s\S]*$/, "");
        var size = parseInt(dec.decode(h.subarray(124, 136)).replace(/\0[\s\S]*$/, "").trim() || "0", 8);
        buf = buf.subarray(512);
        var full = (prefix ? prefix + "/" : "") + name;
        cur = { name: full, keep: want.test(full) }; parts = []; remain = size; pad = (512 - size % 512) % 512;
        state = size > 0 ? "data" : "hdr";
      } else if (state === "data") {
        if (!buf.length) break;
        var take = Math.min(remain, buf.length);
        if (cur.keep) parts.push(buf.slice(0, take));
        buf = buf.subarray(take); remain -= take;
        if (remain === 0) {
          if (cur.keep) {
            var tot = 0; parts.forEach(function (p) { tot += p.length; });
            var all = new Uint8Array(tot), o = 0; parts.forEach(function (p) { all.set(p, o); o += p.length; });
            files[cur.name.split("/").pop()] = dec.decode(all);
          }
          parts = []; state = pad ? "pad" : "hdr";
        }
      } else { if (buf.length < pad) break; buf = buf.subarray(pad); state = "hdr"; }
    }
  }
  var chat = pj(files["test_qa_examples_chatgpt.jsonl"]), bing = pj(files["qa_binggpt.jsonl"]), blh = pj(files["qa_binglikehuman.jsonl"]);
  var fgouv = pj(files["faq_fr_gouv.jsonl"]), frand = pj(files["faq_fr_random.jsonl"]);
  var enRaw = files["test_qa_examples.json"].trim();
  var en = enRaw[0] === "[" ? JSON.parse(enRaw) : pj(enRaw);
  var frqa = Array.from(new Set(chat.map(function (r) { return T(r.chatgpt_answer); }).filter(Boolean))).map(function (x) { return { text: x, y: 1, src: "chatgpt" }; })
    .concat(bing.map(function (r) { return { text: T(r.answer), y: 1, src: "bing" }; }))
    .concat(frand.map(function (r) { return { text: T(r.answer), y: 0, src: "faq_random" }; }))
    .concat(fgouv.map(function (r) { return { text: T(r.answer), y: 0, src: "faq_gouv" }; }))
    .concat(blh.map(function (r) { return { text: T(r.answer), y: 0, src: "binglike_human" }; }));
  var enqa = en.map(function (r) { return { text: T(r.answer), y: r.is_human ? 0 : 1, src: r.source }; });

  // --- French news: first 60 MB of the CSV hold the labelled Aya-23 and Command R+ rows
  log("fr-news");
  var keep = [];
  var ranges = [[0, 12e6], [12e6, 24e6], [24e6, 36e6], [36e6, 48e6], [48e6, 60e6]];
  for (var k = 0; k < ranges.length; k++) {
    var a = ranges[k][0], b = ranges[k][1];
    var r = await fetch("/datasets/kanwal-mehreen18/Multilingual_Machine_Generated_Text_Detection/resolve/main/FRA-v0-3.csv", { headers: { Range: "bytes=" + a + "-" + (b + 300000) } });
    var t = await r.text();
    if (a > 0) t = t.slice(t.indexOf("\n") + 1);
    parseCSV(t).forEach(function (x) {
      if (x.length === 9 && x[4] === "FRA" && (x[2] === "Rewritten" || x[2] === "Unchanged")) keep.push({ text: x[3], y: x[2] === "Rewritten" ? 1 : 0, src: x[1] });
    });
  }
  var seen = new Set();
  var frnews = keep.filter(function (x) { var key = x.y + x.text.slice(0, 80); if (seen.has(key)) return false; seen.add(key); return true; });

  // --- RAID news, attack "none" (byte range located by sampling the sorted train.csv)
  log("raid");
  var rr = await fetch("/datasets/liamdugan/raid/resolve/main/train.csv", { headers: { Range: "bytes=3116000000-3166000000" } });
  var rt = await rr.text();
  rt = rt.slice(rt.search(/\n[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12},/) + 1);
  var raid = parseCSV(rt).filter(function (x) { return x.length === 11 && /^[0-9a-f]{8}-/.test(x[0]) && x[7] === "news" && x[6] === "none"; });
  function pick(model, n) {
    var out = [], ids = new Set();
    for (var i = 0; i < raid.length && out.length < n; i++) {
      var x = raid[i];
      if (x[3] !== model || ids.has(x[2])) continue;
      ids.add(x[2]); out.push(x);
    }
    return out;
  }
  var ennews = [["human", 0, 1500], ["llama-chat", 1, 450], ["mistral-chat", 1, 450]].reduce(function (acc, s) {
    return acc.concat(pick(s[0], s[2]).map(function (x) { return { text: x[10], y: s[1], src: s[0] }; }));
  }, []);
  log("done");
  return { fr: { news: frnews, qa: frqa }, en: { news: ennews, qa: enqa } };
}
if (typeof module === "object" && module.exports) module.exports = loadCorpora;
