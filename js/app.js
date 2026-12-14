// Focal — browser UI.
//
// Everything that needs a rule lives in js/engine.js (pure, DOM-free and
// unit-tested under Node). This module owns the DOM, the URL state, the
// on-demand ABAIR audio fetch and the PWA install/service-worker glue.

import { pronounce, listRules } from "./engine.js";

var DIALECT_FALLBACK = {
  connacht: "Stress on the first syllable. ao is /iː/; word-final -adh is a light /ə/.",
  munster: "Long vowels pull stress rightwards. ao is /eː/; broad bh/mh is /vˠ/.",
  ulster: "First-syllable stress. Short vowels stay short before ll/nn; word-final -adh is /uː/."
};
var CATEGORY_CLASS = {
  "Vowels": "vowel",
  "Consonants": "consonant",
  "Lenition & eclipsis": "lenition",
  "Stress & rhythm": "stress"
};
var STRESS_LABELS = {
  "stress-first": "First syllable",
  "stress-munster": "Long vowel pulls stress right",
  "stress-late": "Second syllable (learned exception)"
};
var DEFAULT_EXAMPLES = ["Gaeilge", "cailín", "leabhar", "fuinneog", "samhradh", "bhfuil", "aghaidh", "an-mhaith"];
var AUDIO_CACHE_MAX = 48;

var state = {
  dialect: "connacht",
  word: "Gaeilge",
  data: null,
  rules: [],
  categories: [],
  rulesById: {},
  dialects: {},
  view: "lookup",
  libCategory: "All",
  libQuery: "",
  audio: { controller: null, objectUrl: null, playing: false, busy: false }
};

var audioCache = new Map();        // "word|dialect" → WAV Blob, memory only
var deferredInstallPrompt = null;
var toastTimer = null;

function $(id) { return document.getElementById(id); }

var refs = {
  wordInput: $("word-input"),
  searchForm: $("search-form"),
  submitBtn: $("submit-btn"),
  dialectGroup: $("dialect-group"),
  dialectBlurb: $("dialect-blurb"),
  errorBox: $("error-box"),
  liveStatus: $("live-status"),
  result: $("result"),
  resultDialect: $("result-dialect"),
  resultWord: $("result-word"),
  playBtn: $("play-btn"),
  playIcon: $("play-icon"),
  playLabel: $("play-label"),
  audioMeta: $("audio-meta"),
  ipaOutput: $("ipa-output"),
  copyIpa: $("copy-ipa"),
  orthSyllables: $("orth-syllables"),
  ipaSyllables: $("ipa-syllables"),
  stressNote: $("stress-note"),
  soundMap: $("sound-map"),
  resultRules: $("result-rules"),
  rulesCount: $("rules-count"),
  comparisonList: $("comparison-list"),
  disclaimer: $("disclaimer"),
  relatedExamples: $("related-examples"),
  viewLookup: $("view-lookup"),
  viewRules: $("view-rules"),
  tabLookup: $("tab-lookup"),
  tabRules: $("tab-rules"),
  brandHome: $("brand-home"),
  ruleSearch: $("rule-search"),
  categoryChips: $("category-chips"),
  ruleCount: $("rule-count"),
  rulesLibrary: $("rules-library"),
  audioPlayer: $("audio-player"),
  toast: $("toast"),
  installBtn: $("install-btn"),
  appVersion: $("app-version")
};

/* ------------------------------------------------------------ helpers */
function el(tag, attrs) {
  var node = document.createElement(tag);
  if (attrs) {
    Object.keys(attrs).forEach(function (key) {
      var value = attrs[key];
      if (value === null || value === undefined || value === false) return;
      if (key === "class") node.className = value;
      else if (key === "text") node.textContent = value;
      else if (key === "dataset") Object.keys(value).forEach(function (dk) { node.dataset[dk] = value[dk]; });
      else node.setAttribute(key, value === true ? "" : value);
    });
  }
  for (var i = 2; i < arguments.length; i++) {
    var child = arguments[i];
    if (child === null || child === undefined || child === false) continue;
    if (Array.isArray(child)) {
      child.forEach(function (c) {
        if (c === null || c === undefined || c === false) return;
        node.append(c.nodeType ? c : document.createTextNode(String(c)));
      });
    } else {
      node.append(child.nodeType ? child : document.createTextNode(String(child)));
    }
  }
  return node;
}

