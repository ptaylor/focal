# AGENTS.md

Instructions for any human or AI agent working in this repository.

## Summary

Focal is a self-contained Irish pronunciation app: give it a word and it returns
dialect-aware IPA, the spelling rules that produced it, worked examples, and
optional audio from the ABAIR speech synthesis service. It is a single Python
file with an embedded vanilla HTML/CSS/JS frontend.

## Status

Working MVP. The first feature — word → IPA + rules + examples, with audio and
the three main dialects — is complete and covered by tests. Known gaps are
listed under "Accuracy and limitations" in `README.md`; the main ones are
lexical exceptions, full allophonic detail, and any Irish words beyond the
modelled rule set.

## Commands

- Run the web app: `python3 focal.py` (add `--no-browser`, `--port 8766`,
  `--no-audio` as needed).
- Run the tests: `python3 -m unittest -v`.
- Command-line pronunciation: `python3 focal.py Gaeilge --dialect munster`.
- Install the `focal` command: `./install.sh` (symlinks into `$HOME/bin`).
- Quick syntax check: `python3 -m py_compile focal.py test_focal.py`.

## Layout

| Path | What it is |
| --- | --- |
| `focal.py` | Everything: `RULES`, the G2P engine (`pronounce`), the ABAIR proxy, `APP_HTML` (embedded frontend) and `main`. |
| `test_focal.py` | Tests for the engine, rule catalogue, embedded HTML, HTTP server, TTS cache and CLI. |
| `install.sh` | Idempotent `$HOME/bin/focal` symlink installer with a zsh `PATH` warning. |
| `README.md` | What the app is, how to install and use it, sources and limitations. |
| `AGENTS.md` | This file. |
| `LICENSE` | MIT License for code and original documentation. |
| `NOTICE` | Attribution/licensing notice: Wikipedia CC BY-SA 4.0 for adapted rule summaries; ABAIR audio terms. |
| `.gitignore` | Ignore patterns for Python, local state, media, OS and editor artefacts. |

## Technology Stack

### Python (standard library only)

- **Role**: pronunciation engine, HTTP server, ABAIR audio proxy, CLI, tests.
- **Version**: minimum 3.10 recommended; developed and tested on 3.13.2. No
  third-party packages.
- **Best Practices**:
  - Keep everything in `focal.py` using the standard library; a new dependency
    needs a clear justification first.
  - Use `from __future__ import annotations`; avoid syntax newer than 3.10.
  - Validate and normalise all input in `normalize_text` / `validate_normalized`
    before using it anywhere (including as a URL parameter to ABAIR).
  - Keep audio cache entries in memory (bounded by `AUDIO_CACHE_MAX`); do not
    write user input or synthesised audio to disk.
