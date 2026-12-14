# Focal

**Irish pronunciation, explained.** Type an Irish word and Focal shows you how it is
pronounced: its IPA transcription, the spelling rules behind every sound, and
worked examples you can play and compare across the three main dialects —
Connacht, Munster and Ulster.

Focal is a single-file web app and command-line tool. It needs only Python 3 and a
browser; there are no packages to install and no build step.

```
Gaeilge  [Connacht]  /ˈɡeːlʲ.ɟə/
  • Broad and slender consonants   (g → ɡ  l → lʲ  g → ɟ)
  • ae, aei → /eː/                 (aei → eː)
  • Unstressed short vowels become /ə/  (e → ə)
  • Stress on the first syllable
```

## Install and run

```sh
# Option 1: run it straight from the checkout
python3 focal.py

# Option 2: put a `focal` command on your PATH, then run it from anywhere
./install.sh
focal
```

`python3 focal.py` starts a local server on <http://127.0.0.1:8765> and opens it
in your browser. Press `Ctrl+C` to stop it.

Useful flags:

| Flag | Effect |
| --- | --- |
| `--port 8766` | Use another port. |
| `--host 0.0.0.0` | Listen on all interfaces (for example to reach it from a phone on your LAN). |
| `--no-browser` | Print the URL but do not open a browser. |
| `--no-audio` | Disable the ABAIR audio proxy completely. |

`install.sh` symlinks `focal.py` into `$HOME/bin/focal`. It is safe to run more
than once, refuses to overwrite a real file, and warns if `$HOME/bin` is not on
your `PATH` (with the line to add to `~/.zshrc`).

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

## Command line

The same engine works without the browser:

```sh
python3 focal.py Gaeilge cailín
python3 focal.py leabhar --dialect ulster
python3 focal.py fuinneog --dialect munster
```

Output is the IPA and the applied rules for each word. If installed, `focal`
does the same.

## How it works

`focal.py` contains the whole project: the pronunciation engine, a small HTTP
server, the ABAIR audio proxy, and the embedded HTML/CSS/JS frontend.

1. **Normalise and validate** the input (lower-case, tidy punctuation, expand
   dotted lenition, drop apostrophes so elided forms like `d'fhág` join up).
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
6. **Explain** by tagging every emitted chunk with one or more rule ids that
   point into the `RULES` catalogue.

Everything is deterministic and traceable: there is no language model in the
pronunciation path, so every sound can be traced to a rule and an example.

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

## Audio and privacy

Audio is optional and only fetched when you press **Play pronunciation**.
That request goes from the local server to `synthesis.abair.ie` with the
validated word and the dialect's voice id; nothing is sent at page load, and
nothing is sent at all if you run with `--no-audio`. Synthesised clips are
cached in memory only (up to 48), never written to disk. The ABAIR endpoint is
a public research service without a formal SLA, so if it is unreachable the app
shows a clear message and the rest of the page keeps working.

| Dialect | Voice id | Speaker | Region |
| --- | --- | --- | --- |
| Connacht | `ga_CO_snc_piper` | Sibéal | Conamara / Mayo |
| Munster | `ga_MU_nnc_piper` | Neasa | Corca Dhuibhne / An Rinn |
| Ulster | `ga_UL_anb_piper` | Áine | Tír Chonaill |

## Tests

```sh
python3 -m unittest -v
```

The suite has 36 tests and covers:

- IPA across all three dialects for vowels, digraphs, lenition, eclipsis,
  consonant clusters, verbal endings (`-faidh`, `-fadh`), stress, epenthesis,
  compounds and phrases;
- the trace: token alignment, absorbed chunks, rule coverage (every rule must
  fire on at least one of its own examples, and every applied rule must exist),
  and that spelling rules always show the chunks they explain;
- input normalisation and error handling;
- the HTTP API (`/`, `/api/rules`, `/api/pronounce`, `/api/audio`, `/api/health`),
  with the ABAIR network call mocked, including success, 502, 400 and disabled
  modes;
- ABAIR response caching and rejection of malformed audio;
- the command-line interface.

The live ABAIR call is the one thing the offline suite does not exercise; it
was verified manually against `synthesis.abair.ie` while building. To check the
audio path yourself, run `python3 focal.py` and press Play, or:

```sh
curl -sS -o /tmp/focal.wav 'http://127.0.0.1:8765/api/audio?text=Gaeilge&dialect=connacht'
file /tmp/focal.wav    # RIFF ... WAVE audio ... 22050 Hz
```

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
- Some forms are lexically irregular or depend on grammar and context
  (for example verb endings before pronouns, `bheadh`, or the short `eo` of
  `seo`/`deoch`). Focal handles the common patterns and a small exception list;
  unusual words, agglutinated forms and dialect idioms may need a dictionary.
- The English-language rule summaries are written to be read alongside the
  examples; where a summary and the engine disagree, that is a bug — please
  treat it as one and add a test.

Rule sources:

- Wikipedia, [Irish orthography](https://en.wikipedia.org/wiki/Irish_orthography)
  (spelling-to-sound tables, dialect notes and examples) and
  [Irish phonology](https://en.wikipedia.org/wiki/Irish_phonology) (stress,
  sonorants, epenthesis, dialect vowel systems).
- Foras na Gaeilge, *Foclóir Póca Pronunciation Guide* (core-dialect transcription).
- The Christian Brothers, *Aids to the Pronunciation of Irish* (dialect comparison
  of digraphs and lenited consonants).
- [ABAIR](https://www.abair.ie), Trinity College Dublin, for speech synthesis.

## Project layout

| Path | What it is |
| --- | --- |
| `focal.py` | The whole app: rules, pronunciation engine, HTTP server, ABAIR proxy, embedded frontend and CLI. |
| `test_focal.py` | `unittest` suite for the engine, API, audio proxy and CLI. |
| `install.sh` | Idempotent symlink installer for `$HOME/bin/focal`. |
| `AGENTS.md` | Working notes and house rules for anyone changing the repo. |
| `README.md` | This file. |
| `LICENSE` | MIT License for the code and original documentation. |
| `NOTICE` | Attribution and licensing notice, including CC BY-SA 4.0 for rule summaries adapted from Wikipedia. |

## AI assistance

Built with AI assistance: Claude Code (DeepSeek Flash model). The pronunciation
rules were checked against the published sources above and pinned down with
the test suite; any remaining mistakes are the maintainers' to fix.

## Licensing and attribution

- **Code, tests, install script, frontend and original documentation:** MIT — see
  [LICENSE](LICENSE).
- **Rule catalogue:** the English rule summaries in `RULES` adapt facts,
  organisation and examples from Wikipedia's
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

## License

Code and original documentation: MIT — see [LICENSE](LICENSE). Rule summaries
adapted from Wikipedia: CC BY-SA 4.0 — see [NOTICE](NOTICE).