function titleCase(s) {
  return s ? s.charAt(0).toUpperCase() + s.slice(1) : s;
}

function showToast(message, isError) {
  refs.toast.textContent = message;
  refs.toast.classList.toggle("is-error", !!isError);
  refs.toast.classList.add("is-show");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(function () { refs.toast.classList.remove("is-show"); }, isError ? 4200 : 2400);
}

function prefersReducedMotion() {
  return window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
}

/* ------------------------------------------------------------ dialect */
function setDialect(dialect, opts) {
  if (!dialect) return;
  state.dialect = dialect;
  applyDialectUI();
  if (opts && opts.relookup && state.data) {
    lookup(state.data.word, dialect, { scroll: false, updateUrl: true });
  }
}

function applyDialectUI() {
  refs.dialectGroup.querySelectorAll("[data-dialect]").forEach(function (btn) {
    var active = btn.dataset.dialect === state.dialect;
    btn.classList.toggle("is-active", active);
    btn.setAttribute("aria-checked", active ? "true" : "false");
  });
  var info = state.dialects[state.dialect];
  refs.dialectBlurb.textContent = (info && info.blurb) || DIALECT_FALLBACK[state.dialect] || "";
}

/* ------------------------------------------------------------ views & URL */
function buildUrl() {
  var params = new URLSearchParams();
  var word = state.data ? state.data.word : state.word;
  if (word) {
    params.set("word", word);
    params.set("dialect", state.dialect);
  }
  var qs = params.toString();
  return location.pathname + (qs ? "?" + qs : "") + (state.view === "rules" ? "#rules" : "");
}

function updateUrl() {
  try { history.replaceState(null, "", buildUrl()); } catch (e) { /* file:// or sandboxed */ }
}

function switchView(view, update) {
  state.view = view;
  refs.viewLookup.hidden = view !== "lookup";
  refs.viewRules.hidden = view !== "rules";
  refs.tabLookup.classList.toggle("is-active", view === "lookup");
  refs.tabRules.classList.toggle("is-active", view === "rules");
  refs.tabLookup.setAttribute("aria-selected", view === "lookup" ? "true" : "false");
  refs.tabRules.setAttribute("aria-selected", view === "rules" ? "true" : "false");
  if (update !== false) {
    updateUrl();
    window.scrollTo({ top: 0, behavior: prefersReducedMotion() ? "auto" : "smooth" });
  }
}

/* ------------------------------------------------------------ lookup */
function showError(message) {
  refs.errorBox.textContent = message;
  refs.errorBox.hidden = false;
}

function clearError() {
  refs.errorBox.hidden = true;
  refs.errorBox.textContent = "";
}

function lookup(word, dialect, opts) {
  opts = opts || {};
  var query = String(word || "").trim();
  if (!query) {
    showError("Type an Irish word to hear how it is said — for example “Gaeilge” or “cailín”.");
    refs.result.hidden = true;
    refs.wordInput.focus();
    return;
  }
  clearError();
  var data;
  try {
    data = pronounce(query, dialect);
  } catch (err) {
    state.data = null;
    refs.result.hidden = true;
    refs.liveStatus.textContent = "";
    showError((err && err.message) || "Could not pronounce that word.");
    return;
  }
  state.word = data.word;
  state.dialect = data.dialect;
  state.data = data;
  stopAudio();
  applyDialectUI();
  renderResult(data);
  if (opts.updateUrl !== false) updateUrl();
  if (opts.scroll) {
    setTimeout(function () {
      var rect = refs.result.getBoundingClientRect();
      if (rect.top < 60 || rect.top > window.innerHeight * 0.72) {
        refs.result.scrollIntoView({ behavior: prefersReducedMotion() ? "auto" : "smooth", block: "start" });
      }
    }, 40);
  }
}

function categoryClassForRule(ruleId) {
  var rule = state.rulesById[ruleId];
  return CATEGORY_CLASS[rule && rule.category] || "consonant";
}