- **Docs**: [Python standard library](https://docs.python.org/3/library/),
  [`http.server`](https://docs.python.org/3/library/http.server.html),
  [`unittest`](https://docs.python.org/3/library/unittest.html).

### Vanilla HTML, CSS and JavaScript (embedded)

- **Role**: the single-page frontend inside `APP_HTML` in `focal.py`.
- **Version**: no framework, no build step, no external scripts, styles or
  fonts. Uses evergreen browser APIs (`fetch`, `URLSearchParams`,
  `AbortController`, `URL.createObjectURL`, `history.replaceState`).
- **Best Practices**:
  - Build DOM nodes with `document.createElement` / `textContent` (see the `el`
    helper); do not inject server data with `innerHTML`.
  - Keep it self-contained: no CDN links, no external stylesheets. The only
    external URL is the ABAIR link and, on user action, the local proxy route.
  - Keep the page usable at 390 px wide; check the layout at 390 px and desktop.
  - Respect `prefers-reduced-motion`; keep focus styles visible and buttons as
    real `<button>` elements.
  - Frontend state lives in the `state` object; URL query parameters
    (`?word=…&dialect=…#rules`) should round-trip a lookup.
  - If the frontend ever outgrows a single embedded string, split it into
    separate static files in the same commit that explains why.
- **Docs**: [MDN Web Docs](https://developer.mozilla.org/en-US/docs/Web).

### ABAIR speech synthesis (optional external service)

- **Role**: dialect-specific Irish TTS audio, proxied by `/api/audio`.
- **Version**: unversioned public research API at
  `https://synthesis.abair.ie/api/synthesise`; voice ids are pinned in
  `DIALECTS` (`ga_CO_snc_piper`, `ga_MU_nnc_piper`, `ga_UL_anb_piper`).
- **Best Practices**:
  - Only call ABAIR when the user presses Play; never on page load.
  - Keep the `Origin` and `Referer` headers the endpoint expects and set a
    descriptive `User-Agent`; do not send anything beyond the validated word.
  - Treat errors (network, timeout, missing/base64 audio, non-RIFF payload) as
    `TTSError` and surface a 502 with a helpful JSON message; the app must
    still work with audio unavailable.
  - Tests must mock the network; a test that hits ABAIR for real belongs behind
    an opt-in skip.
- **Docs**: [ABAIR](https://www.abair.ie), [Trinity College Dublin Phonetics
  and Speech Laboratory](https://www.tcd.ie/CLCS/credit/).

### unittest (standard library)

- **Role**: regression tests (`python3 -m unittest -v`).
- **Version**: bundled with Python 3.10+.
- **Best Practices**:
  - Every new rule or dialect tweak needs a test with its expected IPA, and the
    rule's own examples must continue to trigger it
    (`test_every_rule_reachable_by_its_examples`).
  - HTTP tests start `FocalServer` on port 0 in a daemon thread and mock
    `fetch_abair_audio`; never depend on the live internet.
- **Docs**: [unittest](https://docs.python.org/3/library/unittest.html).

## Keeping `.gitignore` current — required

`.gitignore` is part of a change, never a follow-up to it. When a change creates
files that should not be committed, add the patterns in **the same commit**.
Current groups: Python bytecode/caches/tests, virtualenvs/build output, local
state and secrets (`.env*`, logs, pids), downloaded/synthesised media, macOS
metadata (`.DS_Store`), and editor artefacts (`.vscode/`, `.idea/`, swap files).

Rules:

- Prefer the official patterns published for the tool over invented ones.
- Group patterns by reason under a comment naming the tool or platform.
- **Never** ignore editor tooling by reflex where the team may want it shared;
  ignore the specific local artefacts, not the whole directory, when that
  distinction matters. Do not add un-ignore rules (`!.vscode/…`) later.
- **Never commit secrets.** Focal needs no secrets; if one is ever committed,
  say so in the commit that removes it.
- The opposite failure also matters: if a file is needed to run or build the
  app, it is source and belongs in git. Focal needs only `focal.py` at runtime
  (the frontend is embedded), plus `LICENSE` and docs.

## Project rules

- **Rules are data and must stay in sync with the engine.** Every sound chunk
  carries rule ids from `RULES`; `test_token_rules_all_known_and_applied_order`
  and the catalogue tests enforce this. If you change how a rule behaves, update
  its `title`, `summary` and examples in the same change, and add a test.
- **Every rule must be reachable.** `test_every_rule_reachable_by_its_examples`
  requires each rule to fire on at least one of its own examples in some
  dialect. Adding a rule means adding examples that exercise it.
- **Keep it deterministic.** No language model, network call or random state in
  the pronunciation path. Audio is the only network feature and stays opt-in.
- **Dialect differences are explicit.** Put per-dialect values in a clear
  branch or dict keyed by `connacht` / `munster` / `ulster`; do not hide them in
  prose only. Add the difference to the README table and to the rule's
  `dialect_sensitive` flag.
- **IPA conventions:** use `ɡ` (U+0261) for the voiced velar stop, `ː` for
  length, `ˈ`/`ˌ` for primary/secondary stress, `.` for syllable breaks within a
  word and a space between compound elements/words. Do not change these without
  updating tests and the README's accuracy section.
- **Traceability:** prefer absorbing letters into the vowel/lenition unit that
  explains them (for example `eabha → əu`, `aghaidh → əi`) over emitting silent
  leftovers; if a chunk has `rules` with `epenthesis`, its IPA includes the
  inserted `ə`.
- **Privacy:** user text goes only to the local server, and to ABAIR only after
  an explicit Play request. Keep that note visible in the result panel.
- **Attribution and licensing:** code and original docs are MIT. The English
  rule summaries adapt Wikipedia material (CC BY-SA 4.0); keep the README
  "Licensing and attribution" section, `NOTICE`, and the source links current,
  and write new prose in your own words. Do not bundle ABAIR audio, voice data,
  third-party fonts, images or code in the repo.
- **Check before claiming done:** run `python3 -m unittest -v` and, for frontend
  or server changes, start the server and exercise the page (or at least
  `curl` the API and check the rendered DOM in a headless browser). Record the
  outcome when committing.

## Commit conventions

- Imperative sentences, no conventional-commit prefix: "Add epenthetic schwa
  for sonorant + labial clusters".
- The subject says what changed; the body says **why**, and records the trap
  that was avoided or the measurement that justified the choice.
- One logical change per commit.

## AI attribution — required

Any commit produced with an AI coding assistant — code, docs, artwork, or the
commit message itself — must end with a trailer naming the assistant **and**
the exact model, its version, and the effort level it ran at:

```
Assisted-by: <assistant> (<model> <version>, effort: <level>)
```

- Name the model you actually ran, with its version when it has one. "AI",
  "Copilot", "an LLM" or a bare tool name is not attribution.
- State the effort level as the tool names it (`low`, `medium`, `high`, …); if
  the tool has no such setting, omit the `effort:` part rather than guessing.
- One trailer per assistant. Use
  `git commit --trailer "Assisted-by=Claude Code (Sonnet 5.5, effort: high)"`
  so it lands in the trailer block.
- No trailer means the work was written by hand. Never add one for a change you
  did not make.

The same applies wherever the work is visible without git history: documents
and prose substantially written by an assistant, release notes, changelogs,
tags, pull-request descriptions, and committed generated artefacts (record the
tooling and assistant in the header or regeneration command). When in doubt,
attribute: an unnecessary trailer costs a line; a missing one misrepresents
who wrote the work.

## General house rules

- **License**: MIT (`LICENSE`) for code and original docs; rule summaries
  adapted from Wikipedia are CC BY-SA 4.0 (`NOTICE`). Revisit only if the
  project starts linking or invoking GPL-licensed tooling (then
  AGPL-3.0-or-later) or explicitly needs to stay AGPL-reusable.
- **README**: update it when behaviour, commands, flags, rules or limitations
  change.
- **Install**: command-line tools install via an idempotent `install.sh` that
  symlinks into `$HOME/bin` and warns when `$HOME/bin` is not on `PATH` (zsh).
- **Prefer self-contained, low-dependency tooling**: standard-library Python
  and vanilla web tech; single-file scripts with embedded frontend assets over
  separate `static/` folders.
- **Verify before claiming done**: run the tests (and the app for UI changes)
  and record the outcome.
- **Keep this file current**: when a change introduces a language, library or
  dependency, update `AGENTS.md` in the same commit with rationale, a Best
  Practices block and docs links, and add matching `.gitignore` patterns in
  that same commit.

## AI contributions

This document, `README.md`, the rule catalogue and the code were written with
Claude Code running the DeepSeek Flash model.
