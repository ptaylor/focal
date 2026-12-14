# AGENTS.md

Instructions for any human or AI agent working in this repository.

## Summary

Focal ("word") is an Irish pronunciation app: give it a word or short phrase
and it returns dialect-aware IPA, the spelling rules that produced every sound,
worked examples, and optional audio from the ABAIR speech synthesis service.

It is a static Progressive Web App. The pronunciation engine is plain
JavaScript in the browser (`js/engine.js`), the UI is a single HTML page
(`index.html` + `js/app.js`), a service worker makes the shell work offline
(`sw.js`), and the site is published to GitHub Pages from the `public` branch.
No server, backend, framework, bundler or runtime dependency.

## Status

Working PWA, published via `./publish.sh` to <https://ptaylor.github.io/focal/>.
The engine and PWA invariants are covered by `npm test` (34 tests). Known gaps
are listed under "Accuracy and limitations" in `README.md`; the main ones are
lexical exceptions, full allophonic detail, and words beyond the modelled rule
set.

## Commands

| Task | Command |
| --- | --- |
| Run locally | `python3 -m http.server 8000` (or `npm start`), then open <http://localhost:8000> |
| Unit tests | `npm test` (which is `node --test`, no dependencies) |
| Regenerate icons | `./tools/make-icons.sh` (needs ImageMagick `magick`) |
| Publish dry run | `./publish.sh --no-push` |
| Publish to GitHub Pages | `./publish.sh` (runs tests, stamps version, tags `vX.(Y+1)`, pushes main + tag + `public`) |
| Syntax check | `for f in js/engine.js js/app.js sw.js; do node --check "$f"; done` |

A service worker needs a secure context: `http://localhost` / `http://127.0.0.1`
count; `file://` and `http://192.168.x.x` do not. To test the production URL
shape locally, serve the parent directory and open `/focal/`.

## Layout

| Path | What it is |
| --- | --- |
| `index.html` | App shell: markup, inline CSS, PWA/meta tags, CSP, module entry. The version `<meta name="version">` is stamped by `publish.sh`. |
| `js/engine.js` | Pure pronunciation engine and the 49-rule `RULES` catalogue. DOM-free, storage-free and network-free; imports cleanly into Node. Exports `pronounce`, `listRules`, `abairAudioUrl`, `RULES`, `DIALECTS`, etc. |
| `js/app.js` | DOM, rendering, URL state, on-demand ABAIR fetch and WAV decode, service-worker registration, install prompt, offline/online toasts. |
| `manifest.webmanifest` | Name, icons, colours, `display: standalone`, relative `start_url: "./"` and `scope: "./"`. |
| `sw.js` | Service worker: cache-first app shell keyed by `const VERSION` (bumped by `publish.sh`); same-origin GETs only, so ABAIR audio is never cached. |
| `icons/` | `icon.svg` and `icon-maskable.svg` sources plus generated PNGs: `icon-180.png` (apple-touch, opaque), `icon-192.png`, `icon-512.png`, `icon-512-maskable.png`. |
| `tools/make-icons.sh` | Rasterises the flat SVGs with ImageMagick and checks corner transparency/opacity. |
| `publish.sh` | Tests, stamps the version, tags the release and publishes the `SITE_FILES` whitelist to the `public` branch. |
| `test/engine.test.js` | Engine units: IPA for all dialects, trace/chunks, rule coverage, stress, epenthesis, verbal endings, normalisation, errors, audio URL. |
| `test/pwa.test.js` | PWA invariants: manifest, icon dimensions, CSP, no inline script, relative refs, SW shell files/version, module boundary, publish whitelist, icon tooling, no Python/server dependency. |
| `package.json` | `npm test` → `node --test`; no dependencies. |
| `README.md` | What it is, how to run/install/publish, sources, limitations, licensing. |
| `NOTICE` | Attribution/licensing notice: Wikipedia CC BY-SA 4.0 for adapted rule summaries; ABAIR audio terms. |
| `LICENSE` | MIT License for code and original documentation. |
| `.gitignore` | Ignore patterns for Node, local state, media, Python dev caches, OS and editor artefacts. |

## Deliverable shape — a PWA, and why not a single file