function categoryClassForCategory(category) {
  return CATEGORY_CLASS[category] || "consonant";
}

function renderResult(data) {
  refs.resultDialect.textContent = data.dialect_label + " · " + data.dialect_ga;
  refs.resultWord.textContent = data.display_word;
  refs.ipaOutput.textContent = data.ipa;

  /* syllables */
  refs.orthSyllables.textContent = titleCase(data.orth_display || data.orth_syllables.join(" · "));
  refs.ipaSyllables.textContent = data.syllables.join(" · ");

  var stressId = data.applied_rules.filter(function (r) { return r.indexOf("stress-") === 0; })[0];
  var stressText = STRESS_LABELS[stressId] || "First syllable";
  if (data.applied_rules.indexOf("compound-stress") !== -1) stressText = "Final element of the compound";
  refs.stressNote.textContent = stressText;

  /* audio */
  refs.audioMeta.textContent = data.audio.speaker + " · " + data.audio.region + " · ABAIR";

  /* sound map */
  refs.soundMap.replaceChildren();
  data.tokens.forEach(function (tok) {
    var cls = "sound-token " + (tok.silent ? "is-silent" : "cat-" + categoryClassForRule(tok.rule));
    var button = el("button", {
      type: "button",
      class: cls,
      title: tok.silent ? "Silent in this position" : "Show the rule for “" + tok.text + "”",
      "aria-label": "“" + tok.text + "” sounds " + (tok.silent ? "silent" : tok.ipa),
      dataset: { rules: tok.rules.join(" "), primary: tok.rule }
    },
      el("span", { class: "tok-text", text: tok.text }),
      el("span", { class: "tok-ipa", text: tok.silent ? "silent" : tok.ipa })
    );
    refs.soundMap.append(button);
  });

  /* rule cards */
  refs.resultRules.replaceChildren();
  data.rules.forEach(function (rule) {
    var card = el("article", {
      class: "applied-rule cat-" + categoryClassForCategory(rule.category),
      dataset: { ruleId: rule.id }
    });
    var head = el("div", { class: "rule-head" },
      el("span", { class: "cat-pill", text: rule.category }),
      el("h4", { text: rule.title })
    );
    card.append(head, el("p", { text: rule.summary }));

    if (rule.chunks && rule.chunks.length) {
      var row = el("div", { class: "chunk-row" });
      rule.chunks.forEach(function (chunk) {
        row.append(el("span", { class: "chunk" + (chunk.silent ? " is-silent" : "") },
          el("span", { class: "chunk-source", text: chunk.text }),
          el("span", { class: "chunk-arrow", "aria-hidden": "true", text: "→" }),
          el("span", { class: "chunk-ipa", text: chunk.silent ? "silent" : chunk.ipa })
        ));
      });
      card.append(row);
    }

    if (rule.examples && rule.examples.length) {
      var exRow = el("div", { class: "rule-examples" }, el("span", { class: "mini-label", text: "Examples" }));
      rule.examples.forEach(function (example) {
        var btn = el("button", { type: "button", class: "example-chip", text: example, title: "Pronounce “" + example + "”" });
        btn.addEventListener("click", function () { pronounceExample(example); });
        exRow.append(btn);
      });
      card.append(exRow);
    }

    var link = el("button", { type: "button", class: "rule-link", text: "Open in rules library →" });
    link.addEventListener("click", function () { openRuleInLibrary(rule.id); });
    card.append(link);
    refs.resultRules.append(card);
  });
  var n = data.rules.length;
  refs.rulesCount.textContent = n + (n === 1 ? " rule applied" : " rules applied");

  /* comparison */
  refs.comparisonList.replaceChildren();
  data.comparison.forEach(function (item) {
    var btn = el("button", {
      type: "button",
      class: "compare-item" + (item.current ? " is-active" : ""),
      "aria-pressed": item.current ? "true" : "false",
      title: "Switch to " + item.label
    },
      el("span", { class: "compare-name" },
        el("strong", { text: item.label }),
        el("small", { text: item.ga })
      ),
      el("span", { class: "compare-ipa", text: item.ipa })
    );
    btn.addEventListener("click", function () {
      if (item.current) return;
      setDialect(item.key, { relookup: true });
    });
    refs.comparisonList.append(btn);
  });

  refs.disclaimer.textContent = data.disclaimer;

  /* related examples */
  var seen = {};
  seen[data.word] = true;
  var related = [];
  data.rules.forEach(function (rule) {
    (rule.examples || []).forEach(function (w) {
      var key = w.toLowerCase();
      if (seen[key] || related.length >= 10) return;
      seen[key] = true;
      related.push(w);
    });
  });
  if (!related.length) related = DEFAULT_EXAMPLES.slice();
  refs.relatedExamples.replaceChildren();
  related.forEach(function (w) {
    var btn = el("button", { type: "button", class: "example-chip", text: w, title: "Pronounce “" + w + "”" });
    btn.addEventListener("click", function () { pronounceExample(w); });
    refs.relatedExamples.append(btn);
  });

  refs.result.hidden = false;
  refs.liveStatus.textContent = data.display_word + " in " + data.dialect_label + ": "
    + data.ipa + ". " + n + (n === 1 ? " rule applied." : " rules applied.");
}

