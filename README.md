<p align="center"><img src="icons/icon-192.png" alt="Focal icon" width="96" /></p>

# Focal

**Irish pronunciation, explained.** Type an Irish word and Focal shows you how it
is pronounced: its IPA transcription, the spelling rules behind every sound, and
worked examples you can play and compare across the three main dialects —
Connacht, Munster and Ulster.

Focal is a **Progressive Web App** (single-page app) that runs entirely in the
browser. The pronunciation engine is plain JavaScript, so the whole site is
static and can be served from GitHub Pages — no server, no backend, no build
step, no `node_modules` at run time. It works offline once loaded; only the
optional pronunciation audio needs a connection.

Live site: <https://ptaylor.github.io/focal/>

```
Leabhar  [Connacht]  /l̠ʲəuɾˠ/
  • l and n: fortis and lenis       (l → l̠ʲ)
  • abh, eabh, amh, eamh → /əu/     (eabha → əu)
  • r is broad before d, h, l, n, r, s, t — and in rr  (r → ɾˠ)
  • Stress on the first syllable
```

## What you get for each word

- **IPA transcription** for the selected dialect, with syllable and stress marks
  (for example `/ˈɡeːlʲ.ɟə/`, `/ka.ˈlʲiːnʲ/`, `/ˈdʲaɾˠəɡ/`).
- **Sound by sound** — every letter or spelling chunk mapped to the sound it
  makes. Chunks that are absorbed or silent (`eabha → əu` in *leabhar*, the final
  `dh` in *aghaidh*) are shown as part of the chunk that explains them.
- **Why it sounds this way** — the rules that applied, in reading order, with the
  exact chunks from your word and example words for each rule. Hovering or
  focusing a sound highlights its rule, and the other way round.
- **Compare dialects** — the same word in Connacht, Munster and Ulster. Select a
  row to switch the whole result.