The house rule prefers single-file scripts with embedded assets. A PWA cannot be
one file, and the reason is structural rather than aesthetic: a service worker
must be its own script at its own URL, and the web manifest is a separate JSON
document by specification. This mirrors the sibling `../gealach`:

- `index.html` keeps the CSS inline (one style block).
- JavaScript is split into two small ES modules: `js/engine.js` (pure, tested in
  Node) and `js/app.js` (DOM/audio/PWA glue). Keeping the engine DOM-free is what
  lets `test/engine.test.js` import it without a browser.
- No bundler, no framework, no build step, no `node_modules` at run time.

Two platform traps to remember:

- **A service worker needs a secure context.** Localhost works on the desk; a
  phone needs HTTPS (GitHub Pages). `file://` does not work.
- **iOS has no `beforeinstallprompt`.** The footer install button appears only
  when Chromium offers the event; iOS users are told in the README to use Share →
  *Add to Home Screen*, and the button is hidden when already standalone.

## Project rules

- **Rules are data and must stay in sync with the engine.** Every sound chunk
  carries rule ids from `RULES`; tests enforce that every applied rule exists,
  every rule fires on at least one of its own examples in some dialect, and
  spelling rules always show chunks. If you change behaviour, update the rule's
  `title`, `summary` and examples in the same change and add a test.
- **Keep the engine pure.** `js/engine.js` must not touch `document`, `window`,
  `localStorage`, `fetch` or any network/storage API (a test asserts this). No
  language model, no network call and no randomness in the pronunciation path.
- **IPA conventions:** `ɡ` (U+0261) for the voiced velar stop, `ː` for length,
  `ˈ`/`ˌ` for primary/secondary stress, `.` for syllable breaks inside a word and
  a space between compound elements/words. Do not change these without updating
  tests and the README accuracy section.
- **Traceability:** prefer absorbing letters into the vowel/lenition unit that
  explains them (`eabha → əu`, `aghaidh → əi`) over silent leftovers; if a chunk
  has `epenthesis` in its `rules`, its IPA includes the inserted `ə`.
- **Dialect differences are explicit.** Put per-dialect values in a clear branch
  or object keyed by `connacht` / `munster` / `ulster`; add new differences to
  the README table and set `dialect_sensitive` on the rule.
- **All asset URLs are relative** (`./js/…`, `./sw.js`, `manifest.webmanifest`,
  `icons/…`) so the same build works at a domain root or under the
  `/focal/` project path. `start_url` and `scope` stay `"./"`.
- **Version stamping is automatic.** `index.html` has
  `<meta name="version" content="vX.Y">` and `sw.js` has
  `const VERSION = "vX.Y";`; they must match (tested). Only `publish.sh` changes
  them, then commits "Bump version to vX.Y" and tags `vX.Y`. Do not hand-edit
  one without the other.
- **Service worker discipline:** bump `SHELL_CACHE` through `VERSION`; activate
  deletes older `focal-shell-*` caches; only same-origin GET requests are
  intercepted. Never cache ABAIR audio or add runtime caching of cross-origin
  responses. Any new runtime asset must be added to `SHELL_URLS` (tested) and
  to `SITE_FILES` in `publish.sh` (tested).
- **CSP discipline:** `index.html` allows scripts only from self (`script-src
  'self'`), so no inline `<script>` or inline event handlers; keep the module
  entry `./js/app.js`. Inline styles are allowed for the style block and the
  copy-fallback helper. Network is restricted to self plus
  `https://synthesis.abair.ie`.
- **Audio is on demand and direct.** The browser fetches ABAIR only after Play
  (never on load), decodes the base64 WAV, validates the RIFF header, and keeps
  up to 48 blobs in an in-memory `Map` for the page session. Never persist audio
  or send user text anywhere else. Offline Play must produce the offline toast.
- **No third-party assets.** System fonts, hand-written SVG icons, no CDN, no
  analytics, no cookies. Icons are generated by `tools/make-icons.sh` from the
  flat SVGs; if you change `icons/*.svg`, rerun the script and commit the PNGs.
- **Attribution and licensing:** code and original docs are MIT. The English
  rule summaries adapt Wikipedia material (CC BY-SA 4.0); keep the README
  "Licensing and attribution" section, `NOTICE`, and the source links current,
  and write new prose in your own words. Do not bundle ABAIR audio, voice data,
  third-party fonts, images or code.