function pronounceExample(word) {
  refs.wordInput.value = word;
  switchView("lookup", false);
  lookup(word, state.dialect, { scroll: true, updateUrl: true });
}

/* ------------------------------------------------------------ highlighting */
function highlightRule(ruleId, on) {
  if (!ruleId) return;
  refs.resultRules.querySelectorAll(".applied-rule").forEach(function (card) {
    card.classList.toggle("is-highlight", on && card.dataset.ruleId === ruleId);
  });
  refs.soundMap.querySelectorAll(".sound-token").forEach(function (tok) {
    var rules = (tok.dataset.rules || "").split(" ");
    tok.classList.toggle("is-highlight", on && rules.indexOf(ruleId) !== -1);
  });
}

/* ------------------------------------------------------------ audio */
function resetAudioUI() {
  state.audio.busy = false;
  state.audio.playing = false;
  refs.playBtn.disabled = false;
  refs.playBtn.classList.remove("is-playing");
  refs.playIcon.textContent = "▶";
  refs.playLabel.textContent = "Play pronunciation";
}

function stopAudio() {
  if (state.audio.controller) {
    try { state.audio.controller.abort(); } catch (e) { /* ignore */ }
    state.audio.controller = null;
  }
  try { refs.audioPlayer.pause(); } catch (e) { /* ignore */ }
  refs.audioPlayer.removeAttribute("src");
  try { refs.audioPlayer.load(); } catch (e) { /* ignore */ }
  if (state.audio.objectUrl) {
    URL.revokeObjectURL(state.audio.objectUrl);
    state.audio.objectUrl = null;
  }
  resetAudioUI();
}

function wavFromBase64(b64) {
  var binary = atob(b64 || "");
  var bytes = new Uint8Array(binary.length);
  for (var i = 0; i < binary.length; i++) bytes[i] = binary.charCodeAt(i);
  if (bytes.length < 44 || bytes[0] !== 0x52 || bytes[1] !== 0x49 || bytes[2] !== 0x46 || bytes[3] !== 0x46) {
    throw new Error("ABAIR returned an unexpected audio format.");
  }
  return new Blob([bytes], { type: "audio/wav" });
}

function cacheAudio(key, blob) {
  audioCache.set(key, blob);
  while (audioCache.size > AUDIO_CACHE_MAX) {
    var oldest = audioCache.keys().next().value;
    audioCache.delete(oldest);
  }
}

function playBlob(blob) {
  if (state.audio.objectUrl) URL.revokeObjectURL(state.audio.objectUrl);
  state.audio.objectUrl = URL.createObjectURL(blob);
  refs.audioPlayer.src = state.audio.objectUrl;
  refs.playBtn.disabled = false;
  var played = refs.audioPlayer.play();
  if (played && played.catch) {
    played.catch(function () {
      resetAudioUI();
      showToast("Playback failed. Please try again.", true);
    });
  }
}