- **Audio on demand** — a neural text-to-speech voice for each dialect, via
  [ABAIR](https://www.abair.ie) at Trinity College Dublin.
- **Keep exploring** — more clickable examples drawn from the applied rules.
- **Rules & examples library** — all 49 rules, searchable and filterable by
  category, each with examples you can pronounce with one click.

Try `Gaeilge`, `cailín`, `leabhar`, `fuinneog`, `samhradh`, `bhfuil`, `aghaidh`,
`an-mhaith`, or a short phrase such as `Dia duit` or `Conas atá tú?`. Hyphenated
compounds and dotted lenition (`ḃ`, `ċ`, …) are understood too. Press `/` to jump
to the search box.

## Run locally

The site is static. Serve the repository root over HTTP:

```sh
python3 -m http.server 8000
# or: npm start
```

then open <http://localhost:8000>. A service worker needs a secure context:
`http://localhost` and `http://127.0.0.1` count; `file://` and
`http://192.168.x.x` do not. For the phone, use the HTTPS deployment.

## Install on a phone

Focal is installable as a PWA (manifest, 192/512/maskable icons, offline service
worker):

- **Android / desktop Chromium**: once the browser offers an install prompt, an
  **Install as an app** button appears in the footer; before that, use the
  browser menu → *Install app* / *Add to Home screen*.
- **iOS / iPadOS**: there is no install prompt. Use Share → *Add to Home Screen*.
- **Already installed**: the footer button is hidden when the app is already
  running standalone.

After the first visit the app shell is cached by `sw.js`, so lookup, rules and
examples keep working offline. Audio is never cached by the service worker: if
you press Play offline, Focal says so and everything else keeps working.

## Publish to GitHub Pages

`main` is the working branch and is never published directly. `publish.sh` runs
the tests, stamps the version into `index.html` and bumps the service-worker
cache version in `sw.js`, tags `vX.(Y+1)`, and pushes a fixed whitelist of static
site files (`index.html`, `manifest.webmanifest`, `sw.js`, `js/`, `icons/`) as a
fresh snapshot to the `public` branch. Point GitHub Pages at that branch once:

> **Settings → Pages → Build and deployment → Source: Deploy from a branch →
> Branch: `public`, `/(root)`**

Then:

```sh
./publish.sh --no-push   # show the next version and URL; changes nothing
./publish.sh             # test, stamp, tag, push main + tag + public
```

The site is served at <https://ptaylor.github.io/focal/>. All asset URLs are
relative (`./js/…`, `./manifest.webmanifest`, `./sw.js`), so the same tree works
at a domain root or under a project subpath.

## Audio and privacy

Audio is optional and only fetched when you press **Play pronunciation**. The
request goes **directly from your browser to `synthesis.abair.ie`** (the
endpoint sends `Access-Control-Allow-Origin: *`), with the validated word and
the dialect's voice id. Nothing is sent at page load, and there is no analytics,
no cookie and no application server. Synthesised clips are decoded from the
response and kept in memory only (up to 48 per page session); the service worker
does not cache them and nothing is written to disk.

| Dialect | Voice id | Speaker | Region |
| --- | --- | --- | --- |
| Connacht | `ga_CO_snc_piper` | Sibéal | Conamara / Mayo |
| Munster | `ga_MU_nnc_piper` | Neasa | Corca Dhuibhne / An Rinn |
| Ulster | `ga_UL_anb_piper` | Áine | Tír Chonaill |

ABAIR is a public research service without formal SLA; if it is unreachable the
app shows a clear message and the rest of the page keeps working.

## How it works

The site is a static PWA with a deliberate small split (the same shape as the
sibling `../gealach`):

| Path | What it is |
| --- | --- |
| `index.html` | The single page: markup, inline CSS, module entry, install button slot. |
| `js/engine.js` | Pure pronunciation engine and the 49-rule catalogue. DOM-free and storage-free, so it imports cleanly into Node and runs in the browser. |
| `js/app.js` | DOM, rendering, URL state, on-demand ABAIR fetch, service-worker registration and install prompt. |
| `manifest.webmanifest` | Name, icons, colours, `display: standalone`, relative `start_url`/`scope`. |
| `sw.js` | Service worker: cache-first app shell keyed by `VERSION`; same-origin GETs only. |
| `icons/` | `icon.svg` + `icon-maskable.svg` sources and generated PNG sizes (180, 192, 512, 512 maskable). |
| `tools/make-icons.sh` | Rasterises the SVGs with ImageMagick and checks transparency/opacity. |
| `publish.sh` | Tests, stamps the version, tags the release and publishes the whitelist to `public`. |
| `test/engine.test.js` | `node --test` units for the engine, rule catalogue, stress, dialect splits and audio URL. |
| `test/pwa.test.js` | Checks the manifest, icons, CSP, service-worker shell, module boundary and publish whitelist. |
| `package.json` | `npm test` → `node --test`; no dependencies. |
| `README.md`, `AGENTS.md`, `NOTICE`, `LICENSE` | Docs, notice and MIT licence. |

The engine pipeline:

1. **Normalise and validate** the input (lower-case, tidy punctuation, expand
   dotted lenition, drop apostrophes so elided forms like `d'fhág` join up) and
   require at least one vowel letter.
2. **Split into consonant and vowel runs**, plan each vowel nucleus, and merge
   vowels with a following lenited consonant where Irish does (`abh`, `amh`,
   `omh`, `umh`, `adh`, `agh`, `eidh`, `igh`, `ubh`, …).
3. **Assign consonant quality** (broad `ˠ` or slender `ʲ`) from the surrounding
   vowels, with the documented exceptions (`ae` leaves a broad consonant, `r`
   before `d/h/l/n/r/s/t`, `s` before slender `f/m/p/r`, `cn/gn/mn` → `r`-sound,
   `nc/ng`, initial eclipsis).
4. **Choose stress** — first syllable in Connacht and Ulster; in Munster a later
   long vowel or diphthong pulls the stress right, and a final `-ach` can too;
   plus the small set of everyday late-stressed words (`amháin`, `tobac`,
   `amach`, `inniu`, …).
5. **Syllabify** by maximal valid onsets, insert the epenthetic schwa of
   `gorm` / `dearg` / `airgead` / `leanbh`, and assemble IPA with `ˈ` stress.
6. **Explain** by tagging every emitted chunk with rule ids that point into the
   `RULES` catalogue.

Everything is deterministic and traceable: there is no language model and no
network call in the pronunciation path, so every sound maps to a rule and an
example.

### Dialect differences modelled

| Feature | Connacht | Munster | Ulster |
| --- | --- | --- | --- |
| `ao`, `aoi` | /iː/ | /eː/ | /iː/ |
| Broad `bh`, `mh` | /w/ | /vˠ/ | /w/ |
| `ea` before syllable-final `nn` | /aː/ (*ceann* /caːn̪ˠ/) | /əu/ (*ceann* /cəun̪ˠ/) | /iː/ (*ceann* /ciːn̪ˠ/) |
| `a` before syllable-final `ll`/`nn`/`m` | /aː/ | /əu/ | /a/ |
| `o` before syllable-final `ll` | /əu/ | /əu/ | /ɔ/ |
| `o` before syllable-final `nn`/`m` | /uː/ | /əu/ | /ɔ/ |
| `-abh-` | /əu/ | /əu/ | /oː/ |
| Unstressed `-adh`/`-eadh` | /ə/ | /ə/ | /uː/ |
| Unstressed `-amh`/`-eamh` | /əw/ | /əvˠ/ | /uː/ |
| `greim` | /ɟɾʲiːmʲ/ | /ɟɾʲəimʲ/ | /ɟɾʲiːmʲ/ |
| Stress | first syllable | long vowel can pull stress right | first syllable |

Other details, such as `/tʲ dʲ/` affrication in parts of Ulster and Connacht, or
the exact realisation of the four `l` and `n` phonemes, are noted in the IPA
only at the phonemic level Focal uses throughout.

## Tests

```sh
npm test        # node --test, no dependencies
```

The 34 tests cover:

- IPA across all three dialects for vowels, digraphs, lenition, eclipsis,
  consonant clusters, verbal endings (`-faidh`, `-fadh`), stress, epenthesis,
  compounds and phrases;
- the trace: token alignment, absorbed chunks, rule coverage (every rule must
  fire on at least one of its own examples, and every applied rule must exist),
  and that spelling rules always show the chunks they explain;
- normalisation and error handling, the ABAIR audio URL, and dialect metadata;
- the PWA shell: manifest fields, PNG icon dimensions, CSP, inline-script ban,
  relative local asset references, service-worker shell URLs and version stamp
  agreement, module boundary, publish whitelist and icon tooling.

The browser-only parts were exercised while building in headless Chrome under a
`/focal/` subpath: manifest and installability checks returned no errors, the
service worker activated and served the app offline (including a fresh lookup
while offline), and Play produced real ABAIR audio directly from the static
origin.

## Accuracy and limitations

Focal is a **rule-based phonemic guide for learners**, not a dictionary and not
a substitute for a native speaker or a good print dictionary.

- Irish has no single standard pronunciation. The engine selects one
  representative set of correspondences for each of Connacht, Munster and
  Ulster; individual speakers and districts vary, especially in unstressed
  syllables, vowel length before sonorants, and the exact quality of `l`, `n`,
  `r` and slender stops.
- The IPA is phonemic in the style of the Wikipedia *Irish orthography* table,
  with one consistent system for `l`/`n` (fortis word-initially and in `ll`/`nn`,
  lenis after vowels). It does not show allophonic detail such as affricated
  `[tɕ dʑ]` or the velar/palatal glides.
- Some forms are lexically irregular or depend on grammar and context (for
  example verb endings before pronouns, `bheadh`, or the short `eo` of
  `seo`/`deoch`). Focal handles the common patterns and a small exception list;
  unusual words, compound boundaries and dialect idioms may need a dictionary.
- The English-language rule summaries are written to be read alongside the
  examples; where a summary and the engine disagree, that is a bug — treat it
  as one and add a test.
- Audio needs a network connection the first time a word is played; it is not
  cached across visits.

Rule sources:

- Wikipedia, [Irish orthography](https://en.wikipedia.org/wiki/Irish_orthography)
  (spelling-to-sound tables, dialect notes and examples) and
  [Irish phonology](https://en.wikipedia.org/wiki/Irish_phonology) (stress,
  sonorants, epenthesis, dialect vowel systems).
- Foras na Gaeilge, *Foclóir Póca Pronunciation Guide* (core-dialect transcription).
- The Christian Brothers, *Aids to the Pronunciation of Irish* (dialect comparison
  of digraphs and lenited consonants).
- [ABAIR](https://www.abair.ie), Trinity College Dublin, for speech synthesis.

## Licensing and attribution

- **Code, tests, install tooling, frontend and original documentation:** MIT —
  see [LICENSE](LICENSE).
- **Rule catalogue:** the English rule summaries in `RULES` (`js/engine.js`)
  adapt facts, organisation and examples from Wikipedia's
  [Irish orthography](https://en.wikipedia.org/wiki/Irish_orthography) and
  [Irish phonology](https://en.wikipedia.org/wiki/Irish_phonology) articles.
  Wikipedia text is licensed under
  [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/); to the extent
  the summaries are adaptations, they are available under CC BY-SA 4.0 as well.
  Changes: condensed, rewritten for learners, reorganised into engine rules and
  supplemented with dialect notes and examples. Attribution: Wikipedia
  contributors. Individual example words and IPA forms are short factual items.
  See [NOTICE](NOTICE) for the full notice.
- **Reference only (not reproduced):** the Foras na Gaeilge *Foclóir Póca
  Pronunciation Guide* and the Christian Brothers' *Aids to the Pronunciation of
  Irish*.
- **Audio:** synthesised on demand by ABAIR at Trinity College Dublin and not
  part of this repository. The ABAIR website carries a copyright notice and
  links to its Terms of Service; review them — and ask ABAIR where appropriate —
  before public deployment, bulk synthesis or redistributing audio. Focal is not
  affiliated with or endorsed by ABAIR.
- **Third-party assets:** none bundled. No external fonts, images, icons,
  libraries or scripts; the interface uses system fonts and hand-written SVG.
- **Name:** *Focal* is simply the Irish word for "word"; check for naming or
  trademark conflicts before publishing it as a product.

This is a practical attribution notice, not legal advice. If you plan to
distribute or commercialise the app, have the notices reviewed.

## AI assistance

Built with AI assistance: Claude Code (DeepSeek Flash / deepseek-flash, effort:
high). The pronunciation rules were checked against the published sources above
and pinned down with the test suite; any remaining mistakes are the maintainers'
to fix.

## License

Code and original documentation: MIT — see [LICENSE](LICENSE). Rule summaries
adapted from Wikipedia: CC BY-SA 4.0 — see [NOTICE](NOTICE).