- **Never commit generated secrets or local state**, and never publish `test/`,
  `tools/`, `publish.sh`, `README.md` or `AGENTS.md` to the `public` branch —
  `SITE_FILES` is a whitelist, not a blacklist.
- **Check before claiming done:** run `npm test`; for UI, service-worker, CSP or
  audio changes, serve the site and exercise it in a browser (offline reload,
  Play, dialect switch, rules view). Run `./publish.sh --no-push` before a real
  publish.

## Keeping `.gitignore` current — required

`.gitignore` is part of a change, never a follow-up to it. Current groups:
Node (`node_modules/`, logs, empty lockfile while there are no dependencies),
local state and secrets (`.env*`, logs, pids), downloaded/synthesised media
(`*.wav`, `*.mp3`, `*.m4a` — Focal caches audio in memory only), Python
development bytecode/caches (`__pycache__/`, `*.pyc` — `python3 -m http.server`
and report tooling are the only Python), macOS metadata (`.DS_Store`, `._*`) and
editor artefacts (`.vscode/`, `.idea/`, swap files).

Rules:

- Prefer the official patterns published for the tool over invented ones.
- Group patterns by reason under a comment naming the tool or platform.
- **Never** ignore editor tooling by reflex where the team may want it shared;
  ignore specific local artefacts rather than whole directories when that
  matters, and do not add un-ignore rules (`!.vscode/…`) later.
- **Never commit secrets.** Focal needs none. If one is ever committed, say so
  in the commit that removes it.
- Do not ignore files the app needs at run time: `index.html`, `js/`,
  `sw.js`, `manifest.webmanifest` and `icons/` are source and belong in git.

## Commit conventions

- Imperative sentences, no conventional-commit prefix: "Add service worker
  shell cache".
- The subject says what changed; the body says **why**, and records the trap
  avoided or the measurement that justified the choice.
- One logical change per commit.

## AI attribution — required

Any commit produced with an AI coding assistant — code, docs, artwork, or the
commit message itself — must end with a trailer naming the assistant **and**
the exact model, its version, and the effort level it ran at:

```
Assisted-by: <assistant> (<model> <version>, effort: <level>)
```

- Name the model actually run, with its version when it has one. "AI",
  "Copilot", "an LLM" or a bare tool name is not attribution.
- State the effort level as the tool names it (`low`, `medium`, `high`, …); if
  the tool has no such setting, omit `effort:` rather than guessing.
- One trailer per assistant. Use
  `git commit --trailer "Assisted-by=Claude Code (DeepSeek Flash / deepseek-flash, effort: high)"`
  so it lands in the trailer block.
- No trailer means the work was written by hand. Never add one for a change you
  did not make.

The same applies wherever the work is visible without git history: documents
and prose substantially written by an assistant, release notes, changelogs,
tags, pull-request descriptions, and committed generated artefacts (record the
tooling and assistant in the header or regeneration command). When in doubt,
attribute.

## General house rules

- **License**: MIT (`LICENSE`) for code and original docs; rule summaries
  adapted from Wikipedia are CC BY-SA 4.0 (`NOTICE`). Revisit only if the project
  starts linking or invoking GPL-licensed tooling (then AGPL-3.0-or-later) or
  explicitly needs to stay AGPL-reusable.
- **README**: update it when behaviour, commands, flags, rules, deployment or
  limitations change.
- **Install**: command-line tools install via an idempotent `install.sh` that
  symlinks into `$HOME/bin` and warns when `$HOME/bin` is not on `PATH` (zsh).
  Focal currently has no CLI; its "install" is the browser's PWA install.
- **Prefer self-contained, low-dependency tooling**: plain stdlib/Python or
  vanilla web tech; single-file assets where the platform allows. The PWA split
  above is the deliberate exception.
- **Verify before claiming done**: run the tests (and the app for UI changes)
  and record the outcome.
- **Keep this file current**: when a change introduces a language, library or
  dependency, update `AGENTS.md` in the same commit with rationale, a Best
  Practices block and docs links, and add matching `.gitignore` patterns in
  that same commit.

## Technology Stack

### JavaScript (vanilla ES modules, browser + Node)