function toggleAudio() {
  if (!state.data) return;
  if (state.audio.playing) {
    stopAudio();
    return;
  }
  if (state.audio.busy) return;
  var data = state.data;
  var cacheKey = data.word + "|" + data.dialect;
  var cached = audioCache.get(cacheKey);
  if (cached) {
    playBlob(cached);
    return;
  }
  if (navigator.onLine === false) {
    showToast("You are offline — audio needs a connection. Pronunciation and rules still work.", true);
    return;
  }
  var controller = new AbortController();
  state.audio.controller = controller;
  state.audio.busy = true;
  refs.playBtn.disabled = true;
  refs.playIcon.textContent = "…";
  refs.playLabel.textContent = "Synthesising…";
  // ABAIR sends CORS headers, so a static page can request audio directly.
  // Nothing is fetched until the reader presses Play; clips stay in memory.
  fetch(data.audio.url, { signal: controller.signal }).then(function (res) {
    if (!res.ok) throw new Error("ABAIR is unavailable right now — please try again.");
    return res.json();
  }).then(function (payload) {
    if (controller.signal.aborted) return;
    var blob = wavFromBase64(payload && payload.audioContent);
    state.audio.busy = false;
    state.audio.controller = null;
    cacheAudio(cacheKey, blob);
    playBlob(blob);
  }).catch(function (err) {
    if (err && err.name === "AbortError") return;
    state.audio.busy = false;
    state.audio.controller = null;
    resetAudioUI();
    showToast((err && err.message) || "Audio is unavailable right now.", true);
  });
}

/* ------------------------------------------------------------ rules library */
function renderCategoryChips() {
  refs.categoryChips.replaceChildren();
  var counts = {};
  state.rules.forEach(function (r) { counts[r.category] = (counts[r.category] || 0) + 1; });
  var cats = ["All"].concat(state.categories);
  cats.forEach(function (cat) {
    var count = cat === "All" ? state.rules.length : (counts[cat] || 0);
    var btn = el("button", { type: "button", class: "cat-filter" + (state.libCategory === cat ? " is-active" : ""), "aria-pressed": state.libCategory === cat ? "true" : "false" },
      cat, el("span", { class: "n", text: String(count) })
    );
    btn.addEventListener("click", function () {
      state.libCategory = cat;
      renderCategoryChips();
      renderRulesLibrary();
    });
    refs.categoryChips.append(btn);
  });
}

function renderRulesLibrary() {
  var q = state.libQuery.trim().toLowerCase();
  var filtered = state.rules.filter(function (rule) {
    if (state.libCategory !== "All" && rule.category !== state.libCategory) return false;
    if (!q) return true;
    var haystack = [rule.id, rule.title, rule.summary, rule.category].concat(rule.examples || []).join(" ").toLowerCase();
    return haystack.indexOf(q) !== -1;
  });
  refs.ruleCount.textContent = "Showing " + filtered.length + " of " + state.rules.length + " rules"
    + (state.libCategory !== "All" ? " in " + state.libCategory : "")
    + (q ? " matching “" + state.libQuery.trim() + "”" : "") + ".";
  refs.rulesLibrary.replaceChildren();
  if (!filtered.length) {
    refs.rulesLibrary.append(el("div", { class: "empty-state" },
      el("strong", { text: "No rules match that search." }),
      "Try a different spelling, a word such as “leabhar”, or clear the filters."
    ));
    return;
  }
  filtered.forEach(function (rule) {
    var card = el("article", {
      class: "library-rule cat-" + categoryClassForCategory(rule.category),
      id: "rule-" + rule.id,
      dataset: { ruleId: rule.id }
    });
    var head = el("div", { class: "rule-head" },
      el("span", { class: "cat-pill", text: rule.category }),
      el("h3", { text: rule.title })
    );
    if (rule.dialect_sensitive) head.append(el("span", { class: "vary-pill", text: "Varies by dialect" }));
    card.append(head, el("p", { text: rule.summary }));
    if (rule.examples && rule.examples.length) {
      var row = el("div", { class: "rule-examples" }, el("span", { class: "mini-label", text: "Hear it" }));
      rule.examples.forEach(function (example) {
        var btn = el("button", { type: "button", class: "example-chip", text: example, title: "Pronounce “" + example + "”" });
        btn.addEventListener("click", function () { pronounceExample(example); });
        row.append(btn);
      });
      card.append(row);
    }
    refs.rulesLibrary.append(card);
  });
}

function openRuleInLibrary(ruleId) {
  state.libCategory = "All";
  state.libQuery = "";
  refs.ruleSearch.value = "";
  renderCategoryChips();
  renderRulesLibrary();
  switchView("rules", true);
  setTimeout(function () {
    var card = document.getElementById("rule-" + ruleId);
    if (!card) return;
    card.scrollIntoView({ behavior: prefersReducedMotion() ? "auto" : "smooth", block: "center" });
    card.classList.add("is-flash");
    setTimeout(function () { card.classList.remove("is-flash"); }, 1800);
  }, 80);
}

function copyIpa() {
  if (!state.data) return;
  var text = state.data.ipa;
  function fallback() {
    var ta = document.createElement("textarea");
    ta.value = text;
    ta.setAttribute("readonly", "");
    ta.className = "clipboard-helper";
    document.body.append(ta);
    ta.select();
    try { document.execCommand("copy"); showToast("IPA copied to clipboard"); }
    catch (e) { showToast("Could not copy — select the IPA and copy it manually.", true); }
    ta.remove();
  }
  if (navigator.clipboard && navigator.clipboard.writeText) {
    navigator.clipboard.writeText(text).then(function () { showToast("IPA copied to clipboard"); }, fallback);
  } else {
    fallback();
  }
}

/* ------------------------------------------------------------ PWA */
function isStandalone() {
  if (window.navigator.standalone === true) return true;
  if (!window.matchMedia) return false;
  return window.matchMedia("(display-mode: standalone)").matches
    || window.matchMedia("(display-mode: fullscreen)").matches
    || window.matchMedia("(display-mode: minimal-ui)").matches;
}

function setupPwa() {
  var meta = document.querySelector('meta[name="version"]');
  if (refs.appVersion) refs.appVersion.textContent = meta ? meta.content : "";

  if ("serviceWorker" in navigator) {
    var register = function () { navigator.serviceWorker.register("./sw.js").catch(function () {}); };
    if (document.readyState === "complete") register();
    else window.addEventListener("load", register);
  }

  window.addEventListener("beforeinstallprompt", function (event) {
    event.preventDefault();
    deferredInstallPrompt = event;
    if (refs.installBtn) refs.installBtn.hidden = false;
  });
  window.addEventListener("appinstalled", function () {
    deferredInstallPrompt = null;
    if (refs.installBtn) refs.installBtn.hidden = true;
    showToast("Focal installed — open it from your home screen.");
  });
  if (refs.installBtn) {
    if (isStandalone()) refs.installBtn.hidden = true;
    refs.installBtn.addEventListener("click", function () {
      if (!deferredInstallPrompt) return;
      var promptEvent = deferredInstallPrompt;
      deferredInstallPrompt = null;
      refs.installBtn.hidden = true;
      promptEvent.prompt();
      if (promptEvent.userChoice && promptEvent.userChoice.catch) promptEvent.userChoice.catch(function () {});
    });
  }
  window.addEventListener("offline", function () {
    showToast("You are offline — pronunciation and rules still work; audio needs a connection.");
  });
  window.addEventListener("online", function () { showToast("Back online."); });
}