- **Role**: `js/engine.js` (pronunciation engine and rules), `js/app.js`
  (browser UI, ABAIR fetch, PWA integration), `sw.js` (service worker), and the
  `node --test` suite in `test/`.
- **Version**: pinned to no third-party runtime; Node 22.22.0 is what is
  installed and tested here. Browser APIs used: ES modules, `fetch`,
  `AbortController`, `URLSearchParams`, `Blob`/`URL.createObjectURL`, Service
  Worker, Cache Storage, `beforeinstallprompt`, `history.replaceState`.
- **Best Practices**:
  - Engine code stays pure and DOM-free so Node can import it.
  - Build DOM with `document.createElement` / `textContent` (the `el` helper);
    never inject user/server text with `innerHTML`.
  - Keep everything relative for GitHub Pages project subpaths.
  - No inline scripts (CSP `script-src 'self'`); no inline event handlers.
  - Run `npm test` after any engine, shell, manifest or publish change.
- **Docs**: [MDN Web Docs](https://developer.mozilla.org/en-US/docs/Web),
  [web.dev Learn PWA](https://web.dev/learn/pwa/),
  [Node test runner](https://nodejs.org/api/test.html).

### Web App Manifest and Service Worker (PWA)

- **Role**: installability on phones/desktops and offline availability of the
  app shell.
- **Version**: manifest served as `application/manifest+json`; service worker
  cache keyed by `VERSION` (`focal-shell-vX.Y`).
- **Best Practices**:
  - Provide `192x192`, `512x512` and a `purpose: maskable` 512 icon; iOS also
    wants `icons/icon-180.png` (opaque).
  - Cache-first shell; delete old `focal-shell-*` caches on activate;
    `skipWaiting` + `clients.claim`.
  - Cache only same-origin GETs; never intercept or cache ABAIR audio.
  - Add every runtime asset to `SHELL_URLS` and `SITE_FILES` in the same change.
  - Bump `VERSION` through `publish.sh` so installed clients do not keep a stale
    cache-first shell.
- **Docs**: <https://web.dev/learn/pwa/service-workers/>,
  <https://developer.mozilla.org/en-US/docs/Web/Progressive_web_apps>.

### ABAIR speech synthesis (optional external service)

- **Role**: dialect-specific Irish TTS audio requested directly by the browser.
- **Version**: unversioned public research API at
  `https://synthesis.abair.ie/api/synthesise`; voice ids are pinned in
  `DIALECTS` (`ga_CO_snc_piper`, `ga_MU_nnc_piper`, `ga_UL_anb_piper`).
- **Best Practices**:
  - Only call ABAIR after an explicit Play click; never on page load.
  - The endpoint allows CORS (`Access-Control-Allow-Origin: *`), so no proxy is
    needed; `connect-src` in the CSP and `media-src blob:` must allow it.
  - Validate base64 / RIFF (`RIFF` magic, ≥ 44 bytes) and show a clear toast on
    errors or when offline; the app must keep working without audio.
  - Tests cover the URL shape only; live audio checks are manual.
- **Docs**: <https://www.abair.ie>, Trinity College Dublin Phonetics and Speech
  Laboratory.

### ImageMagick (icon generation only)

- **Role**: `tools/make-icons.sh` rasterises `icons/icon.svg` and
  `icons/icon-maskable.svg` into the PNG sizes the manifest and iOS need.
- **Version**: ImageMagick 7 (`magick`); not a runtime dependency.
- **Best Practices**:
  - Keep the icon art flat (no gradients, filters or dashes) so it rasterises
    cleanly without an SVG delegate.
  - `-background none` must come before the input for the rounded icon; the
    maskable/apple-touch variant is opaque full-bleed.
  - `-strip` keeps PNG output deterministic; rerun the script whenever the SVGs
    change and commit the PNGs.
- **Docs**: <https://imagemagick.org/>.

### Python (local static server only)

- **Role**: `python3 -m http.server 8000` (also `npm start`) for a local origin
  during development. No Python code ships or runs in the app.
- **Version**: any Python 3; 3.13.2 is installed here.
- **Docs**: <https://docs.python.org/3/library/http.server.html>.

## AI contributions

This document, `README.md`, `NOTICE`, the rule catalogue and the code were
written with Claude Code running the DeepSeek Flash model
(`deepseek-flash`, effort: high).