/* ------------------------------------------------------------ events */
function bindEvents() {
  refs.searchForm.addEventListener("submit", function (event) {
    event.preventDefault();
    lookup(refs.wordInput.value, state.dialect, { scroll: true, updateUrl: true });
  });

  refs.dialectGroup.addEventListener("click", function (event) {
    var btn = event.target.closest("[data-dialect]");
    if (!btn) return;
    setDialect(btn.dataset.dialect, { relookup: !!state.data });
    if (!state.data) updateUrl();
  });

  document.querySelectorAll(".try-chip").forEach(function (chip) {
    chip.addEventListener("click", function () { pronounceExample(chip.dataset.example); });
  });

  refs.tabLookup.addEventListener("click", function () { switchView("lookup"); });
  refs.tabRules.addEventListener("click", function () { switchView("rules"); });
  refs.brandHome.addEventListener("click", function () { switchView("lookup"); });

  refs.copyIpa.addEventListener("click", copyIpa);
  refs.playBtn.addEventListener("click", toggleAudio);

  refs.audioPlayer.addEventListener("playing", function () {
    state.audio.busy = false;
    state.audio.playing = true;
    refs.playBtn.disabled = false;
    refs.playBtn.classList.add("is-playing");
    refs.playIcon.textContent = "■";
    refs.playLabel.textContent = "Stop audio";
  });
  refs.audioPlayer.addEventListener("pause", function () {
    if (refs.audioPlayer.ended) return;
    resetAudioUI();
  });
  refs.audioPlayer.addEventListener("ended", function () { resetAudioUI(); });
  refs.audioPlayer.addEventListener("error", function () {
    if (!refs.audioPlayer.getAttribute("src")) return;
    resetAudioUI();
    showToast("Playback failed. Please try again.", true);
  });

  refs.ruleSearch.addEventListener("input", function () {
    state.libQuery = refs.ruleSearch.value;
    renderRulesLibrary();
  });

  /* Hover / focus a sound to find its rule, and the other way round. */
  refs.soundMap.addEventListener("mouseover", function (e) {
    var t = e.target.closest(".sound-token");
    if (t) highlightRule(t.dataset.primary, true);
  });
  refs.soundMap.addEventListener("mouseout", function (e) {
    var t = e.target.closest(".sound-token");
    if (t && !(e.relatedTarget && t.contains(e.relatedTarget))) highlightRule(t.dataset.primary, false);
  });
  refs.soundMap.addEventListener("focusin", function (e) {
    var t = e.target.closest(".sound-token");
    if (t) highlightRule(t.dataset.primary, true);
  });
  refs.soundMap.addEventListener("focusout", function (e) {
    var t = e.target.closest(".sound-token");
    if (t) highlightRule(t.dataset.primary, false);
  });
  refs.soundMap.addEventListener("click", function (e) {
    var t = e.target.closest(".sound-token");
    if (!t) return;
    var card = refs.resultRules.querySelector('.applied-rule[data-rule-id="' + t.dataset.primary + '"]');
    if (card) card.scrollIntoView({ behavior: prefersReducedMotion() ? "auto" : "smooth", block: "nearest" });
  });
  refs.resultRules.addEventListener("mouseover", function (e) {
    var card = e.target.closest(".applied-rule");
    if (card) highlightRule(card.dataset.ruleId, true);
  });
  refs.resultRules.addEventListener("mouseout", function (e) {
    var card = e.target.closest(".applied-rule");
    if (card && !(e.relatedTarget && card.contains(e.relatedTarget))) highlightRule(card.dataset.ruleId, false);
  });

  /* "/" focuses the search box from anywhere outside an input. */
  document.addEventListener("keydown", function (e) {
    if (e.key !== "/" || e.metaKey || e.ctrlKey || e.altKey) return;
    var tag = (document.activeElement && document.activeElement.tagName) || "";
    if (tag === "INPUT" || tag === "TEXTAREA") return;
    if (state.view === "lookup") {
      e.preventDefault();
      refs.wordInput.focus();
      refs.wordInput.select();
    }
  });
}

/* ------------------------------------------------------------ init */
function init() {
  bindEvents();
  var params = new URLSearchParams(location.search);
  var urlDialect = (params.get("dialect") || "").toLowerCase();
  if (["connacht", "munster", "ulster"].indexOf(urlDialect) !== -1) state.dialect = urlDialect;
  var urlWord = params.get("word");
  if (urlWord) refs.wordInput.value = urlWord;
  applyDialectUI();

  var lib = listRules();
  state.rules = lib.rules || [];
  state.categories = lib.categories || [];
  state.dialects = lib.dialects || {};
  state.rulesById = {};
  state.rules.forEach(function (r) { state.rulesById[r.id] = r; });
  renderCategoryChips();
  renderRulesLibrary();
  applyDialectUI();
  setupPwa();

  var initialWord = urlWord || "Gaeilge";
  if (location.hash === "#rules") switchView("rules", false);
  lookup(initialWord, state.dialect, { scroll: false, updateUrl: false });
}

init();
