#!/usr/bin/env python3
"""Focal — Irish pronunciation, explained.

A self-contained, rule-based Irish grapheme-to-phoneme web app.
Run ``python3 focal.py`` and open http://127.0.0.1:8765.

The pronunciation engine models the three main dialects (Connacht, Munster,
Ulster) with a transparent rule trace. Audio, when available, is synthesised
by ABAIR (Trinity College Dublin) and proxied through the local server.
"""
from __future__ import annotations

import argparse
import base64
import json
import os
import webbrowser
import re
import sys
import threading
import urllib.error
import urllib.parse
import urllib.request
from collections import OrderedDict
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

# --------------------------------------------------------------------------
# Orthographic helpers
# --------------------------------------------------------------------------
VOWELS = set("aeiouáéíóú")
SLENDER_VOWELS = set("eiéí")
BROAD_VOWELS = set("aáoóuú")
FADA = set("áéíóú")
LONG_VOWEL = {"á": "aː", "é": "eː", "í": "iː", "ó": "oː", "ú": "uː"}
DOTTED_LENITION = {
    "ḃ": "bh", "ċ": "ch", "ḋ": "dh", "ḟ": "fh", "ġ": "gh",
    "ṁ": "mh", "ṗ": "ph", "ṡ": "sh", "ṫ": "th",
}

DIALECTS = OrderedDict([
    ("connacht", {
        "label": "Connacht",
        "ga": "Cúige Chonnacht",
        "region": "Conamara / Mayo",
        "voice": "ga_CO_snc_piper",
        "speaker": "Sibéal",
        "blurb": "Stress on the first syllable. ao is /iː/; word-final -adh is a light /ə/.",
    }),
    ("munster", {
        "label": "Munster",
        "ga": "Cúige Mumhan",
        "region": "Corca Dhuibhne / An Rinn",
        "voice": "ga_MU_nnc_piper",
        "speaker": "Neasa",
        "blurb": "Long vowels pull stress rightwards. ao is /eː/; broad bh/mh is /vˠ/.",
    }),
    ("ulster", {
        "label": "Ulster",
        "ga": "Cúige Uladh",
        "region": "Tír Chonaill",
        "voice": "ga_UL_anb_piper",
        "speaker": "Áine",
        "blurb": "First-syllable stress. Short vowels stay short before ll/nn; word-final -adh is /uː/.",
    }),
])
DEFAULT_DIALECT = "connacht"

# Words whose lexical stress falls on the second syllable in every dialect.
LATE_STRESS_WORDS = {
    "amháin", "tobac", "aréir", "arís", "amach", "abhaile", "amárach",
    "aniar", "anoir", "anall", "anonn", "anuas", "inniu", "inné", "isteach",
    "anseo", "ansin", "anois", "amáireach", "abhus",
}
# eo is short /ɔ/ in these everyday words rather than long /oː/.
EO_SHORT_WORDS = {
    "seo", "anseo", "deoch", "deochanna", "deochraid", "eochair", "eochracha",
}

RULE_CATEGORIES = ["Vowels", "Consonants", "Lenition & eclipsis", "Stress & rhythm"]


def _rule(rid, category, title, summary, examples, dialect_sensitive=False):
    return {
        "id": rid, "category": category, "title": title, "summary": summary,
        "examples": examples, "dialect_sensitive": dialect_sensitive,
    }


RULES = [
    # ---- Vowels -----------------------------------------------------------
    _rule("fada", "Vowels", "The fada makes a vowel long",
          "An acute accent (síneadh fada) lengthens the vowel: á /aː/, é /eː/, í /iː/, ó /oː/, ú /uː/. A fada also wins over unstressed reduction — long vowels stay long in every syllable. Unaccented vowels beside it (as in éa, eá, ái, iú) are usually silent markers of consonant quality.",
          ["bád", "sé", "bí", "bó", "úll"]),
    _rule("long-i-digraph", "Vowels", "aí, oí, uí → /iː/",
          "In these digraphs the fada sits on the second vowel, and the pair is pronounced as a single long /iː/: aí, oí and uí all rhyme with í. Compare ái, ói, úi, where the fada is on the first vowel and it is that vowel which is long.",
          ["maígh", "gutaí", "croí", "buí", "buíon"]),
    _rule("hiatus", "Vowels", "iá, uá, ió, uó → two vowels",
          "A fada on the second vowel after i or u gives two long vowels in separate syllables: iá /iː.aː/, uá /uː.aː/, ió /iː.oː/, uó /uː.oː/. A trailing i is only a slender marker. Two accented vowels in a row (séú) are likewise both pronounced.",
          ["bián", "ruán", "sióg", "cruóg", "séú"]),
    _rule("ao", "Vowels", "ao, aoi → /iː/ or /eː/",
          "ao is always long. In Connacht and Ulster it is /iː/ (naoi, saol, caol); in Munster it shifts to /eː/. The i in aoi is silent.",
          ["caol", "saol", "naoi", "gaoth"], dialect_sensitive=True),
    _rule("ae", "Vowels", "ae, aei → /eː/",
          "ae is a long /eː/ digraph; an i after it is silent and only marks the following consonant as slender. Note that ae counts as a broad vowel for spelling rules, so a consonant right after it is broad (Gaelach), though an i can still make the next consonant slender (Gaeilge).",
          ["Gaeilge", "Gaelach", "Gaeil", "Gael"]),
    _rule("eo", "Vowels", "eo, eoi → /oː/",
          "eo is normally long /oː/, even without a fada (ceol, dreoilín, teolaí). A small set of everyday words keeps a short /ɔ/: seo, anseo, deoch and eochair.",
          ["ceol", "dreoilín", "seo", "deoch", "eochair"]),
    _rule("ia-ua", "Vowels", "ia, ua → /iə/, /uə/",
          "ia and ua are diphthongs: the first element is a short glide [i] or [u] and the stress falls on the second element [ə]. A trailing i (iai, uai) is silent.",
          ["bliain", "Dia", "fuar", "fuair", "fuaim"]),
    _rule("io", "Vowels", "io → /ɪ/ or /ʊ/",
          "Stressed io is /ɪ/ before a coronal consonant (t, d, n, s, l, r, th — fios, bior, cion, giota) and /ʊ/ before a labial or dorsal one (p, b, m, f, c, g, ng — siopa, liom, tiocfaidh, ionga).",
          ["fios", "bior", "giota", "siopa", "liom", "ionga"]),
    _rule("iu", "Vowels", "iu → /ʊ/",
          "iu is a short /ʊ/ (fliuch). Before bh it joins the ubh rule: tiubh is /tʲʊw/.",
          ["fliuch", "tiubh"]),
    _rule("ui", "Vowels", "ui → /ɪ/, /uː/ or /iː/",
          "Stressed ui is usually /ɪ/ (duine, fuinneog, cuid). Before rd, rl or rn it is long /uː/ (tuirne, duirling); before syllable-final ll, nn or word-final m it is /iː/ (coillte, puinn, suim). Unstressed ui reduces to /ə/.",
          ["duine", "fuinneog", "tuirne", "suim", "coillte"], dialect_sensitive=True),
    _rule("oi", "Vowels", "oi → /ɛ/, /ɔ/, /ɪ/ or /oː/",
          "Stressed oi is usually /ɛ/ (scoil, troid, oibre). It is /oː/ before rd, rl, rn, rr (coirnéal); /ɪ/ next to m or n (gloine, roimh, anois); /ɔ/ before r + consonant, s/ʃ or cht (cois, goirt, boichte); /əi/ (or /iː/ in Munster, /ɔ/ in Ulster) before syllable-final ll; and /iː/ (or /ɪ/ in Ulster) before syllable-final nn or -m. Unstressed oi is /ə/.",
          ["scoil", "troid", "coirnéal", "gloine", "anois", "cois", "coill"], dialect_sensitive=True),
    _rule("ei", "Vowels", "ei → /ɛ/, /eː/ or /ɪ/",
          "Stressed ei is usually /ɛ/ (ceist). Before rd, rl, rn or rr it is long /eː/ (ceird, eirleach). Before m, mh or n it is /ɪ/ (creimeadh, sceimhle, seinm). Before word-final m it is /iː/ in Connacht and Ulster but /əi/ in Munster (greim).",
          ["ceist", "ceird", "creimeadh", "greim"], dialect_sensitive=True),
    _rule("ai-ea", "Vowels", "ai, ea → /a/ (or /aː/ before r + consonant)",
          "Stressed ai and ea are short /a/ (baile, bean, leathan, ceist has ei). Before rd, rl, rn or rr they lengthen to /aː/ (airde, bearna, ceird). Before ll, nn or m the result depends on dialect — see the next rule.",
          ["baile", "bean", "leathan", "airde", "bearna"]),
    _rule("short-vowels", "Vowels", "Short vowels: a, e, i, o, u",
          "The short vowels are a /a/, e /ɛ/, i /ɪ/, o /ɔ/, u /ʊ/. Two contextual shifts: stressed o is /ʊ/ before n or m in the next syllable (conradh, cromóg), and stressed e is /ɪ/ before m, mh or n (as with ei).",
          ["bac", "te", "pic", "post", "dubh", "conradh", "cromóg"]),
    _rule("lengthening-r", "Vowels", "Lengthening before rd, rl, rn, rr",
          "A short vowel followed by rd, rl, rn or rr lengthens: a → /aː/, e → /eː/, o → /oː/, u → /uː/ (garda, orlach, bord, burla). A vowel already marked with a fada stays long regardless.",
          ["garda", "bord", "orlach", "burla", "murnán"]),
    _rule("ll-nn-lengthening", "Vowels", "a, ea, o before syllable-final ll, nn, m, ng",
          "This is where the dialects part ways. Connacht lengthens: ea/a → /aː/, o → /uː/ before nn/m/ng and /əu/ before ll. Munster diphthongises to /əu/ (and keeps /uː/ before ng). Ulster leaves a short (a → /a/, o → /ɔ/) except ea before nn, which fronts to /iː/. Compare ceann, mall, poll, trom, long, fonn.",
          ["ceann", "mall", "feanntach", "poll", "trom", "long"], dialect_sensitive=True),
    _rule("i-before-ll-nn-m", "Vowels", "i → /iː/ before syllable-final ll, nn or -m",
          "Stressed i lengthens to /iː/ before syllable-final ll or nn, or word-final m: cill, cinnte, im. Before a vowel or other consonants it stays short /ɪ/ (pic, ifreann, imeacht).",
          ["cill", "cinnte", "im", "pic", "imeacht"]),
    _rule("unstressed-reduction", "Vowels", "Unstressed short vowels become /ə/",
          "Every short vowel (a, e, i, o, u, ea, ai, oi, ui …) in an unstressed syllable reduces to a light schwa /ə/: míle, agus, obair, Domhnach, Gaeilge. Long vowels and the special word-final endings keep their length.",
          ["míle", "agus", "obair", "Domhnach", "Gaeilge"]),
    _rule("abh-amh", "Vowels", "abh, eabh, amh, eamh → /əu/ (or /oː/ in Ulster)",
          "A short a/ea before bh or mh becomes the diphthong /əu/ (roughly ‘ow’), and a short vowel immediately after the bh/mh is swallowed into the same syllable: leabhar, leabhair, Samhain, abhainn, Feabhra, samhradh. In Ulster, -abh- is commonly a long /oː/. If the next vowel is itself long or accented, it is not swallowed (gabháil keeps its /aː/).",
          ["leabhar", "leabhair", "Samhain", "samhradh", "Feabhra", "abhainn"], dialect_sensitive=True),
    _rule("omh-umh", "Vowels", "omh → /oː/, umh → /uː/",
          "o or u before mh lengthens, and the mh itself is silent: Domhnach /ˈd̪ˠoː.nˠəx/, comhar /koːɾˠ/, domhain /d̪ˠoːnʲ/, Mumhan /mˠuːnˠ/, cumhra /ˈkuː.ɾˠə/, ciumhais /cuːʃ/. A short vowel directly after the mh (as in comhar, Mumhan, ciumhais) belongs to the same syllable.",
          ["Domhnach", "comhar", "domhain", "Mumhan", "cumhra", "ciumhais"]),
    _rule("odh-ogh-obh", "Vowels", "obh, odh, ogh → /əu/",
          "For short o (not ó or oi), obh, odh and ogh give /əu/ — like abh: bodhar, doghra, lobhra, obair has a single b. A following short vowel right after the digraph is absorbed (bodhar /bˠəuɾˠ/).",
          ["bodhar", "doghra", "lobhra"]),
    _rule("adh-agh", "Vowels", "Stressed adh, agh, aidh, aigh → /əi/",
          "In a stressed syllable these spellings are the diphthong /əi/ (roughly ‘eye’ with a schwa start): adharc, adhairt, aghaidh, meadhg, aidhleann. The vowel after the dh/gh is only a marker and is absorbed; a final -idh is part of the same sound (aghaidh).",
          ["adharc", "adhairt", "aghaidh", "meadhg"]),
    _rule("idh-igh", "Vowels", "idh, igh, uidh, uigh → /iː/; unstressed -aidh/-aigh → /iː/",
          "After i or ui (without a fada), dh/gh is silent and the vowel is long /iː/: nigh, ligh, guigh, tuillidh. Unstressed -aidh, -aigh, -idh, -igh at the end of a word also give /iː/: bacaigh, cleachtaidh. (Before a following pronoun these endings can reduce to /ə/.)",
          ["nigh", "ligh", "guigh", "bacaigh", "tuillidh"]),
    _rule("eidh-eigh", "Vowels", "eidh, eigh, oidh, oigh → /əi/",
          "ei/oi followed by dh or gh is the diphthong /əi/: feidhm /fʲəimʲ/, leigheas, oidhre, oigheann. A short vowel directly after the digraph joins the same syllable (oigheann).",
          ["feidhm", "leigheas", "oidhre", "oigheann"]),
    _rule("ubh", "Vowels", "ubh, iubh → /ʊw/",
          "A short u/i before bh stays short and the bh is vocalised to /w/ (or /vˠ/ according to dialect): dubh, ubh, tiubh. Compare the long /uː/ of umh.",
          ["dubh", "ubh", "tiubh"]),
    _rule("adh-unstressed", "Vowels", "Unstressed -adh, -eadh → /ə/ (Ulster /uː/)",
          "The verbal-noun and past-participle ending -adh/-eadh is unstressed. In Connacht and Munster it is a plain /ə/ (briseadh, margadh, samhradh); in Ulster it is /uː/. The d and h are not pronounced separately. After a verbal f (conditional -fadh) Connacht and Munster keep a final /x/: dhófadh /ˈɣoː.həx/; Ulster has /ə/.",
          ["briseadh", "margadh", "samhradh"], dialect_sensitive=True),
    _rule("unstressed-amh", "Vowels", "Unstressed -amh, -eamh → /əw/, /əvˠ/ or /uː/",
          "The ending -amh/-eamh is weak. Connacht finishes with /əw/ (déanamh, creideamh); Munster voices the broad mh to /əvˠ/; Ulster drops to a long /uː/.",
          ["déanamh", "creideamh", "acadamh"], dialect_sensitive=True),

    # ---- Consonants -------------------------------------------------------
    _rule("consonant-quality", "Consonants", "Broad and slender consonants",
          "Every consonant (except h) has a broad and a slender form, written with ˠ and ʲ in IPA. A consonant next to a slender vowel (e, é, i, í) is slender — the tongue is raised towards the palate; next to a broad vowel (a, á, o, ó, u, ú) it is broad — velarised. When the two sides disagree, the following vowel wins. This is the rule ‘caol le caol agus leathan le leathan’: bó /bˠoː/ vs beo /bʲoː/, bád /bˠaːd̪ˠ/ vs báid /bˠaːdʲ/.",
          ["bó", "beo", "bád", "báid", "cáis", "mac", "dearg", "geata"]),
    _rule("fortis-l-n", "Consonants", "l and n: fortis and lenis",
          "Irish has four l-sounds and four n-sounds. A single l/n after a vowel is the lenis l /lˠ, lʲ/ or n /nˠ, nʲ/ (béal, cailín, siúil); word-initially (and in ll, nn) it is the tenser fortis l̪ˠ/l̠ʲ, n̪ˠ/n̠ʲ (luí, naoi, poll, ceann, coill, tinneas).",
          ["béal", "luí", "poll", "ceann", "coill", "naoi"]),
    _rule("r-broad", "Consonants", "r is broad before d, h, l, n, r, s, t — and in rr",
          "Although slender by spelling, r is pronounced broad /ɾˠ/ before d, h, l, n, r, s or t (airde, ceird, goirt, oirthear, tuirne) and after s in a cluster (sreang). Written rr is always broad /ɾˠ/ and lengthens the preceding vowel (carr, fearr). Elsewhere r is slender /ɾʲ/ next to slender vowels (tirim, fuair, obair).",
          ["airde", "ceird", "goirt", "sreang", "carr", "obair"]),
    _rule("n-after-consonant", "Consonants", "Initial cn, gn, mn → /ɾˠ/ or /ɾʲ/",
          "In a word-initial cluster after a consonant other than s, n is pronounced like r: cn → /kɾ/ (cnoc, cnaipe), gn → /ɟɾʲ/ (gnéas), mn → /mɾ/ (mná). After s it stays n. The cluster takes its broad or slender colour from the following vowel.",
          ["cnoc", "cnaipe", "gnéas", "mná"]),
    _rule("nc-ng", "Consonants", "nc → /ŋk/, /ɲc/; non-initial ng → /ŋɡ/, /ɲɟ/",
          "n before c is a velar nasal: ancaire /ˈaŋkəɾʲə/, rinc /ɾˠɪɲc/. Inside a word ng is pronounced /ŋɡ/ or /ɲɟ/ (long, teanga, cuing); at the very start it is the eclipsis of g, so only /ŋ/ or /ɲ/ is heard (ngasúr, ngeata).",
          ["ancaire", "rinc", "long", "teanga", "cuing"]),
    _rule("s-clusters", "Consonants", "s before slender f, m, p, r stays broad",
          "Spelling says slender, but s keeps its broad /sˠ/ before f, m, p or r: sféar, speal, sméar, sreang. Before other slender consonants it is /ʃ/: scéal, seán, sibh.",
          ["sféar", "speal", "sméar", "sreang", "scéal"]),
    _rule("loan-letters", "Consonants", "Loanword letters: j, k, q, v, w, x, y, z",
          "These letters occur mainly in borrowings and names. j = /dʒ/, k = /k~c/, q = /k/, v = /w/ or /vʲ/, w = /w/, y = /j/, z = /zˠ~ʒ/. Initial x is /z/ (xileafón); elsewhere x is /ks/.",
          ["jab", "vóta", "veidhlín", "zú", "xileafón"]),

    # ---- Lenition & eclipsis ---------------------------------------------
    _rule("eclipsis", "Lenition & eclipsis", "Eclipsis: bp, dt, gc, mb, nd, ng, bhf, ts",
          "An eclipsis pair at the start of a word makes only one sound. bp, dt and gc are pronounced as a voiced b, d, g (bpoll /bˠəul̪ˠ/, dtír /dʲiːɾʲ/, gceist /ɟɛʃtʲ/). In mb, nd and ng the nasal is pronounced and the stop is silent (mbéal /mʲeːlˠ/, ndorn /n̪ˠoːɾˠnˠ/, ngasúr /ˈŋa.sˠuːɾˠ/). bhf is pronounced like bh (bhfuil /wɪlʲ/), and ts, used after an with a mutated s, is pronounced like t (tsolais /ˈt̪ˠɔ.lˠəʃ/).",
          ["bpoll", "dtír", "gceist", "mbéal", "ndorn", "ngasúr", "bhfuil", "tsolais"]),
    _rule("lenition-bh-mh", "Lenition & eclipsis", "Lenited bh, mh",
          "Slender bh/mh is /vʲ/ (bhí, sibh, nimh, uimhir). Broad bh/mh is /w/ in Connacht and Ulster (bhain, mhór, lámha) and /vˠ/ in Munster (bhí is slender; bhain, ábhar, lámha become /vˠ/). After a short stressed a/e/o/u it often joins the preceding vowel — see the abh, omh, odh and ubh rules.",
          ["bhain", "bhí", "mhór", "lámha", "sibh", "uimhir"], dialect_sensitive=True),
    _rule("lenition-ch", "Lenition & eclipsis", "ch → /x/ or /ç/",
          "Broad ch is /x/ (cháis, taoiseach, loch); slender ch is /ç/ (cheist, deich, oíche). Before t, slender ch hardens to /x/: boichte /ˈbˠɔxtʲə/.",
          ["cháis", "cheist", "deich", "oíche", "boichte", "taoiseach"]),
    _rule("lenition-dh-gh", "Lenition & eclipsis", "Lenited dh, gh",
          "At the start of a word: broad dh/gh is /ɣ/ (dhorn, ghasúr), slender is /j/ (dhearg, gheata). Inside a word the digraph is usually silent after a broad vowel (ádh, Eoghan) and /j/ after a slender one (fáidh, dóigh). Between vowels it usually fuses with the preceding vowel (aghaidh, leigheas).",
          ["dhorn", "dhearg", "gheata", "ádh", "fáidh", "dóigh", "Eoghan"]),
    _rule("lenition-fh", "Lenition & eclipsis", "fh is silent",
          "Lenited f has no sound at all: fhuinneog /ˈɪn̠ʲoːɡ/, fhíon /iːnˠ/, bhfuil /wɪlʲ/ (the f in bhf is silent too).",
          ["fhuinneog", "fhíon", "bhfuil"]),
    _rule("lenition-sh", "Lenition & eclipsis", "sh → /h/",
          "Lenited s is pronounced /h/ and never palatalised: shiúil /huːlʲ/, Shasana /ˈhasˠənˠə/.",
          ["shiúil", "Shasana"]),
    _rule("lenition-ph", "Lenition & eclipsis", "ph → /fˠ/ or /fʲ/",
          "Lenited p is /f/, broad or slender to match its neighbours: pholl /fˠoːl̪ˠ/, phríosún /ˈfʲɾʲiːsˠuːnˠ/.",
          ["pholl", "phríosún"]),
    _rule("lenition-th", "Lenition & eclipsis", "th → /h/, or silent at the end",
          "th is /h/ normally (athair, ith, coinnithe). At the end of a word after a long vowel or diphthong it is silent: bláth /bˠlˠaː/, cliath /clʲiə/, gaoth /ɡiː/. After a short vowel it is still /h/: ith /ɪh/.",
          ["athair", "ith", "bláth", "cliath", "gaoth"]),
    _rule("interior-dt", "Lenition & eclipsis", "dt inside a word → /t/",
          "The eclipsis dt is only voiced at the start of a word. Inside a word d is silent and t is voiceless: greadta /ˈɟɾʲat̪ˠə/, goidte /ˈɡɛtʲə/.",
          ["greadta", "goidte"]),
    _rule("verbal-f", "Consonants", "f in verb endings → /h/",
          "In the future and conditional endings the f is pronounced /h/, not /f/: déanfaidh /ˈdʲeːnˠ.hiː/, déarfaidh /ˈdʲeːɾˠ.hiː/, déanfaimid, déanfar. In Connacht and Munster the conditional ending -fadh keeps a final /x/ — dhófadh /ˈɣoː.həx/; in Ulster it is usually just /ə/.",
          ["déanfaidh", "déarfaidh", "dhófadh", "déanfaimid", "déanfar"], dialect_sensitive=True),

    # ---- Stress & rhythm --------------------------------------------------
    _rule("stress-first", "Stress & rhythm", "Stress on the first syllable",
          "In Connacht and Ulster the first syllable of a word normally carries the main stress, marked ˈ before that syllable in IPA. Long vowels in later syllables keep their length but are not stressed: Gaeilge, leathan, samhradh, fuinneog, cailín.",
          ["Gaeilge", "leathan", "samhradh", "fuinneog", "cailín"]),
    _rule("stress-munster", "Stress & rhythm", "Munster stress moves rightwards",
          "In Munster a long vowel or diphthong in the second or third syllable attracts the stress away from the first: cailín /kaˈlʲiːnʲ/, bádóir /bˠaːˈd̪ˠoːɾʲ/, fuinneog /fˠɪˈn̠ʲoːɡ/, cruóg /kɾˠuˈoːɡ/. The a of a final -ach also takes stress when the preceding vowel is short: bacach /bˠəˈkax/ (but Gaelach keeps first-syllable stress because ae is long).",
          ["cailín", "bádóir", "fuinneog", "cruóg", "bacach", "Gaelach"], dialect_sensitive=True),
    _rule("stress-late", "Stress & rhythm", "Everyday words stressed on the second syllable",
          "A small set of adverbs and loanwords break the first-syllable rule in every dialect: amháin /əˈwaːnʲ/, tobac /təˈbak/, amach, abhaile, amárach, arís, inniu, inné, isteach, anseo.",
          ["amháin", "tobac", "amach", "abhaile", "amárach", "inniu"]),
    _rule("epenthesis", "Stress & rhythm", "Epenthetic vowel (svarabhakti)",
          "In a one- or two-syllable word, an unwritten /ə/ is inserted between a sonorant (l, n, r) and a following labial or dorsal consonant (b, bh, ch, f, g, m, mh) after a short vowel: gorm /ˈɡɔɾˠəmˠ/, dearg /ˈdʲaɾˠəɡ/, dorcha /ˈd̪ˠɔɾˠəxə/, ainm /ˈanʲəmʲ/, leanbh /ˈlʲanˠəw/, marbh /mˠaɾˠəw/, airgead /ˈaɾʲəɟəd̪ˠ/. It is blocked before voiceless stops and after long vowels or diphthongs (bord, téarma).",
          ["gorm", "dearg", "dorcha", "ainm", "leanbh", "marbh", "airgead"]),
    _rule("compound-stress", "Stress & rhythm", "Compound stress",
          "In a hyphenated compound the final element normally takes the main stress and the earlier element a secondary stress (marked ˌ) if it has more than one syllable: an-mhaith /anˠ ˈwah/, mór-roinn /mˠoːɾˠ ˈɾˠiːnʲ/. A monosyllabic first element is left unmarked.",
          ["an-mhaith", "ró-mhór"]),
]
RULES_BY_ID = {r["id"]: r for r in RULES}


class PronunciationError(ValueError):
    """Raised for input that cannot be pronounced."""


# --------------------------------------------------------------------------
# Text normalisation
# --------------------------------------------------------------------------
def normalize_text(text: str) -> str:
    """Lower-case, tidy punctuation and expand dotted lenition (ḃ → bh)."""
    if not isinstance(text, str):
        raise PronunciationError("Give me a word to pronounce.")
    s = text.strip().lower()
    s = s.replace("’", "'").replace("‘", "'").replace("`", "'")
    for dotted, plain in DOTTED_LENITION.items():
        s = s.replace(dotted, plain)
    # Strip surrounding punctuation but keep internal hyphens/spaces.
    s = s.strip(" \t\r\n.,!?;:\"()[]{}")
    s = re.sub(r"\s+", " ", s)
    # Apostrophes elide sounds; dropping them lets the joined spelling speak.
    return s.replace("'", "")


def validate_normalized(s: str) -> None:
    if not s:
        raise PronunciationError("Type an Irish word to hear how it is said.")
    if len(s) > 80:
        raise PronunciationError("That is a bit long — try a single word or a short phrase.")
    if not re.fullmatch(r"[a-záéíóú]+(?:[-\s]+[a-záéíóú]+)*", s):
        raise PronunciationError(
            "I can read Irish letters a–z and vowels with fadas (á é í ó ú), plus hyphens and spaces."
        )


# --------------------------------------------------------------------------
# Runs and small helpers
# --------------------------------------------------------------------------
class Run:
    __slots__ = ("kind", "text", "start", "end")

    def __init__(self, kind, text, start, end):
        self.kind = kind      # 'V' or 'C'
        self.text = text
        self.start = start
        self.end = end


def split_runs(word: str):
    runs = []
    i, n = 0, len(word)
    while i < n:
        kind = "V" if word[i] in VOWELS else "C"
        j = i + 1
        while j < n and (("V" if word[j] in VOWELS else "C") == kind):
            j += 1
        runs.append(Run(kind, word[i:j], i, j))
        i = j
    return runs


def _vowel_run_long(run: str) -> bool:
    """Could this vowel run carry a long vowel or diphthong on its own?"""
    if any(c in FADA for c in run):
        return True
    return any(p in run for p in ("ao", "ae", "eo", "ia", "ua"))


def _quality_at(word: str, pos: int) -> str:
    """Broad ('B') or slender ('S') quality for a consonant at ``pos``."""
    left = None
    j = pos - 1
    while j >= 0:
        c = word[j]
        if c in VOWELS:
            # ae is a long digraph, but leaves a following consonant broad
            if c == "e" and j - 1 >= 0 and word[j - 1] == "a":
                left = "B"
            else:
                left = "S" if c in SLENDER_VOWELS else "B"
            break
        j -= 1
    right = None
    j = pos + 1
    while j < len(word):
        c = word[j]
        if c in VOWELS:
            right = "S" if c in SLENDER_VOWELS else "B"
            break
        j += 1
    if left and right:
        return left if left == right else right   # the following vowel wins
    return left or right or "B"


def _vowel_exists_before(word: str, pos: int) -> bool:
    return any(c in VOWELS for c in word[:pos])


def _r_is_broad(word: str, pos: int) -> bool:
    nxt = word[pos + 1] if pos + 1 < len(word) else ""
    if nxt and nxt in "dhlnrst":
        return True
    if pos > 0 and word[pos - 1] == "s":
        return True
    return False


def _preceding_vowel_long(word: str, pos: int) -> bool:
    j = pos - 1
    if j < 0 or word[j] not in VOWELS:
        return False
    while j >= 0 and word[j] in VOWELS:
        j -= 1
    run = word[j + 1:pos]
    if any(c in FADA for c in run):
        return True
    return any(p in run for p in ("ao", "ae", "eo", "ia", "ua"))


VERBAL_F_ENDINGS = (
    "faidh", "fidh", "fadh", "faimid", "faimis", "faimís", "fainn",
    "fimis", "fidís", "fidis", "faí", "fá", "far",
)


def _is_verbal_f(word: str, pos: int) -> bool:
    """True for the f of future/conditional endings (-faidh, -fadh, -far...)."""
    if word[pos] != "f" or pos == 0:
        return False
    for ending in VERBAL_F_ENDINGS:
        if word.endswith(ending) and pos == len(word) - len(ending):
            return True
    return False


def _tok(text, ipa, rule, kind="consonant"):
    return {
        "text": text, "ipa": ipa, "rule": rule,
        "rules": [rule] if rule else [], "kind": kind,
        "silent": ipa == "",
    }


# --------------------------------------------------------------------------
# Consonants
# --------------------------------------------------------------------------
def parse_consonants(word: str, run: Run, start: int, dialect: str):
    """Turn the unconsumed tail of a consonant run into tokens."""
    text = run.text
    tokens = []
    k = start
    n = len(text)
    while k < n:
        ch = text[k]
        pos = run.start + k

        # Word-initial eclipsis and the particle-driven ts- spelling.
        if pos == 0:
            if text.startswith("bhf", k):
                q = _quality_at(word, pos)
                ipa = ("vˠ" if dialect == "munster" else "w") if q == "B" else "vʲ"
                tokens.append(_tok("bhf", ipa, "eclipsis"))
                k += 3
                continue
            ecl = {
                "bp": ("bˠ", "bʲ"), "dt": ("d̪ˠ", "dʲ"), "gc": ("ɡ", "ɟ"),
                "mb": ("mˠ", "mʲ"), "nd": ("n̪ˠ", "n̠ʲ"), "ng": ("ŋ", "ɲ"),
                "ts": ("t̪ˠ", "tʲ"),
            }
            pair = text[k:k + 2]
            if pair in ecl:
                q = _quality_at(word, pos)
                b, s = ecl[pair]
                tokens.append(_tok(pair, b if q == "B" else s, "eclipsis"))
                k += 2
                continue

        # dt inside a word is voiceless: greadta, goidte.
        if pos > 0 and text.startswith("dt", k):
            q = _quality_at(word, pos)
            tokens.append(_tok("dt", "t̪ˠ" if q == "B" else "tʲ", "interior-dt"))
            k += 2
            continue

        # Lenited digraphs (bh, ch, dh, fh, gh, mh, ph, sh, th).
        if k + 1 < n and text[k + 1] == "h" and ch in "bcdfgmnpst":
            pair = ch + "h"
            q = _quality_at(word, pos)
            if pair == "ch":
                after_t = pos + 2 < len(word) and word[pos + 2] == "t"
                ipa = "x" if (q == "B" or after_t) else "ç"
                tokens.append(_tok(pair, ipa, "lenition-ch"))
            elif pair in ("bh", "mh"):
                if q == "S":
                    ipa = "vʲ"
                else:
                    ipa = "vˠ" if dialect == "munster" else "w"
                tokens.append(_tok(pair, ipa, "lenition-bh-mh"))
            elif pair in ("dh", "gh"):
                initial = pos == 0
                if q == "B":
                    ipa = "ɣ" if initial else ""
                else:
                    ipa = "j"
                tokens.append(_tok(pair, ipa, "lenition-dh-gh"))
            elif pair == "fh":
                tokens.append(_tok(pair, "", "lenition-fh"))
            elif pair == "ph":
                tokens.append(_tok(pair, "fˠ" if q == "B" else "fʲ", "lenition-ph"))
            elif pair == "sh":
                tokens.append(_tok(pair, "h", "lenition-sh"))
            elif pair == "th":
                if pos + 2 == len(word) and _preceding_vowel_long(word, pos):
                    ipa = ""
                else:
                    ipa = "h"
                tokens.append(_tok(pair, ipa, "lenition-th"))
            else:
                # bb/mh style pairs never reach here; fall back to single ch.
                tokens.append(_tok(ch, _single_consonant(word, pos, ch, dialect), "consonant-quality"))
                k += 1
                continue
            k += 2
            continue

        # f in verb endings is pronounced /h/ (déanfaidh, dhófadh, déanfar).
        if ch == "f" and _is_verbal_f(word, pos):
            tokens.append(_tok("f", "h", "verbal-f"))
            k += 1
            continue

        # Doubled sonorants: ll, nn, rr.
        if k + 1 < n and text[k + 1] == ch and ch in "lnr":
            q = _quality_at(word, pos)
            if ch == "l":
                ipa = "l̪ˠ" if q == "B" else "l̠ʲ"
                tokens.append(_tok("ll", ipa, "fortis-l-n"))
            elif ch == "n":
                ipa = "n̪ˠ" if q == "B" else "n̠ʲ"
                tokens.append(_tok("nn", ipa, "fortis-l-n"))
            else:
                tokens.append(_tok("rr", "ɾˠ", "r-broad"))
            k += 2
            continue

        # n before g or c: ng → /ŋ(ɡ)/, /ɲ(ɟ)/; nc → /ŋk/, /ɲc/.
        if ch == "n" and k + 1 < n and text[k + 1] in "gc":
            q = _quality_at(word, pos)
            ipa = "ŋ" if q == "B" else "ɲ"
            tokens.append(_tok("n", ipa, "nc-ng"))
            k += 1
            continue

        # Initial clusters cn, gn, mn (after a consonant other than s).
        if (ch == "n" and pos > 0 and not _vowel_exists_before(word, pos)
                and word[pos - 1] not in "s" and word[pos - 1] not in VOWELS):
            q = _quality_at(word, pos)
            tokens.append(_tok("n", "ɾˠ" if q == "B" else "ɾʲ", "n-after-consonant"))
            k += 1
            continue

        # Doubled consonants in loans (not ll/nn/rr): pronounce once.
        if k + 1 < n and text[k + 1] == ch and ch in "bcdfgmpstvz":
            ipa, rule = _single_consonant(word, pos, ch, dialect, with_rule=True)
            tokens.append(_tok(ch + ch, ipa, rule))
            k += 2
            continue

        ipa, rule = _single_consonant(word, pos, ch, dialect, with_rule=True)
        if ipa is None:
            # Unknown letter — keep it visible but silent rather than crash.
            tokens.append(_tok(ch, "", "loan-letters"))
        else:
            tokens.append(_tok(ch, ipa, rule))
        k += 1
    return tokens


def _single_consonant(word: str, pos: int, ch: str, dialect: str, with_rule: bool = False):
    q = _quality_at(word, pos)
    rule = "consonant-quality"
    if ch == "b":
        ipa = "bˠ" if q == "B" else "bʲ"
    elif ch == "c":
        ipa = "k" if q == "B" else "c"
    elif ch == "d":
        ipa = "d̪ˠ" if q == "B" else "dʲ"
    elif ch == "f":
        ipa = "fˠ" if q == "B" else "fʲ"
    elif ch == "g":
        ipa = "ɡ" if q == "B" else "ɟ"
    elif ch == "h":
        ipa = "h"
    elif ch == "l":
        if not _vowel_exists_before(word, pos):   # word-initial or after a consonant
            ipa = "l̪ˠ" if q == "B" else "l̠ʲ"
            rule = "fortis-l-n"
        else:
            ipa = "lˠ" if q == "B" else "lʲ"
    elif ch == "m":
        ipa = "mˠ" if q == "B" else "mʲ"
    elif ch == "p":
        ipa = "pˠ" if q == "B" else "pʲ"
    elif ch == "r":
        if q == "B" or _r_is_broad(word, pos):
            ipa = "ɾˠ"
            rule = "r-broad"
        else:
            ipa = "ɾʲ"
    elif ch == "s":
        nxt = word[pos + 1] if pos + 1 < len(word) else ""
        if q == "S":
            if nxt and nxt in "fmpr":
                ipa = "sˠ"
                rule = "s-clusters"
            else:
                ipa = "ʃ"
        else:
            ipa = "sˠ"
    elif ch == "t":
        ipa = "t̪ˠ" if q == "B" else "tʲ"
    elif ch == "n":
        if not _vowel_exists_before(word, pos):
            ipa = "n̪ˠ" if q == "B" else "n̠ʲ"
            rule = "fortis-l-n"
        else:
            ipa = "nˠ" if q == "B" else "nʲ"
    elif ch == "v":
        ipa = "w" if q == "B" else "vʲ"
        rule = "loan-letters"
    elif ch == "z":
        ipa = "zˠ" if q == "B" else "ʒ"
        rule = "loan-letters"
    elif ch == "j":
        ipa = "dʒ"
        rule = "loan-letters"
    elif ch == "k":
        ipa = "k" if q == "B" else "c"
        rule = "loan-letters"
    elif ch == "q":
        ipa = "k"
        rule = "loan-letters"
    elif ch == "w":
        ipa = "w"
        rule = "loan-letters"
    elif ch == "x":
        ipa = "z" if pos == 0 else "ks"
        rule = "loan-letters"
    elif ch == "y":
        ipa = "j"
        rule = "loan-letters"
    else:
        ipa = None
    return (ipa, rule) if with_rule else ipa


# --------------------------------------------------------------------------
# Vowels
# --------------------------------------------------------------------------
def _make_plan(nuclei, tokens, consume_c=0, consume_v_next=None, consume_c_trailing=None):
    return {
        "nuclei": nuclei, "tokens": tokens,
        "consume_c_prefix": consume_c,
        "consume_v_next": consume_v_next,
        "consume_c_trailing": consume_c_trailing,
    }


def _vplan_single(ipa, rule, inherent=False, consume_c=0, consume_v=False,
                  consume_trailing=False, runs=None, r=0, extra_text=""):
    text = extra_text
    consume_v_next = None
    consume_c_trailing = None
    if consume_v and runs is not None:
        consume_v_next = r + 2
        if consume_trailing:
            consume_c_trailing = r + 3
    tok = {
        "text": text, "ipa": ipa, "rule": rule, "rules": [rule],
        "kind": "vowel", "silent": False,
    }
    nuc = {"ipa": ipa, "inherent_long": bool(inherent), "rule": rule, "text": text}
    return _make_plan([nuc], [tok], consume_c, consume_v_next, consume_c_trailing)


def _can_consume_next_vowel(runs, r, nc, dg, allow_trailing=False):
    """Can the short vowel right after a lenited digraph join this nucleus?"""
    if nc != dg:
        return False, False
    if r + 2 >= len(runs) or runs[r + 2].kind != "V":
        return False, False
    nv = runs[r + 2]
    if _vowel_run_long(nv.text):
        return False, False
    trailing = False
    if allow_trailing and r + 3 < len(runs) and runs[r + 3].kind == "C":
        if runs[r + 3].text in ("dh", "gh") and r + 3 == len(runs) - 1:
            trailing = True
    return True, trailing


def compute_vowel_plan(word: str, runs, r: int, dialect: str, flags):
    """Plan the sound(s) of the vowel run at runs[r].

    ``flags`` is None for the provisional pass (everything stressed) or a list
    of booleans, one per nucleus this run produces.
    """
    v = runs[r].text
    nc = runs[r + 1].text if r + 1 < len(runs) and runs[r + 1].kind == "C" else ""
    pc = runs[r - 1].text if r - 1 >= 0 and runs[r - 1].kind == "C" else ""
    nc_end = (r + 1 == len(runs) - 1)
    stressed = flags[0] if flags else True
    dg = nc[:2]

    def consumed_text(consume_v, consume_trailing):
        t = v + nc[:2]
        if consume_v:
            t += runs[r + 2].text
            if consume_trailing:
                t += runs[r + 3].text
        return t

    def special(ipa, rule, inherent, consume_v, consume_trailing=False, consume_c=2):
        return _vplan_single(
            ipa, rule, inherent, consume_c, consume_v, consume_trailing,
            runs=runs, r=r, extra_text=consumed_text(consume_v, consume_trailing),
        )

    # ---- lenited-coda vowel units --------------------------------------
    # umh / iumh → /uː/ (Mumhan, cumhra, ciumhais)
    if dg == "mh" and v in ("u", "iu"):
        cv, _ = _can_consume_next_vowel(runs, r, nc, dg)
        return special("uː", "omh-umh", True, cv)

    # omh → /oː/ (comhar, Domhnach, domhain)
    if dg == "mh" and v == "o" and stressed:
        cv, _ = _can_consume_next_vowel(runs, r, nc, dg)
        return special("oː", "omh-umh", True, cv)

    # ubh / iubh → /ʊw/ (dubh, ubh, tiubh); Munster voices broad bh to /vˠ/
    if dg == "bh" and v in ("u", "iu") and stressed:
        return special("ʊvˠ" if dialect == "munster" else "ʊw", "ubh", False, False)

    # obh / odh / ogh → /əu/ (bodhar, doghra, lobhra)
    if dg in ("bh", "dh", "gh") and v == "o" and stressed:
        cv, ct = _can_consume_next_vowel(runs, r, nc, dg, allow_trailing=True)
        return special("əu", "odh-ogh-obh", True, cv, ct)

    # dh / gh after a short vowel: adh, agh, aidh, aigh, eidh, eigh, oidh,
    # oigh, idh, igh, uidh, uigh.
    if dg in ("dh", "gh") and v in ("a", "ea", "ai", "e", "ei", "oi", "i", "ui", "iu"):
        # A bare word-final -dh/-gh reduces when unstressed, so it must not
        # attract Munster stress during the provisional pass.
        bare_final = (nc == dg and r + 1 == len(runs) - 1)
        if v in ("a", "ea"):
            if stressed:
                ipa, rule, inherent = "əi", "adh-agh", not bare_final
                cv, ct = _can_consume_next_vowel(runs, r, nc, dg, allow_trailing=True)
                return special(ipa, rule, inherent, cv, ct)
            # The conditional ending -fadh keeps a final /x/ in Connacht and
            # Munster (dhófadh /ˈɣoːhəx/); otherwise -adh is a plain schwa.
            if (bare_final and v == "a" and word.endswith("fadh")
                    and pc.endswith("f") and dialect != "ulster"):
                return special("əx", "adh-unstressed", False, False)
            ipa = "uː" if dialect == "ulster" else "ə"
            return special(ipa, "adh-unstressed", ipa == "uː", False)
        if v == "ai":
            if stressed:
                cv, ct = _can_consume_next_vowel(runs, r, nc, dg, allow_trailing=True)
                return special("əi", "adh-agh", not bare_final, cv, ct)
            return special("iː", "idh-igh", False, False)
        if v in ("e", "ei", "oi"):
            if stressed:
                cv, ct = _can_consume_next_vowel(runs, r, nc, dg, allow_trailing=True)
                return special("əi", "eidh-eigh", not bare_final, cv, ct)
            return special("iː", "idh-igh", False, False)
        if v in ("i", "ui", "iu"):
            if stressed:
                cv, ct = _can_consume_next_vowel(runs, r, nc, dg, allow_trailing=True)
                return special("iː", "idh-igh", not bare_final, cv, ct)
            return special("iː", "idh-igh", False, False)

    # abh / eabh / amh / eamh → /əu/ (leabhar, Samhain, abhainn, Feabhra)
    if dg in ("bh", "mh") and v in ("a", "ea"):
        if stressed:
            # If the bh/mh is followed directly by a long/accented vowel
            # (gabháil, comhábhar), the digraph is not a diphthong unit: keep
            # the consonant and let the long vowel have its own syllable.
            followed_by_long_vowel = (
                nc == dg and r + 2 < len(runs) and runs[r + 2].kind == "V"
                and _vowel_run_long(runs[r + 2].text)
            )
            if not followed_by_long_vowel:
                cv, _ = _can_consume_next_vowel(runs, r, nc, dg)
                bare_final = (nc == dg and r + 1 == len(runs) - 1)
                if dg == "bh":
                    ipa = "oː" if dialect == "ulster" else "əu"
                else:
                    ipa = "əu"
                return special(ipa, "abh-amh", not bare_final, cv)
        # Only a final / pre-consonantal -amh/-eamh is an ending. If a vowel
        # follows (amháin, amharc), the mh stays a consonant.
        if dg == "mh" and not (r + 2 < len(runs) and runs[r + 2].kind == "V"):
            ipa = {"connacht": "əw", "munster": "əvˠ", "ulster": "uː"}[dialect]
            return special(ipa, "unstressed-amh", True, False)

    # ---- ordinary vowel runs -------------------------------------------
    return _regular_vowel_plan(word, runs, r, dialect, flags)


def _regular_vowel_plan(word, runs, r, dialect, flags):
    v = runs[r].text
    nc = runs[r + 1].text if r + 1 < len(runs) and runs[r + 1].kind == "C" else ""
    pc = runs[r - 1].text if r - 1 >= 0 and runs[r - 1].kind == "C" else ""
    nc_end = (r + 1 == len(runs) - 1)
    stressed = flags[0] if flags else True

    def single(ipa, rule, inherent=False):
        return _vplan_single(ipa, rule, inherent, runs=runs, r=r, extra_text=v)

    # ---- vowels with a fada --------------------------------------------
    if any(c in FADA for c in v):
        accented = [i for i, c in enumerate(v) if c in FADA]
        if len(accented) >= 2:
            # Two long vowels in a row: both are pronounced (séú).
            nuclei, tokens = [], []
            for idx, pos_in_run in enumerate(accented):
                start = pos_in_run if idx == 0 else pos_in_run
                end = accented[idx + 1] if idx + 1 < len(accented) else len(v)
                text = v[start:end]
                ipa = LONG_VOWEL[v[pos_in_run]]
                rule = "hiatus"
                tokens.append({"text": text, "ipa": ipa, "rule": rule, "rules": [rule],
                               "kind": "vowel", "silent": False})
                nuclei.append({"ipa": ipa, "inherent_long": True, "rule": rule, "text": text})
            return _make_plan(nuclei, tokens)

        # Two long vowels in separate syllables: iá, uá, ió, uó (+ trailing i).
        hiatus = {
            "iá": [("i", "iː"), ("á", "aː")],
            "iái": [("i", "iː"), ("ái", "aː")],
            "uá": [("u", "uː"), ("á", "aː")],
            "uái": [("u", "uː"), ("ái", "aː")],
            "ió": [("i", "iː"), ("ó", "oː")],
            "iói": [("i", "iː"), ("ói", "oː")],
            "uó": [("u", "uː"), ("ó", "oː")],
            "uói": [("u", "uː"), ("ói", "oː")],
        }
        if v in hiatus:
            nuclei, tokens = [], []
            for text, ipa in hiatus[v]:
                rule = "hiatus"
                tokens.append({"text": text, "ipa": ipa, "rule": rule, "rules": [rule],
                               "kind": "vowel", "silent": False})
                nuclei.append({"ipa": ipa, "inherent_long": True, "rule": rule, "text": text})
            return _make_plan(nuclei, tokens)

        acc = accented[0]
        ipa = LONG_VOWEL[v[acc]]
        if v in ("aí", "aío", "oí", "oío", "uí", "uío"):
            rule = "long-i-digraph"
        else:
            rule = "fada"
        return single(ipa, rule, True)

    # ---- unaccented long digraphs and diphthongs ------------------------
    if v in ("ao", "aoi"):
        return single("eː" if dialect == "munster" else "iː", "ao", True)
    if v in ("ae", "aei"):
        return single("eː", "ae", True)
    if v in ("eo", "eoi"):
        if word in EO_SHORT_WORDS:
            return single("ɔ", "eo", False)
        return single("oː", "eo", True)
    if v in ("ia", "iai"):
        return single("iə", "ia-ua", True)
    if v in ("ua", "uai"):
        return single("uə", "ia-ua", True)

    # ---- every remaining unstressed run reduces to schwa -----------------
    if not stressed:
        # A few late-stressed everyday words keep a short /ɪ/ in the prefix.
        if r == 0 and word in ("inniu", "inné", "isteach"):
            return single("ɪ", "short-vowels", False)
        return single("ə", "unstressed-reduction", False)

    # ---- stressed short vowels and their digraphs ------------------------
    def starts_r_cluster():
        return nc.startswith(("rd", "rl", "rn", "rr"))

    def syll_final_double(letters):
        return nc.startswith(letters) and (len(nc) > 2 or nc_end)

    def final_m():
        return nc == "m" and nc_end

    def before_ll_nn_m(vowel):
        """Dialect outcome for a/ea/ai/o before syllable-final ll/nn/m."""
        ll = syll_final_double("ll")
        nn = syll_final_double("nn")
        m = final_m()
        if vowel in ("a", "ai", "ea"):
            if ll or nn or m:
                if vowel == "ea" and dialect == "ulster":
                    return ("iː" if nn else "a"), "ll-nn-lengthening"
                if dialect == "connacht":
                    return "aː", "ll-nn-lengthening"
                if dialect == "munster":
                    return "əu", "ll-nn-lengthening"
                return "a", "ll-nn-lengthening"
            return None
        if vowel == "o":
            if ll:
                return ({"connacht": "əu", "munster": "əu", "ulster": "ɔ"}[dialect],
                        "ll-nn-lengthening")
            if nn or m:
                return ({"connacht": "uː", "munster": "əu", "ulster": "ɔ"}[dialect],
                        "ll-nn-lengthening")
            if nc.startswith("ng"):
                return ({"connacht": "uː", "munster": "uː", "ulster": "ɔ"}[dialect],
                        "ll-nn-lengthening")
            return None
        return None

    if v == "io":
        nxt = nc
        coronal = nxt.startswith(("t", "d", "th", "s", "l", "r"))
        if nxt.startswith("n") and not nxt.startswith(("nn", "ng", "nc")):
            coronal = True
        return single("ɪ" if coronal else "ʊ", "io")
    if v == "iu":
        if word == "inniu":
            return single("uː", "iu")
        return single("ʊ", "iu")
    if v == "ui":
        if starts_r_cluster():
            return single("uː", "ui", True)
        if syll_final_double("ll") or syll_final_double("nn") or final_m():
            return single("iː" if dialect != "ulster" else "ɪ", "ui")
        return single("ɪ", "ui")
    if v == "oi":
        if starts_r_cluster():
            return single("oː", "oi", True)
        if syll_final_double("ll"):
            ipa = {"connacht": "əi", "munster": "iː", "ulster": "ɔ"}[dialect]
            return single(ipa, "oi", ipa == "əi")
        if syll_final_double("nn") or final_m():
            return single("iː" if dialect != "ulster" else "ɪ", "oi")
        next_to_mn = (pc and pc[-1] in "mn") or nc.startswith(("m", "n"))
        if next_to_mn:
            return single("ɪ", "oi")
        if (nc.startswith("rt") or nc.startswith("rs") or nc.startswith("rth")
                or nc.startswith("s") or nc.startswith("cht")):
            return single("ɔ", "oi")
        return single("ɛ", "oi")
    if v == "ei":
        if starts_r_cluster():
            return single("eː", "ei", True)
        if final_m() or syll_final_double("nn"):
            return single(("iː" if dialect != "munster" else "əi"), "ei")
        if nc.startswith(("m", "n")):
            return single("ɪ", "ei")
        return single("ɛ", "ei")
    if v in ("ai", "ea"):
        if starts_r_cluster():
            return single("aː", "ai-ea", True)
        res = before_ll_nn_m(v)
        if res:
            return single(res[0], res[1], False)
        return single("a", "ai-ea")
    if v == "a":
        if starts_r_cluster():
            return single("aː", "lengthening-r", True)
        res = before_ll_nn_m("a")
        if res:
            return single(res[0], res[1], False)
        return single("a", "short-vowels")
    if v == "o":
        if starts_r_cluster():
            return single("oː", "lengthening-r", True)
        if word == "dom" and final_m():
            return single("ɔ", "short-vowels")   # preposition, not a long vowel
        res = before_ll_nn_m("o")
        if res:
            return single(res[0], res[1], res[0] in ("uː", "əu"))
        if nc.startswith(("n", "m")):
            return single("ʊ", "short-vowels")
        return single("ɔ", "short-vowels")
    if v == "u":
        if starts_r_cluster():
            return single("uː", "lengthening-r", True)
        return single("ʊ", "short-vowels")
    if v == "e":
        if starts_r_cluster():
            return single("eː", "lengthening-r", True)
        if final_m() or syll_final_double("nn"):
            return single(("iː" if dialect != "munster" else "əi"), "short-vowels")
        if nc.startswith(("m", "n")):
            return single("ɪ", "short-vowels")
        return single("ɛ", "short-vowels")
    if v == "i":
        if syll_final_double("ll") or syll_final_double("nn") or final_m():
            return single("iː", "i-before-ll-nn-m")
        return single("ɪ", "short-vowels")

    # Unknown vowel run: fall back to the long vowel of the first accented
    # letter, or schwa. (Keeps exotic loan spellings from crashing.)
    for c in v:
        if c in LONG_VOWEL:
            return single(LONG_VOWEL[c], "fada", True)
    return single("ə", "unstressed-reduction", False)


# --------------------------------------------------------------------------
# Stress, syllabification, epenthesis, IPA assembly
# --------------------------------------------------------------------------
SHORT_MONOPHTHONGS = {"a", "ɛ", "ɪ", "ɔ", "ʊ"}
SONORANTS = {"ɾˠ", "ɾʲ", "lˠ", "lʲ", "l̪ˠ", "l̠ʲ", "nˠ", "nʲ", "n̪ˠ", "n̠ʲ"}
EPENTHESIS_TRIGGERS = {
    "bˠ", "bʲ", "mˠ", "mʲ", "fˠ", "fʲ", "vˠ", "vʲ", "w",
    "ɡ", "ɟ", "x", "ç", "ɣ", "ŋ", "ɲ",
}
ONSET_STOPS = {"pˠ", "pʲ", "t̪ˠ", "tʲ", "k", "c", "bˠ", "bʲ", "d̪ˠ", "dʲ",
               "fˠ", "fʲ", "mˠ", "mʲ"}
ONSET_LIQUIDS = {"lˠ", "lʲ", "l̪ˠ", "l̠ʲ", "ɾˠ", "ɾʲ", "nˠ", "nʲ", "n̪ˠ", "n̠ʲ"}


def _valid_onset(seq) -> bool:
    n = len(seq)
    if n <= 1:
        return True
    if n == 2:
        a, b = seq
        if a in ("sˠ", "ʃ") and b not in ("sˠ", "ʃ"):
            return True
        return a in ONSET_STOPS and b in ONSET_LIQUIDS
    if n == 3:
        a, b, c = seq
        return a in ("sˠ", "ʃ") and b in ("pˠ", "pʲ", "t̪ˠ", "tʲ", "k", "c") and c in ONSET_LIQUIDS
    return False


def _parse_plans(word, runs, dialect, stress_flags, late_first_unstressed=False):
    """Plan every vowel run and list which following runs it swallows."""
    plans, skipped = {}, set()
    flat = []
    v_indices = [i for i, run in enumerate(runs) if run.kind == "V"]
    for ri in v_indices:
        if ri in skipped:
            continue
        base = compute_vowel_plan(word, runs, ri, dialect, None)
        count = len(base["nuclei"])
        if stress_flags is None:
            if late_first_unstressed and not flat:
                # First vowel of a late-stressed word is unstressed; this can
                # change how a following bh/mh behaves, so plan it that way.
                plan = compute_vowel_plan(word, runs, ri, dialect, [False] * count)
            else:
                plan = base
        else:
            flags = stress_flags[len(flat):len(flat) + count]
            plan = compute_vowel_plan(word, runs, ri, dialect, flags)
            if len(plan["nuclei"]) != count:
                plan = base
        plans[ri] = plan
        flat.extend(plan["nuclei"])
        if plan["consume_v_next"] is not None:
            skipped.add(plan["consume_v_next"])
    return plans, skipped, flat


def _choose_stress(word, nuclei, dialect):
    """Return (stress index, rule id, reason)."""
    n = len(nuclei)
    if n <= 1:
        return 0, "stress-first", "first"
    if word in LATE_STRESS_WORDS:
        return min(1, n - 1), "stress-late", "late"
    if dialect == "munster":
        for i in range(1, min(3, n)):
            if nuclei[i].get("inherent_long"):
                return i, "stress-munster", "long"
        if word.endswith(("ach", "each")) and not nuclei[0].get("inherent_long"):
            if nuclei[1]["ipa"] in ("a", "ə"):
                return 1, "stress-munster", "ach"
        return 0, "stress-first", "first"
    return 0, "stress-first", "first"


def _pronounce_simple(word: str, dialect: str):
    runs = split_runs(word)
    base_plans, base_skipped, base_nuclei = _parse_plans(
        word, runs, dialect, None, late_first_unstressed=(word in LATE_STRESS_WORDS)
    )
    stress_idx, stress_rule, stress_reason = _choose_stress(word, base_nuclei, dialect)
    if stress_reason == "long":
        # Munster stress pulled right by a long vowel: the syllables before
        # the stress keep their full short vowels (cailín /kaˈlʲiːnʲ/,
        # fuinneog /fˠɪˈn̠ʲoːɡ/).
        flags = [True] * (stress_idx + 1) + [False] * (len(base_nuclei) - stress_idx - 1)
    else:
        flags = [i == stress_idx for i in range(len(base_nuclei))]
    plans, skipped, nuclei = _parse_plans(word, runs, dialect, flags)
    if len(nuclei) != len(base_nuclei):
        plans, skipped, nuclei = base_plans, base_skipped, base_nuclei
    n_nuc = len(nuclei)

    # ---- walk runs, emitting tokens in source order ---------------------
    tokens = []
    nuc_counter = 0
    for ri, run in enumerate(runs):
        if run.kind == "V":
            if ri in skipped:
                continue
            plan = plans[ri]
            for t in plan["tokens"]:
                tok = dict(t)
                tok["rules"] = list(tok.get("rules", []))
                tok["nucleus"] = nuc_counter
                tok["syllable"] = nuc_counter
                tokens.append(tok)
                nuc_counter += 1
        else:
            prev_plan = plans.get(ri - 1) if ri - 1 >= 0 and runs[ri - 1].kind == "V" else None
            trail_plan = plans.get(ri - 3) if ri - 3 >= 0 and runs[ri - 3].kind == "V" else None
            if trail_plan is not None and trail_plan.get("consume_c_trailing") == ri:
                continue
            start = prev_plan["consume_c_prefix"] if prev_plan is not None else 0
            for t in parse_consonants(word, run, start, dialect):
                tok = dict(t)
                tok["rules"] = list(tok.get("rules", []))
                tok["nucleus"] = None
                tok["syllable"] = None
                tokens.append(tok)

    # ---- syllable assignment (maximal valid onsets) ----------------------
    vowel_positions = [i for i, t in enumerate(tokens) if t["kind"] == "vowel"]
    if vowel_positions:
        first_v, last_v = vowel_positions[0], vowel_positions[-1]
        for i in range(first_v):
            tokens[i]["syllable"] = 0
        for i in range(last_v + 1, len(tokens)):
            tokens[i]["syllable"] = n_nuc - 1
        for left_i, right_i in zip(vowel_positions, vowel_positions[1:]):
            j_left = tokens[left_i]["nucleus"]
            between = tokens[left_i + 1:right_i]
            active = [t for t in between if t["ipa"]]
            m = len(active)
            take = 0
            for cand in range(min(3, m), -1, -1):
                if _valid_onset([t["ipa"] for t in active[m - cand:]]):
                    take = cand
                    break
            split_at = m - take
            for idx, t in enumerate(active):
                t["syllable"] = j_left if idx < split_at else j_left + 1
            for t in between:
                if not t["ipa"]:
                    t["syllable"] = j_left
        # tokens before the first vowel belong to nucleus 0, etc.
        for t in tokens:
            if t["syllable"] is None:
                t["syllable"] = 0

    # ---- epenthetic schwa (svarabhakti) ----------------------------------
    has_epenthesis = False
    if n_nuc <= 2:
        for i, t in enumerate(tokens):
            if t["kind"] != "vowel" or t["ipa"] not in SHORT_MONOPHTHONGS:
                continue
            cons = []
            j = i + 1
            while j < len(tokens) and tokens[j]["kind"] != "vowel":
                cons.append(tokens[j])
                j += 1
            for a, b in zip(cons, cons[1:]):
                if (a["ipa"] in SONORANTS and b["ipa"] in EPENTHESIS_TRIGGERS
                        and not a.get("epenthetic")):
                    a["ipa"] = a["ipa"] + "ə"
                    a["epenthetic"] = True
                    a["epenthesis_syllable"] = a["syllable"]
                    if "epenthesis" not in a["rules"]:
                        a["rules"].append("epenthesis")
                    has_epenthesis = True

    # ---- assemble IPA ------------------------------------------------------
    phon = [""] * n_nuc
    orth = [""] * n_nuc
    for t in tokens:
        s = max(0, min(n_nuc - 1, t["syllable"]))
        phon[s] += t["ipa"]
        orth[s] += t["text"]
    include_stress = n_nuc > 1 or has_epenthesis

    raw_syllables = phon[:]
    syllables = []
    for i, p in enumerate(raw_syllables):
        prefix = ""
        if include_stress and i == stress_idx:
            prefix = "ˈ"
        syllables.append(prefix + p)
    ipa_body = ".".join(syllables) if n_nuc > 0 else ""

    return {
        "word": word,
        "dialect": dialect,
        "nuclei": n_nuc,
        "stress_idx": stress_idx,
        "stress_rule": stress_rule,
        "include_stress": include_stress,
        "raw_syllables": raw_syllables,
        "syllables": syllables,
        "orth_syllables": orth,
        "ipa_body": ipa_body,
        "tokens": tokens,
        "has_epenthesis": has_epenthesis,
    }


def _collect_rules(tokens, extra):
    seen = []
    for t in tokens:
        for rid in t.get("rules", []):
            if rid not in seen:
                seen.append(rid)
    for rid in extra:
        if rid and rid not in seen:
            seen.append(rid)
    return seen


def _make_rule_cards(rule_ids, tokens):
    cards = []
    for rid in rule_ids:
        meta = RULES_BY_ID.get(rid)
        if not meta:
            continue
        chunks = []
        for t in tokens:
            if rid in t.get("rules", []):
                chunks.append({
                    "text": t["text"], "ipa": t["ipa"],
                    "silent": t["ipa"] == "", "epenthetic": bool(t.get("epenthetic")),
                })
        card = dict(meta)
        card["chunks"] = chunks
        cards.append(card)
    return cards


def _pronounce_final(text: str, dialect: str):
    """Pronounce a normalised string (words separated by spaces, hyphens inside)."""
    words = text.split(" ")
    prepared = []
    for word in words:
        parts = [p for p in word.split("-") if p]
        if not parts:
            continue
        prepared.append((word, [(p, _pronounce_simple(p, dialect)) for p in parts]))

    all_tokens, all_syllables, all_orth = [], [], []
    rule_ids, extras = [], []
    syllable_base = 0

    def note(rid):
        if rid not in rule_ids:
            rule_ids.append(rid)
        if rid not in extras:
            extras.append(rid)

    for word, parts in prepared:
        is_compound = len(parts) > 1
        if is_compound:
            note("compound-stress")
        for p_index, (part, res) in enumerate(parts):
            demote = is_compound and p_index < len(parts) - 1
            final_element = is_compound and p_index == len(parts) - 1
            for s_idx, raw in enumerate(res["raw_syllables"]):
                prefix = ""
                if res["include_stress"] and s_idx == res["stress_idx"]:
                    prefix = "ˌ" if demote else "ˈ"
                elif final_element and s_idx == res["stress_idx"] and not res["include_stress"]:
                    # A monosyllabic final element still carries the compound's
                    # main stress (an-mhaith → an ˈwah).
                    prefix = "ˈ"
                all_syllables.append(prefix + raw)
            if demote and res["include_stress"] and res["stress_idx"] >= 0:
                note("compound-stress")
            for t in res["tokens"]:
                tok = dict(t)
                tok["rules"] = list(tok.get("rules", []))
                if tok.get("syllable") is not None:
                    tok["syllable"] += syllable_base
                if tok.get("nucleus") is not None:
                    tok["nucleus"] += syllable_base
                all_tokens.append(tok)
            all_orth.extend(res["orth_syllables"])
            for rid in _collect_rules(
                res["tokens"],
                [res["stress_rule"]] + (["epenthesis"] if res["has_epenthesis"] else []),
            ):
                note(rid)
            syllable_base += res["nuclei"]

    # Join IPA: dots inside each part, spaces between parts and between words.
    body_chunks, orth_chunks, idx = [], [], 0
    for word, parts in prepared:
        part_strs, orth_parts = [], []
        for part, res in parts:
            cnt = res["nuclei"]
            part_strs.append(".".join(all_syllables[idx:idx + cnt]))
            orth_parts.append("·".join(res["orth_syllables"]))
            idx += cnt
        body_chunks.append(" ".join(part_strs))
        orth_chunks.append("-".join(orth_parts))
    ipa_body = " ".join(body_chunks)
    orth_display = " ".join(orth_chunks)

    # Spelling rules keep first-use order; the stress rule, epenthesis and the
    # compound note follow at the end where they read naturally.
    core = {r for r in rule_ids if not r.startswith("stress-")
            and r not in ("compound-stress", "epenthesis")}
    ordered = [r for r in rule_ids if r in core]
    ordered += [r for r in rule_ids if r.startswith("stress-")]
    for tail_id in ("epenthesis", "compound-stress"):
        if tail_id in rule_ids:
            ordered.append(tail_id)

    return {
        "dialect": dialect,
        "ipa_body": ipa_body,
        "syllables": all_syllables,
        "orth_syllables": all_orth,
        "orth_display": orth_display,
        "tokens": all_tokens,
        "applied_rules": ordered,
        "rule_cards": _make_rule_cards(ordered, all_tokens),
    }


def pronounce(text: str, dialect: str = DEFAULT_DIALECT) -> dict:
    """Pronounce an Irish word or short phrase and explain the result."""
    if dialect not in DIALECTS:
        raise PronunciationError(f"Unknown dialect: {dialect!r}")
    s = normalize_text(text)
    validate_normalized(s)
    res = _pronounce_final(s, dialect)
    # Comparison across the three dialects.
    comparison = []
    for key, meta in DIALECTS.items():
        if key == dialect:
            body = res["ipa_body"]
        else:
            body = _pronounce_final(s, key)["ipa_body"]
        comparison.append({
            "key": key, "label": meta["label"], "ga": meta["ga"],
            "ipa": "/" + body + "/", "current": key == dialect,
        })
    dmeta = DIALECTS[dialect]
    return {
        "input": text,
        "word": s,
        "display_word": _display_word(text),
        "dialect": dialect,
        "dialect_label": dmeta["label"],
        "dialect_ga": dmeta["ga"],
        "dialect_blurb": dmeta["blurb"],
        "ipa": "/" + res["ipa_body"] + "/",
        "ipa_body": res["ipa_body"],
        "syllables": res["syllables"],
        "orth_syllables": res["orth_syllables"],
        "orth_display": res["orth_display"],
        "tokens": res["tokens"],
        "rules": res["rule_cards"],
        "applied_rules": res["applied_rules"],
        "comparison": comparison,
        "audio": {
            "available": True,
            "provider": "ABAIR",
            "voice": dmeta["voice"],
            "speaker": dmeta["speaker"],
            "region": dmeta["region"],
            "url": "/api/audio?" + urllib.parse.urlencode({"text": s, "dialect": dialect}),
        },
        "disclaimer": (
            "Rule-based phonemic transcription. Pronunciation varies by region and speaker; "
            "stress and vowels in unstressed syllables are the most variable. Use the audio to hear one voice."
        ),
    }


def _display_word(raw: str) -> str:
    """A tidy, capitalised form of the user's input for headings."""
    s = raw.strip().lower()
    for dotted, plain in DOTTED_LENITION.items():
        s = s.replace(dotted, plain)
    s = re.sub(r"\s+", " ", s).strip(" \t\n.,!?;:\"()[]{}")
    words = []
    for chunk in s.split(" "):
        if chunk:
            words.append(chunk[0].upper() + chunk[1:])
    return " ".join(words)


def list_rules() -> dict:
    return {"categories": RULE_CATEGORIES, "rules": RULES, "dialects": DIALECTS}


# --------------------------------------------------------------------------
# Optional audio via ABAIR (Trinity College Dublin)
# --------------------------------------------------------------------------
ABAIR_ENDPOINT = "https://synthesis.abair.ie/api/synthesise"
AUDIO_CACHE_MAX = 48
_audio_cache: "OrderedDict[tuple, tuple]" = OrderedDict()
_audio_cache_lock = threading.Lock()


class TTSError(RuntimeError):
    """Raised when audio synthesis is unavailable."""


def fetch_abair_audio(text: str, dialect: str, timeout: float = 12.0):
    """Return (wav_bytes, phonemes) for ``text`` in ``dialect``, cached in RAM.

    Only the validated, normalised text is sent to synthesis.abair.ie. Nothing
    is written to disk.
    """
    key = (text, dialect)
    with _audio_cache_lock:
        if key in _audio_cache:
            _audio_cache.move_to_end(key)
            return _audio_cache[key]
    meta = DIALECTS[dialect]
    query = urllib.parse.urlencode({
        "input": text, "voice": meta["voice"], "normalise": "true",
    })
    req = urllib.request.Request(
        ABAIR_ENDPOINT + "?" + query,
        headers={
            "Origin": "https://abair.ie",
            "Referer": "https://abair.ie/",
            "User-Agent": "Focal/1.0 (local Irish pronunciation app)",
            "Accept": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, OSError, ValueError) as exc:
        raise TTSError("ABAIR could not be reached. Check your connection and try again.") from exc
    b64 = payload.get("audioContent") if isinstance(payload, dict) else None
    if not b64:
        raise TTSError("ABAIR returned no audio for this input.")
    try:
        audio = base64.b64decode(b64, validate=False)
    except (ValueError, TypeError) as exc:
        raise TTSError("ABAIR returned audio that could not be decoded.") from exc
    if len(audio) < 44 or audio[:4] != b"RIFF":
        raise TTSError("ABAIR returned an unexpected audio format.")
    result = (audio, payload.get("phonemes") or [])
    with _audio_cache_lock:
        _audio_cache[key] = result
        _audio_cache.move_to_end(key)
        while len(_audio_cache) > AUDIO_CACHE_MAX:
            _audio_cache.popitem(last=False)
    return result


# --------------------------------------------------------------------------
# Web application (embedded single-file frontend)
# --------------------------------------------------------------------------
APP_HTML = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Focal — Irish pronunciation, explained</title>
<meta name="description" content="Hear how Irish words are pronounced: IPA, the spelling rules behind every sound, and examples from Connacht, Munster and Ulster.">
<meta name="color-scheme" content="light">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='16' fill='%23123d2e'/%3E%3Cpath d='M20 46V18h24v7H29v6h12v7H29v8z' fill='%23fbf6ea'/%3E%3Crect x='20' y='51' width='24' height='3' rx='1.5' fill='%23e2a63c'/%3E%3C/svg%3E">
<style>
/* ---------------------------------------------------------------- tokens */
:root {
  --bg: #f5f0e6;
  --bg-deep: #ece4d5;
  --paper: #fffdf8;
  --paper-2: #fbf7ef;
  --ink: #1c2a24;
  --ink-soft: #56635c;
  --ink-faint: #66726a;
  --line: #e4dac8;
  --line-soft: #efe8db;
  --green: #1e5a43;
  --green-deep: #123d2e;
  --green-mid: #1b5140;
  --green-tint: #e6f0ea;
  --gold: #8f5c12;
  --gold-bright: #e9b55a;
  --gold-tint: #fbf0dc;
  --rust: #9d4430;
  --rust-tint: #faeae4;
  --blue: #2f6688;
  --blue-tint: #e6f0f6;
  --shadow-sm: 0 1px 2px rgba(28, 42, 36, .06), 0 4px 10px -6px rgba(28, 42, 36, .14);
  --shadow-md: 0 2px 4px rgba(28, 42, 36, .05), 0 18px 40px -22px rgba(28, 42, 36, .35);
  --radius-lg: 24px;
  --radius-md: 16px;
  --radius-sm: 11px;
  --serif: "Iowan Old Style", "Palatino Linotype", "Book Antiqua", Palatino, Georgia, serif;
  --sans: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
  --ipa: "Charis SIL", "Doulos SIL", "Gentium Plus", "Lucida Grande", "Segoe UI Symbol", "Arial Unicode MS", sans-serif;
}

*, *::before, *::after { box-sizing: border-box; }
html { scroll-behavior: smooth; -webkit-text-size-adjust: 100%; }
body {
  margin: 0;
  min-height: 100vh;
  font-family: var(--sans);
  font-size: 16px;
  line-height: 1.6;
  color: var(--ink);
  background:
    radial-gradient(1100px 520px at 8% -8%, rgba(233, 181, 90, .20), transparent 62%),
    radial-gradient(900px 500px at 96% 2%, rgba(30, 90, 67, .11), transparent 60%),
    var(--bg);
  -webkit-font-smoothing: antialiased;
}
[hidden] { display: none !important; }
button, input { font: inherit; color: inherit; }
button { cursor: pointer; }
a { color: var(--green); text-underline-offset: 2px; text-decoration-thickness: 1px; }
a:hover { color: var(--green-deep); }
::selection { background: rgba(233, 181, 90, .45); }
:focus-visible { outline: 2.5px solid var(--gold); outline-offset: 2px; border-radius: 6px; }
.sr-only {
  position: absolute; width: 1px; height: 1px; padding: 0; margin: -1px;
  overflow: hidden; clip: rect(0, 0, 0, 0); white-space: nowrap; border: 0;
}
.mini-label {
  display: block; font-size: .68rem; font-weight: 700; letter-spacing: .12em;
  text-transform: uppercase; color: var(--ink-faint); margin-bottom: 6px;
}
.eyebrow {
  margin: 0 0 10px; font-size: .76rem; font-weight: 700; letter-spacing: .13em;
  text-transform: uppercase; color: var(--green);
}

/* ---------------------------------------------------------------- header */
.site-header {
  position: sticky; top: 0; z-index: 30;
  background: rgba(245, 240, 230, .86);
  -webkit-backdrop-filter: blur(14px); backdrop-filter: blur(14px);
  border-bottom: 1px solid rgba(228, 218, 200, .8);
}
.header-inner {
  max-width: 1140px; margin: 0 auto; padding: 12px 24px;
  display: flex; align-items: center; justify-content: space-between; gap: 16px;
}
.brand {
  display: inline-flex; align-items: center; gap: 11px;
  background: none; border: 0; padding: 4px 2px; text-align: left;
}
.brand-mark {
  width: 40px; height: 40px; flex: none; border-radius: 12px;
  background: var(--green-deep); color: #fbf6ea;
  display: grid; place-items: center; position: relative;
  font-family: var(--serif); font-size: 1.55rem; font-weight: 700; line-height: 1;
  box-shadow: inset 0 -3px 0 var(--gold-bright);
}
.brand-text { display: flex; flex-direction: column; line-height: 1.15; }
.brand-text strong { font-family: var(--serif); font-size: 1.32rem; letter-spacing: .01em; color: var(--green-deep); }
.brand-text small { font-size: .68rem; letter-spacing: .1em; text-transform: uppercase; color: var(--ink-soft); margin-top: 3px; }
.tabs {
  display: inline-flex; gap: 4px; padding: 4px;
  background: rgba(255, 253, 248, .7); border: 1px solid var(--line); border-radius: 999px;
  box-shadow: var(--shadow-sm);
}
.tab {
  border: 0; background: transparent; padding: 8px 16px; border-radius: 999px;
  font-size: .88rem; font-weight: 600; color: var(--ink-soft); white-space: nowrap;
  transition: background .18s ease, color .18s ease;
}
.tab:hover { color: var(--ink); }
.tab.is-active { background: var(--green-deep); color: #fbf6ea; box-shadow: 0 2px 6px rgba(18, 61, 46, .25); }

/* ---------------------------------------------------------------- layout */
.page { max-width: 1140px; margin: 0 auto; padding: 0 24px 64px; }
.hero { max-width: 880px; margin: 0 auto; padding: 46px 0 10px; text-align: center; }
.hero h1, .rules-hero h1 {
  margin: 0 0 14px; font-family: var(--serif); font-weight: 600;
  font-size: clamp(2.1rem, 5.2vw, 3.5rem); line-height: 1.08; letter-spacing: -.015em;
  color: var(--ink);
}
.hero h1 em, .rules-hero h1 em { font-style: italic; color: var(--green); }
.lede { margin: 0 auto; max-width: 650px; font-size: 1.04rem; color: var(--ink-soft); }

/* ---------------------------------------------------------------- search */
.search-card {
  margin: 26px auto 0; max-width: 780px; padding: 18px;
  background: var(--paper); border: 1px solid var(--line); border-radius: 22px;
  box-shadow: var(--shadow-md); text-align: left;
}
.search-row { display: flex; gap: 10px; align-items: stretch; }
.input-wrap {
  position: relative; flex: 1; display: flex; align-items: center;
  background: var(--paper-2); border: 1.5px solid var(--line); border-radius: 15px;
  transition: border-color .18s ease, box-shadow .18s ease, background .18s ease;
}
.input-wrap:focus-within { border-color: var(--green); background: #fff; box-shadow: 0 0 0 4px rgba(30, 90, 67, .12); }
.input-wrap svg { width: 19px; height: 19px; margin-left: 15px; flex: none; color: var(--ink-faint); }
.input-wrap input {
  width: 100%; min-width: 0; border: 0; background: transparent; outline: none;
  padding: 14px 14px 14px 10px; font-family: var(--serif); font-size: 1.42rem; font-weight: 500;
  letter-spacing: .01em; color: var(--ink);
}
.input-wrap input::placeholder { color: #9a9488; font-weight: 400; }
.primary-btn {
  border: 0; border-radius: 15px; padding: 0 26px; min-height: 56px;
  background: var(--green-deep); color: #fbf6ea; font-weight: 700; font-size: .98rem;
  letter-spacing: .02em; box-shadow: 0 8px 18px -8px rgba(18, 61, 46, .6);
  transition: transform .14s ease, background .18s ease, box-shadow .18s ease;
  white-space: nowrap;
}
.primary-btn:hover { background: var(--green); transform: translateY(-1px); }
.primary-btn:active { transform: translateY(0); }
.primary-btn[disabled] { opacity: .65; cursor: progress; transform: none; }
.dialect-row { display: flex; align-items: center; gap: 12px; margin-top: 14px; flex-wrap: wrap; }
.field-label { font-size: .72rem; font-weight: 700; letter-spacing: .12em; text-transform: uppercase; color: var(--ink-faint); }
.segmented {
  display: inline-flex; gap: 3px; padding: 4px; border-radius: 999px;
  background: var(--bg-deep); border: 1px solid #e1d6c3;
}
.seg-btn {
  border: 0; background: transparent; border-radius: 999px; padding: 7px 15px;
  font-size: .86rem; font-weight: 600; color: var(--ink-soft);
  transition: background .16s ease, color .16s ease, box-shadow .16s ease;
}
.seg-btn:hover { color: var(--ink); }
.seg-btn.is-active { background: var(--paper); color: var(--green-deep); box-shadow: var(--shadow-sm); }
.dialect-blurb { margin: 10px 2px 0; font-size: .86rem; color: var(--ink-soft); line-height: 1.5; }
.try-row {
  display: flex; flex-wrap: wrap; align-items: center; justify-content: center; gap: 8px;
  margin: 18px auto 0; max-width: 840px;
}
.try-label { font-size: .72rem; font-weight: 700; letter-spacing: .12em; text-transform: uppercase; color: var(--ink-faint); margin-right: 2px; }
.try-chip, .example-chip {
  border: 1px solid var(--line); background: rgba(255, 253, 248, .72); color: var(--ink);
  border-radius: 999px; padding: 5px 13px; font-family: var(--serif); font-size: .95rem;
  line-height: 1.35; transition: border-color .15s ease, background .15s ease, transform .15s ease, color .15s ease;
}
.try-chip:hover, .example-chip:hover {
  background: #fff; border-color: var(--green); color: var(--green-deep); transform: translateY(-1px);
}

/* ---------------------------------------------------------------- states */
.error-box {
  max-width: 780px; margin: 22px auto 0; padding: 14px 18px; border-radius: 14px;
  background: #fbece8; border: 1px solid #efc9be; color: #7c3320; font-size: .94rem;
  display: flex; gap: 10px; align-items: flex-start;
}
.error-box::before { content: "!"; flex: none; width: 21px; height: 21px; border-radius: 50%; background: #b2533a; color: #fff; font-weight: 800; font-size: .8rem; display: grid; place-items: center; margin-top: 1px; }
.loading-line { max-width: 780px; margin: 20px auto 0; display: flex; align-items: center; justify-content: center; gap: 10px; color: var(--ink-soft); font-size: .9rem; }
.spinner {
  width: 16px; height: 16px; border-radius: 50%; border: 2px solid var(--line); border-top-color: var(--green);
  animation: spin .7s linear infinite; flex: none;
}
@keyframes spin { to { transform: rotate(360deg); } }

/* ---------------------------------------------------------------- result */
.result { max-width: 1040px; margin: 28px auto 0; scroll-margin-top: 84px; }
.result-card {
  background: var(--paper); border: 1px solid var(--line); border-radius: var(--radius-lg);
  box-shadow: var(--shadow-md); padding: clamp(20px, 3.4vw, 38px); position: relative; overflow: hidden;
}
.result-card::before {
  content: ""; position: absolute; inset: 0 0 auto 0; height: 5px;
  background: linear-gradient(90deg, var(--green-deep), var(--green) 45%, var(--gold-bright) 80%, #f0a45b);
}
.result-head { display: flex; align-items: flex-start; justify-content: space-between; gap: 18px; flex-wrap: wrap; }
.word-title {
  margin: 0; font-family: var(--serif); font-weight: 600; letter-spacing: -.01em;
  font-size: clamp(2.2rem, 6vw, 3.5rem); line-height: 1.05; color: var(--green-deep);
  overflow-wrap: anywhere;
}
.audio-wrap { display: flex; flex-direction: column; align-items: flex-end; gap: 5px; padding-top: 8px; }
.play-btn {
  display: inline-flex; align-items: center; gap: 9px; border: 1.5px solid var(--green-deep);
  background: var(--paper); color: var(--green-deep); border-radius: 999px;
  padding: 9px 18px 9px 12px; font-weight: 700; font-size: .9rem;
  transition: background .16s ease, color .16s ease, transform .14s ease;
}
.play-btn:hover { background: var(--green-deep); color: #fbf6ea; transform: translateY(-1px); }
.play-btn[disabled] { opacity: .7; cursor: progress; transform: none; }
.play-btn.is-playing { background: var(--green-deep); color: #fbf6ea; }
.play-icon {
  width: 26px; height: 26px; border-radius: 50%; background: var(--green-deep); color: #fbf6ea;
  display: grid; place-items: center; font-size: .62rem; padding-left: 2px; flex: none;
}
.play-btn:hover .play-icon, .play-btn.is-playing .play-icon { background: var(--gold-bright); color: var(--green-deep); padding-left: 0; }
.audio-meta { margin: 0; font-size: .74rem; color: var(--ink-faint); text-align: right; }

.ipa-panel {
  margin-top: 22px; border-radius: 18px; padding: 22px 24px 18px;
  background: linear-gradient(135deg, #113a2c 0%, #1b5140 62%, #23614c 100%);
  color: #f7f1e3; position: relative; overflow: hidden;
}
.ipa-panel::after {
  content: "ˈ"; position: absolute; right: 16px; top: -46px; font-family: var(--ipa);
  font-size: 11rem; line-height: 1; color: rgba(233, 181, 90, .10); pointer-events: none;
}
.ipa-main { display: flex; align-items: center; gap: 12px; flex-wrap: wrap; position: relative; z-index: 1; }
.ipa-label {
  font-size: .68rem; font-weight: 700; letter-spacing: .14em; text-transform: uppercase;
  color: var(--gold-bright); border: 1px solid rgba(233, 181, 90, .45); border-radius: 999px; padding: 3px 9px;
}
.ipa-text {
  flex: 1; min-width: 0; font-family: var(--ipa); font-size: clamp(1.7rem, 4.6vw, 2.7rem);
  font-weight: 500; line-height: 1.25; letter-spacing: .015em; color: #fdf8ec;
  overflow-wrap: anywhere;
}
.ghost-btn {
  border: 1px solid rgba(253, 248, 236, .32); background: rgba(253, 248, 236, .08);
  color: #fdf8ec; border-radius: 999px; padding: 6px 13px; font-size: .78rem; font-weight: 600;
  transition: background .15s ease, border-color .15s ease;
}
.ghost-btn:hover { background: rgba(253, 248, 236, .18); border-color: rgba(253, 248, 236, .55); }
.ipa-sub { display: flex; flex-wrap: wrap; gap: 10px 28px; margin-top: 16px; padding-top: 14px; border-top: 1px solid rgba(247, 241, 227, .16); position: relative; z-index: 1; }
.ipa-sub .mini-label { color: rgba(233, 181, 90, .9); margin-bottom: 3px; }
.syllable-text { font-family: var(--serif); font-size: 1.12rem; letter-spacing: .02em; color: #fdf8ec; }
.ipa-syllables { font-family: var(--ipa); font-size: 1rem; color: #e8dfcc; }
.stress-text { font-size: .92rem; color: #f1e9d8; }

.section-heading { display: flex; align-items: baseline; justify-content: space-between; gap: 14px; flex-wrap: wrap; margin-bottom: 12px; }
.section-heading h3, .side-panel h3, .keep-exploring h3 {
  margin: 0; font-family: var(--serif); font-size: 1.32rem; font-weight: 600; color: var(--ink); letter-spacing: -.005em;
}
.section-heading p { margin: 0; font-size: .82rem; color: var(--ink-soft); }
.sound-map-section { margin-top: 26px; }
.sound-map { display: flex; flex-wrap: wrap; gap: 8px; align-items: stretch; }
.sound-token {
  --cat: var(--green); --cat-bg: var(--green-tint);
  appearance: none; border: 1px solid var(--line); border-bottom: 3px solid var(--cat);
  background: #fff; border-radius: 12px; padding: 8px 11px 7px; min-width: 52px;
  display: inline-flex; flex-direction: column; align-items: center; gap: 1px; text-align: center;
  box-shadow: var(--shadow-sm); transition: transform .14s ease, box-shadow .14s ease, background .14s ease, border-color .14s ease;
  max-width: 100%;
}
.sound-token:hover, .sound-token.is-highlight {
  transform: translateY(-2px); background: var(--cat-bg); border-color: var(--cat);
  box-shadow: 0 6px 14px -8px rgba(28, 42, 36, .4);
}
.tok-text { font-family: var(--serif); font-size: 1.13rem; font-weight: 600; line-height: 1.2; color: var(--cat); overflow-wrap: anywhere; }
.tok-ipa { font-family: var(--ipa); font-size: .95rem; line-height: 1.25; color: var(--ink); overflow-wrap: anywhere; }
.sound-token.is-silent { border-style: dashed; border-bottom-style: dashed; background: var(--paper-2); box-shadow: none; }
.sound-token.is-silent .tok-text { color: var(--ink-faint); text-decoration: line-through; text-decoration-thickness: 1px; }
.sound-token.is-silent .tok-ipa { color: var(--ink-faint); font-family: var(--sans); font-size: .76rem; font-style: italic; padding-top: 2px; }
.sound-token.cat-vowel { --cat: var(--gold); --cat-bg: var(--gold-tint); }
.sound-token.cat-consonant { --cat: var(--green); --cat-bg: var(--green-tint); }
.sound-token.cat-lenition { --cat: var(--rust); --cat-bg: var(--rust-tint); }
.sound-token.cat-stress { --cat: var(--blue); --cat-bg: var(--blue-tint); }
.sound-map-legend { display: flex; flex-wrap: wrap; gap: 6px 16px; margin-top: 10px; font-size: .74rem; color: var(--ink-faint); }
.sound-map-legend span { display: inline-flex; align-items: center; gap: 6px; }
.legend-dot { width: 9px; height: 9px; border-radius: 3px; background: var(--cat, var(--green)); display: inline-block; }

.result-grid { display: grid; grid-template-columns: minmax(0, 1.6fr) minmax(250px, .82fr); gap: 28px; margin-top: 30px; align-items: start; }
.rules-panel { min-width: 0; }
.rule-list { display: flex; flex-direction: column; gap: 12px; }
.applied-rule {
  --cat: var(--green); --cat-bg: var(--green-tint);
  border: 1px solid var(--line); border-left: 4px solid var(--cat); border-radius: 14px;
  padding: 15px 17px 14px; background: #fff; transition: box-shadow .16s ease, border-color .16s ease, transform .16s ease;
  scroll-margin-top: 86px;
}
.applied-rule.cat-vowel, .library-rule.cat-vowel { --cat: var(--gold); --cat-bg: var(--gold-tint); }
.applied-rule.cat-consonant, .library-rule.cat-consonant { --cat: var(--green); --cat-bg: var(--green-tint); }
.applied-rule.cat-lenition, .library-rule.cat-lenition { --cat: var(--rust); --cat-bg: var(--rust-tint); }
.applied-rule.cat-stress, .library-rule.cat-stress { --cat: var(--blue); --cat-bg: var(--blue-tint); }
.applied-rule.is-highlight { border-color: var(--cat); box-shadow: 0 0 0 3px var(--cat-bg), 0 8px 20px -14px rgba(28, 42, 36, .4); }
.rule-head { display: flex; align-items: flex-start; gap: 10px; flex-wrap: wrap; margin-bottom: 5px; }
.cat-pill {
  display: inline-block; flex: none; font-size: .65rem; font-weight: 800; letter-spacing: .09em; text-transform: uppercase;
  color: var(--cat); background: var(--cat-bg); border-radius: 999px; padding: 3px 9px; margin-top: 2px; white-space: nowrap;
}
.applied-rule h4 { margin: 0; flex: 1; min-width: 180px; font-family: var(--serif); font-size: 1.14rem; font-weight: 600; line-height: 1.3; color: var(--ink); }
.applied-rule p, .library-rule p { margin: 0 0 10px; font-size: .9rem; line-height: 1.62; color: var(--ink-soft); }
.chunk-row { display: flex; flex-wrap: wrap; gap: 6px; margin: 8px 0 10px; }
.chunk {
  display: inline-flex; align-items: baseline; gap: 5px; padding: 3px 9px; border-radius: 8px;
  background: var(--cat-bg); color: var(--ink); font-size: .84rem; border: 1px solid rgba(28, 42, 36, .06);
}
.chunk-source { font-family: var(--serif); font-weight: 700; color: var(--cat); }
.chunk-arrow { color: var(--ink-faint); font-size: .78rem; }
.chunk-ipa { font-family: var(--ipa); font-size: .9rem; }
.chunk.is-silent .chunk-source { text-decoration: line-through; }
.rule-examples { display: flex; flex-wrap: wrap; align-items: center; gap: 6px; margin-top: 4px; }
.rule-examples .mini-label { display: inline; margin: 0 2px 0 0; }
.rule-examples .example-chip { padding: 3px 10px; font-size: .87rem; }
.rule-link {
  margin-top: 10px; border: 0; background: none; padding: 0; font-size: .77rem; font-weight: 700;
  letter-spacing: .02em; color: var(--cat);
}
.rule-link:hover { text-decoration: underline; text-underline-offset: 3px; }

.side-panel { display: flex; flex-direction: column; gap: 16px; position: sticky; top: 84px; }
.side-panel h3 { font-size: 1.14rem; margin-bottom: 10px; }
.dialect-compare, .note-card {
  background: var(--paper-2); border: 1px solid var(--line); border-radius: 16px; padding: 17px 16px 14px;
}
.compare-list { display: flex; flex-direction: column; gap: 7px; }
.compare-item {
  display: flex; align-items: baseline; justify-content: space-between; gap: 10px; width: 100%;
  border: 1px solid var(--line); background: #fff; border-radius: 11px; padding: 8px 11px; text-align: left;
  transition: border-color .15s ease, background .15s ease, transform .14s ease;
}
.compare-item:hover { border-color: var(--green); transform: translateX(2px); }
.compare-item.is-active { background: var(--green-tint); border-color: rgba(30, 90, 67, .45); }
.compare-name { display: flex; flex-direction: column; line-height: 1.25; }
.compare-name strong { font-size: .88rem; font-weight: 700; color: var(--ink); }
.compare-name small { font-size: .68rem; color: var(--ink-faint); }
.compare-ipa { font-family: var(--ipa); font-size: .98rem; color: var(--green-deep); text-align: right; overflow-wrap: anywhere; }
.compare-item.is-active .compare-name strong::after { content: " ✓"; color: var(--green); font-size: .78rem; }
.tiny { margin: 9px 0 0; font-size: .74rem; line-height: 1.5; color: var(--ink-faint); }
.disclaimer { margin: 0; font-size: .84rem; line-height: 1.58; color: var(--ink-soft); }

.keep-exploring { margin-top: 26px; padding: 22px 4px 0; }
.keep-exploring > p { margin: 4px 0 12px; font-size: .86rem; color: var(--ink-soft); }
.example-grid { display: flex; flex-wrap: wrap; gap: 8px; }
.example-grid .example-chip { background: var(--paper); box-shadow: var(--shadow-sm); padding: 7px 15px; font-size: 1rem; }

/* ---------------------------------------------------------------- rules view */
.rules-hero { padding: 42px 0 8px; max-width: 820px; }
.rules-hero .lede { margin: 0; }
.rules-controls { margin-top: 22px; display: flex; flex-direction: column; gap: 12px; }
.input-wrap.small { max-width: 520px; border-radius: 13px; background: var(--paper); }
.input-wrap.small input { font-family: var(--sans); font-size: .95rem; padding: 11px 14px 11px 9px; font-weight: 500; }
.category-chips { display: flex; flex-wrap: wrap; gap: 7px; }
.cat-filter {
  border: 1px solid var(--line); background: rgba(255, 253, 248, .72); border-radius: 999px;
  padding: 6px 13px; font-size: .82rem; font-weight: 600; color: var(--ink-soft);
  transition: background .15s ease, border-color .15s ease, color .15s ease;
}
.cat-filter:hover { border-color: var(--green); color: var(--ink); }
.cat-filter.is-active { background: var(--green-deep); border-color: var(--green-deep); color: #fbf6ea; }
.cat-filter .n { opacity: .65; font-weight: 500; margin-left: 3px; font-size: .76rem; }
.rule-count { margin: 14px 0 0; font-size: .8rem; color: var(--ink-faint); }
.rules-library { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 14px; margin-top: 14px; }
.library-rule {
  --cat: var(--green); --cat-bg: var(--green-tint);
  background: var(--paper); border: 1px solid var(--line); border-top: 4px solid var(--cat);
  border-radius: 16px; padding: 18px 19px 16px; box-shadow: var(--shadow-sm);
  scroll-margin-top: 90px; transition: box-shadow .2s ease, border-color .2s ease;
}
.library-rule.is-flash { box-shadow: 0 0 0 4px var(--cat-bg), var(--shadow-md); border-color: var(--cat); }
.library-rule .rule-head { margin-bottom: 7px; }
.library-rule h3 { margin: 0; flex: 1; min-width: 180px; font-family: var(--serif); font-size: 1.28rem; font-weight: 600; line-height: 1.25; color: var(--ink); }
.vary-pill {
  flex: none; font-size: .65rem; font-weight: 700; letter-spacing: .04em; color: #7a5a15;
  background: var(--gold-tint); border: 1px solid #ecd5a8; border-radius: 999px; padding: 2px 8px; margin-top: 2px; white-space: nowrap;
}
.library-rule .rule-examples { margin-top: 12px; padding-top: 11px; border-top: 1px dashed var(--line); }
.empty-state {
  grid-column: 1 / -1; text-align: center; padding: 40px 20px; color: var(--ink-soft);
  background: var(--paper-2); border: 1px dashed var(--line); border-radius: 16px; font-size: .94rem;
}
.empty-state strong { display: block; font-family: var(--serif); font-size: 1.25rem; color: var(--ink); margin-bottom: 4px; }

/* ---------------------------------------------------------------- footer & toast */
.site-footer { border-top: 1px solid var(--line); background: rgba(255, 253, 248, .45); }
.footer-inner {
  max-width: 1140px; margin: 0 auto; padding: 20px 24px 26px;
  display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap;
  font-size: .79rem; color: var(--ink-faint);
}
.footer-inner p { margin: 0; }
.toast {
  position: fixed; left: 50%; bottom: 26px; transform: translate(-50%, 16px); z-index: 60;
  background: var(--ink); color: #fdf8ec; padding: 10px 17px; border-radius: 999px;
  font-size: .86rem; font-weight: 500; box-shadow: 0 10px 30px -10px rgba(0, 0, 0, .5);
  opacity: 0; pointer-events: none; transition: opacity .2s ease, transform .2s ease; max-width: min(92vw, 460px); text-align: center;
}
.toast.is-show { opacity: 1; transform: translate(-50%, 0); }
.toast.is-error { background: #7c3320; }

/* ---------------------------------------------------------------- responsive */
@media (max-width: 900px) {
  .result-grid { grid-template-columns: 1fr; gap: 24px; }
  .side-panel { position: static; flex-direction: row; flex-wrap: wrap; }
  .side-panel > section { flex: 1 1 280px; }
  .rules-library { grid-template-columns: 1fr; }
}
@media (max-width: 640px) {
  .header-inner { padding: 10px 16px; }
  .page { padding: 0 16px 48px; }
  .hero { padding-top: 30px; }
  .brand-text small { display: none; }
  .tab { padding: 7px 12px; font-size: .82rem; }
  .search-card { padding: 13px; border-radius: 18px; }
  .search-row { flex-direction: column; }
  .primary-btn { min-height: 50px; padding: 0 18px; }
  .input-wrap input { font-size: 1.3rem; padding: 12px 12px 12px 9px; }
  .audio-wrap { align-items: flex-start; padding-top: 0; }
  .audio-meta { text-align: left; }
  .ipa-panel { padding: 18px 17px 15px; }
  .result-card { border-radius: 20px; }
  .section-heading { flex-direction: column; gap: 2px; }
  .rules-hero { padding-top: 30px; }
  .footer-inner { padding: 18px 16px 22px; flex-direction: column; align-items: flex-start; }
}
@media (prefers-reduced-motion: reduce) {
  html { scroll-behavior: auto; }
  *, *::before, *::after { animation-duration: .001ms !important; transition-duration: .001ms !important; }
}
</style>
</head>
<body>
<header class="site-header">
  <div class="header-inner">
    <button type="button" class="brand" id="brand-home" aria-label="Focal — back to pronunciation">
      <span class="brand-mark" aria-hidden="true">F</span>
      <span class="brand-text">
        <strong>Focal</strong>
        <small>Foghraíocht na Gaeilge</small>
      </span>
    </button>
    <nav class="tabs" role="tablist" aria-label="Sections">
      <button type="button" class="tab is-active" id="tab-lookup" data-view="lookup" role="tab" aria-selected="true" aria-controls="view-lookup">Pronounce</button>
      <button type="button" class="tab" id="tab-rules" data-view="rules" role="tab" aria-selected="false" aria-controls="view-rules">Rules &amp; examples</button>
    </nav>
  </div>
</header>

<main class="page">
  <!-- ============================================================ LOOKUP -->
  <div id="view-lookup" role="tabpanel" aria-labelledby="tab-lookup">
    <section class="hero">
      <p class="eyebrow">Irish pronunciation, explained</p>
      <h1>How do you say it <em>as Gaeilge</em>?</h1>
      <p class="lede">Type an Irish word to see its IPA, the spelling rules behind every sound, and examples you can play and compare across Connacht, Munster and Ulster.</p>

      <form id="search-form" class="search-card" novalidate>
        <div class="search-row">
          <div class="input-wrap">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="11" cy="11" r="7"></circle><path d="m20 20-3.6-3.6"></path></svg>
            <label for="word-input" class="sr-only">Irish word or short phrase</label>
            <input id="word-input" name="word" type="text" placeholder="Try Gaeilge, cailín, leabhar…" autocomplete="off" autocapitalize="off" spellcheck="false" maxlength="80" enterkeyhint="search">
          </div>
          <button type="submit" class="primary-btn" id="submit-btn">Pronounce</button>
        </div>
        <div class="dialect-row">
          <span class="field-label" id="dialect-label">Dialect</span>
          <div class="segmented" role="radiogroup" aria-labelledby="dialect-label" id="dialect-group">
            <button type="button" class="seg-btn is-active" data-dialect="connacht" role="radio" aria-checked="true">Connacht</button>
            <button type="button" class="seg-btn" data-dialect="munster" role="radio" aria-checked="false">Munster</button>
            <button type="button" class="seg-btn" data-dialect="ulster" role="radio" aria-checked="false">Ulster</button>
          </div>
        </div>
        <p id="dialect-blurb" class="dialect-blurb">Loading dialect notes…</p>
      </form>

      <div class="try-row" aria-label="Example words">
        <span class="try-label">Try</span>
        <button type="button" class="try-chip" data-example="Gaeilge">Gaeilge</button>
        <button type="button" class="try-chip" data-example="cailín">cailín</button>
        <button type="button" class="try-chip" data-example="leabhar">leabhar</button>
        <button type="button" class="try-chip" data-example="fuinneog">fuinneog</button>
        <button type="button" class="try-chip" data-example="samhradh">samhradh</button>
        <button type="button" class="try-chip" data-example="bhfuil">bhfuil</button>
        <button type="button" class="try-chip" data-example="aghaidh">aghaidh</button>
        <button type="button" class="try-chip" data-example="an-mhaith">an-mhaith</button>
      </div>
    </section>

    <div id="error-box" class="error-box" role="alert" hidden></div>
    <div id="live-status" class="sr-only" role="status" aria-live="polite"></div>
    <div id="loading-line" class="loading-line" role="status" hidden><span class="spinner" aria-hidden="true"></span><span>Working out the sounds…</span></div>

    <section id="result" class="result" hidden>
      <div class="result-card">
        <div class="result-head">
          <div>
            <p class="eyebrow" id="result-dialect">Connacht · Cúige Chonnacht</p>
            <h2 class="word-title" id="result-word" lang="ga">Gaeilge</h2>
          </div>
          <div class="audio-wrap">
            <button type="button" class="play-btn" id="play-btn" aria-describedby="audio-meta">
              <span class="play-icon" id="play-icon" aria-hidden="true">▶</span>
              <span id="play-label">Play pronunciation</span>
            </button>
            <p class="audio-meta" id="audio-meta">Sibéal · Conamara / Mayo · ABAIR</p>
          </div>
        </div>

        <div class="ipa-panel">
          <div class="ipa-main">
            <span class="ipa-label">IPA</span>
            <output class="ipa-text" id="ipa-output" lang="und">/ˈɡeːlʲ.ɟə/</output>
            <button type="button" class="ghost-btn" id="copy-ipa" aria-label="Copy IPA transcription">Copy</button>
          </div>
          <div class="ipa-sub">
            <div>
              <span class="mini-label">Syllables</span>
              <span class="syllable-text" id="orth-syllables" lang="ga">Gaeil · ge</span>
            </div>
            <div>
              <span class="mini-label">Phonetic syllables</span>
              <span class="ipa-syllables" id="ipa-syllables" lang="und">ˈɡeːlʲ · ɟə</span>
            </div>
            <div>
              <span class="mini-label">Stress</span>
              <span class="stress-text" id="stress-note">First syllable</span>
            </div>
          </div>
        </div>

        <div class="sound-map-section">
          <div class="section-heading">
            <h3>Sound by sound</h3>
            <p>Each spelling chunk and the sound it makes. Hover or tap one to find its rule.</p>
          </div>
          <div id="sound-map" class="sound-map"></div>
          <div class="sound-map-legend" aria-hidden="true">
            <span><i class="legend-dot" style="--cat:var(--gold)"></i>vowel</span>
            <span><i class="legend-dot" style="--cat:var(--green)"></i>consonant</span>
            <span><i class="legend-dot" style="--cat:var(--rust)"></i>lenition / eclipsis</span>
            <span><i class="legend-dot" style="--cat:var(--blue)"></i>stress &amp; rhythm</span>
          </div>
        </div>

        <div class="result-grid">
          <section class="rules-panel" aria-labelledby="rules-applied-heading">
            <div class="section-heading">
              <h3 id="rules-applied-heading">Why it sounds this way</h3>
              <p id="rules-count"></p>
            </div>
            <div id="result-rules" class="rule-list"></div>
          </section>

          <aside class="side-panel">
            <section class="dialect-compare" aria-labelledby="compare-heading">
              <h3 id="compare-heading">In the three dialects</h3>
              <div id="comparison-list" class="compare-list"></div>
              <p class="tiny">Select a dialect to switch the whole page. Same spelling, different sound.</p>
            </section>
            <section class="note-card" aria-labelledby="note-heading">
              <h3 id="note-heading">Good to know</h3>
              <p class="disclaimer" id="disclaimer"></p>
              <p class="tiny">Pronunciation audio is synthesised by <a href="https://www.abair.ie" target="_blank" rel="noopener noreferrer">ABAIR</a> at Trinity College Dublin. Pressing play sends this word to synthesis.abair.ie; nothing is sent until you do.</p>
            </section>
          </aside>
        </div>
      </div>

      <section class="keep-exploring" aria-labelledby="explore-heading">
        <h3 id="explore-heading">Keep exploring</h3>
        <p>More examples from the rules on this page — select one to pronounce it.</p>
        <div id="related-examples" class="example-grid"></div>
      </section>
    </section>
  </div>

  <!-- ============================================================ RULES -->
  <div id="view-rules" role="tabpanel" aria-labelledby="tab-rules" hidden>
    <header class="rules-hero">
      <p class="eyebrow">Reference</p>
      <h1>The rules, <em>with examples</em></h1>
      <p class="lede">Irish spelling is remarkably regular once you know what to look for: long vowels, broad and slender consonants, lenition and eclipsis, and the few places where the dialects disagree. Search or browse, then select any example to pronounce it.</p>
      <div class="rules-controls">
        <div class="input-wrap small">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="11" cy="11" r="7"></circle><path d="m20 20-3.6-3.6"></path></svg>
          <label for="rule-search" class="sr-only">Search rules and examples</label>
          <input id="rule-search" type="search" placeholder="Search rules or examples — try “bh”, “fada”, “stress”…" autocomplete="off" spellcheck="false">
        </div>
        <div id="category-chips" class="category-chips" role="group" aria-label="Filter rules by category"></div>
      </div>
      <p id="rule-count" class="rule-count" aria-live="polite"></p>
    </header>
    <div id="rules-library" class="rules-library"></div>
  </div>
</main>

<footer class="site-footer">
  <div class="footer-inner">
    <p><strong>Focal</strong> · foghraíocht na Gaeilge · a rule-based pronunciation guide for learners.</p>
    <p>Audio on demand via ABAIR · MIT License</p>
  </div>
</footer>

<audio id="audio-player" preload="none"></audio>
<div id="toast" class="toast" role="status" aria-live="polite"></div>

<script>
(function () {
  'use strict';

  var DIALECT_FALLBACK = {
    connacht: 'Stress on the first syllable. ao is /iː/; word-final -adh is a light /ə/.',
    munster: 'Long vowels pull stress rightwards. ao is /eː/; broad bh/mh is /vˠ/.',
    ulster: 'First-syllable stress. Short vowels stay short before ll/nn; word-final -adh is /uː/.'
  };
  var CATEGORY_CLASS = {
    'Vowels': 'vowel',
    'Consonants': 'consonant',
    'Lenition & eclipsis': 'lenition',
    'Stress & rhythm': 'stress'
  };
  var STRESS_LABELS = {
    'stress-first': 'First syllable',
    'stress-munster': 'Long vowel pulls stress right',
    'stress-late': 'Second syllable (learned exception)'
  };
  var DEFAULT_EXAMPLES = ['Gaeilge', 'cailín', 'leabhar', 'fuinneog', 'samhradh', 'bhfuil', 'aghaidh', 'an-mhaith'];

  var state = {
    dialect: 'connacht',
    word: 'Gaeilge',
    data: null,
    rules: [],
    categories: [],
    rulesById: {},
    dialects: {},
    view: 'lookup',
    libCategory: 'All',
    libQuery: '',
    lookupSeq: 0,
    audio: { controller: null, objectUrl: null, playing: false, busy: false }
  };

  function $(id) { return document.getElementById(id); }

  var refs = {
    wordInput: $('word-input'),
    searchForm: $('search-form'),
    submitBtn: $('submit-btn'),
    dialectGroup: $('dialect-group'),
    dialectBlurb: $('dialect-blurb'),
    errorBox: $('error-box'),
    liveStatus: $('live-status'),
    loadingLine: $('loading-line'),
    result: $('result'),
    resultDialect: $('result-dialect'),
    resultWord: $('result-word'),
    playBtn: $('play-btn'),
    playIcon: $('play-icon'),
    playLabel: $('play-label'),
    audioMeta: $('audio-meta'),
    ipaOutput: $('ipa-output'),
    copyIpa: $('copy-ipa'),
    orthSyllables: $('orth-syllables'),
    ipaSyllables: $('ipa-syllables'),
    stressNote: $('stress-note'),
    soundMap: $('sound-map'),
    resultRules: $('result-rules'),
    rulesCount: $('rules-count'),
    comparisonList: $('comparison-list'),
    disclaimer: $('disclaimer'),
    relatedExamples: $('related-examples'),
    viewLookup: $('view-lookup'),
    viewRules: $('view-rules'),
    tabLookup: $('tab-lookup'),
    tabRules: $('tab-rules'),
    brandHome: $('brand-home'),
    ruleSearch: $('rule-search'),
    categoryChips: $('category-chips'),
    ruleCount: $('rule-count'),
    rulesLibrary: $('rules-library'),
    audioPlayer: $('audio-player'),
    toast: $('toast')
  };

  var toastTimer = null;

  /* ------------------------------------------------------------ helpers */
  function el(tag, attrs) {
    var node = document.createElement(tag);
    if (attrs) {
      Object.keys(attrs).forEach(function (key) {
        var value = attrs[key];
        if (value === null || value === undefined || value === false) return;
        if (key === 'class') node.className = value;
        else if (key === 'text') node.textContent = value;
        else if (key === 'dataset') Object.keys(value).forEach(function (dk) { node.dataset[dk] = value[dk]; });
        else node.setAttribute(key, value === true ? '' : value);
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
    refs.toast.classList.toggle('is-error', !!isError);
    refs.toast.classList.add('is-show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { refs.toast.classList.remove('is-show'); }, isError ? 3800 : 2200);
  }

  function prefersReducedMotion() {
    return window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  }

  function fetchJSON(url) {
    return fetch(url, { headers: { 'Accept': 'application/json' } }).then(function (res) {
      return res.json().catch(function () { return {}; }).then(function (body) {
        if (!res.ok) throw new Error(body.error || ('Request failed (' + res.status + ')'));
        return body;
      });
    }, function () {
      throw new Error('Could not reach the Focal server. Is it still running?');
    });
  }

  /* ------------------------------------------------------------ dialect */
  function setDialect(dialect, opts) {
    if (!dialect) return;
    state.dialect = dialect;
    applyDialectUI();
    if (opts && opts.relookup && state.data) {
      lookup(state.data.word, dialect, { scroll: false, updateUrl: true, focusResult: false });
    }
  }

  function applyDialectUI() {
    var buttons = refs.dialectGroup.querySelectorAll('[data-dialect]');
    buttons.forEach(function (btn) {
      var active = btn.dataset.dialect === state.dialect;
      btn.classList.toggle('is-active', active);
      btn.setAttribute('aria-checked', active ? 'true' : 'false');
    });
    var info = state.dialects[state.dialect];
    refs.dialectBlurb.textContent = (info && info.blurb) || DIALECT_FALLBACK[state.dialect] || '';
  }

  /* ------------------------------------------------------------ views & URL */
  function buildUrl() {
    var params = new URLSearchParams();
    var word = state.data ? state.data.word : state.word;
    if (word) {
      params.set('word', word);
      params.set('dialect', state.dialect);
    }
    var qs = params.toString();
    return location.pathname + (qs ? '?' + qs : '') + (state.view === 'rules' ? '#rules' : '');
  }

  function updateUrl() {
    try { history.replaceState(null, '', buildUrl()); } catch (e) { /* file:// or sandboxed */ }
  }

  function switchView(view, update) {
    state.view = view;
    refs.viewLookup.hidden = view !== 'lookup';
    refs.viewRules.hidden = view !== 'rules';
    refs.tabLookup.classList.toggle('is-active', view === 'lookup');
    refs.tabRules.classList.toggle('is-active', view === 'rules');
    refs.tabLookup.setAttribute('aria-selected', view === 'lookup' ? 'true' : 'false');
    refs.tabRules.setAttribute('aria-selected', view === 'rules' ? 'true' : 'false');
    if (update !== false) {
      updateUrl();
      window.scrollTo({ top: 0, behavior: prefersReducedMotion() ? 'auto' : 'smooth' });
    }
  }

  /* ------------------------------------------------------------ lookup */
  function showError(message) {
    refs.errorBox.textContent = message;
    refs.errorBox.hidden = false;
  }

  function clearError() {
    refs.errorBox.hidden = true;
    refs.errorBox.textContent = '';
  }

  function setLoading(on) {
    refs.loadingLine.hidden = !on;
    refs.submitBtn.disabled = on;
    refs.submitBtn.textContent = on ? 'Pronouncing…' : 'Pronounce';
    if (state.data) refs.result.setAttribute('aria-busy', on ? 'true' : 'false');
  }

  function lookup(word, dialect, opts) {
    opts = opts || {};
    var query = String(word || '').trim();
    if (!query) {
      showError('Type an Irish word to hear how it is said — for example “Gaeilge” or “cailín”.');
      refs.result.hidden = true;
      refs.wordInput.focus();
      return;
    }
    var seq = ++state.lookupSeq;
    clearError();
    setLoading(true);
    var url = '/api/pronounce?word=' + encodeURIComponent(query) + '&dialect=' + encodeURIComponent(dialect);
    fetchJSON(url).then(function (data) {
      if (seq !== state.lookupSeq) return;
      state.word = data.word;
      state.dialect = data.dialect;
      state.data = data;
      stopAudio();
      applyDialectUI();
      renderResult(data);
      setLoading(false);
      if (opts.updateUrl !== false) updateUrl();
      if (opts.scroll) {
        setTimeout(function () {
          var rect = refs.result.getBoundingClientRect();
          if (rect.top < 60 || rect.top > window.innerHeight * 0.72) {
            refs.result.scrollIntoView({ behavior: prefersReducedMotion() ? 'auto' : 'smooth', block: 'start' });
          }
        }, 40);
      }
    }).catch(function (err) {
      if (seq !== state.lookupSeq) return;
      setLoading(false);
      state.data = null;
      refs.result.hidden = true;
      refs.liveStatus.textContent = '';
      showError(err.message || 'Could not pronounce that word.');
    });
  }

  function categoryClassForRule(ruleId) {
    var rule = state.rulesById[ruleId];
    return CATEGORY_CLASS[rule && rule.category] || 'consonant';
  }

  function categoryClassForCategory(category) {
    return CATEGORY_CLASS[category] || 'consonant';
  }

  function renderResult(data) {
    refs.resultDialect.textContent = data.dialect_label + ' · ' + data.dialect_ga;
    refs.resultWord.textContent = data.display_word;
    refs.ipaOutput.textContent = data.ipa;

    /* syllables */
    refs.orthSyllables.textContent = titleCase(data.orth_display || data.orth_syllables.join(' · '));
    refs.ipaSyllables.textContent = data.syllables.join(' · ');

    var stressId = data.applied_rules.filter(function (r) { return r.indexOf('stress-') === 0; })[0];
    var stressText = STRESS_LABELS[stressId] || 'First syllable';
    if (data.applied_rules.indexOf('compound-stress') !== -1) stressText = 'Final element of the compound';
    refs.stressNote.textContent = stressText;

    /* audio */
    refs.audioMeta.textContent = data.audio.speaker + ' · ' + data.audio.region + ' · ABAIR';

    /* sound map */
    refs.soundMap.replaceChildren();
    data.tokens.forEach(function (tok) {
      var cls = 'sound-token ' + (tok.silent ? 'is-silent' : 'cat-' + categoryClassForRule(tok.rule));
      var button = el('button', {
        type: 'button',
        class: cls,
        title: tok.silent ? 'Silent in this position' : 'Show the rule for “' + tok.text + '”',
        'aria-label': '“' + tok.text + '” sounds ' + (tok.silent ? 'silent' : tok.ipa),
        dataset: { rules: tok.rules.join(' '), primary: tok.rule }
      },
        el('span', { class: 'tok-text', text: tok.text }),
        el('span', { class: 'tok-ipa', text: tok.silent ? 'silent' : tok.ipa })
      );
      refs.soundMap.append(button);
    });

    /* rule cards */
    refs.resultRules.replaceChildren();
    data.rules.forEach(function (rule) {
      var card = el('article', {
        class: 'applied-rule cat-' + categoryClassForCategory(rule.category),
        dataset: { ruleId: rule.id }
      });
      var head = el('div', { class: 'rule-head' },
        el('span', { class: 'cat-pill', text: rule.category }),
        el('h4', { text: rule.title })
      );
      card.append(head, el('p', { text: rule.summary }));

      if (rule.chunks && rule.chunks.length) {
        var row = el('div', { class: 'chunk-row' });
        rule.chunks.forEach(function (chunk) {
          row.append(el('span', { class: 'chunk' + (chunk.silent ? ' is-silent' : '') },
            el('span', { class: 'chunk-source', text: chunk.text }),
            el('span', { class: 'chunk-arrow', 'aria-hidden': 'true', text: '→' }),
            el('span', { class: 'chunk-ipa', text: chunk.silent ? 'silent' : chunk.ipa })
          ));
        });
        card.append(row);
      }

      if (rule.examples && rule.examples.length) {
        var exRow = el('div', { class: 'rule-examples' }, el('span', { class: 'mini-label', text: 'Examples' }));
        rule.examples.forEach(function (example) {
          var btn = el('button', { type: 'button', class: 'example-chip', text: example, title: 'Pronounce “' + example + '”' });
          btn.addEventListener('click', function () { pronounceExample(example); });
          exRow.append(btn);
        });
        card.append(exRow);
      }

      var link = el('button', { type: 'button', class: 'rule-link', text: 'Open in rules library →' });
      link.addEventListener('click', function () { openRuleInLibrary(rule.id); });
      card.append(link);
      refs.resultRules.append(card);
    });
    var n = data.rules.length;
    refs.rulesCount.textContent = n + (n === 1 ? ' rule applied' : ' rules applied');

    /* comparison */
    refs.comparisonList.replaceChildren();
    data.comparison.forEach(function (item) {
      var btn = el('button', {
        type: 'button',
        class: 'compare-item' + (item.current ? ' is-active' : ''),
        'aria-pressed': item.current ? 'true' : 'false',
        title: 'Switch to ' + item.label
      },
        el('span', { class: 'compare-name' },
          el('strong', { text: item.label }),
          el('small', { text: item.ga })
        ),
        el('span', { class: 'compare-ipa', text: item.ipa })
      );
      btn.addEventListener('click', function () {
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
      var btn = el('button', { type: 'button', class: 'example-chip', text: w, title: 'Pronounce “' + w + '”' });
      btn.addEventListener('click', function () { pronounceExample(w); });
      refs.relatedExamples.append(btn);
    });

    refs.result.hidden = false;
    refs.result.setAttribute('aria-busy', 'false');
    refs.liveStatus.textContent = data.display_word + ' in ' + data.dialect_label + ': '
      + data.ipa + '. ' + n + (n === 1 ? ' rule applied.' : ' rules applied.');
  }

  function pronounceExample(word) {
    refs.wordInput.value = word;
    switchView('lookup', false);
    lookup(word, state.dialect, { scroll: true, updateUrl: true });
  }

  /* ------------------------------------------------------------ highlighting */
  function highlightRule(ruleId, on) {
    if (!ruleId) return;
    refs.resultRules.querySelectorAll('.applied-rule').forEach(function (card) {
      card.classList.toggle('is-highlight', on && card.dataset.ruleId === ruleId);
    });
    refs.soundMap.querySelectorAll('.sound-token').forEach(function (tok) {
      var rules = (tok.dataset.rules || '').split(' ');
      tok.classList.toggle('is-highlight', on && rules.indexOf(ruleId) !== -1);
    });
  }

  /* ------------------------------------------------------------ audio */
  function resetAudioUI() {
    state.audio.busy = false;
    state.audio.playing = false;
    refs.playBtn.disabled = false;
    refs.playBtn.classList.remove('is-playing');
    refs.playIcon.textContent = '▶';
    refs.playLabel.textContent = 'Play pronunciation';
  }

  function stopAudio() {
    if (state.audio.controller) {
      try { state.audio.controller.abort(); } catch (e) { /* ignore */ }
      state.audio.controller = null;
    }
    try { refs.audioPlayer.pause(); } catch (e) { /* ignore */ }
    refs.audioPlayer.removeAttribute('src');
    try { refs.audioPlayer.load(); } catch (e) { /* ignore */ }
    if (state.audio.objectUrl) {
      URL.revokeObjectURL(state.audio.objectUrl);
      state.audio.objectUrl = null;
    }
    resetAudioUI();
  }

  function toggleAudio() {
    if (!state.data) return;
    if (state.audio.playing) {
      stopAudio();
      return;
    }
    if (state.audio.busy) return;
    var controller = new AbortController();
    state.audio.controller = controller;
    state.audio.busy = true;
    refs.playBtn.disabled = true;
    refs.playIcon.textContent = '…';
    refs.playLabel.textContent = 'Synthesising…';
    fetch(state.data.audio.url, { signal: controller.signal }).then(function (res) {
      if (res.ok) return res.blob();
      return res.json().catch(function () { return {}; }).then(function (body) {
        throw new Error(body.error || 'Audio is unavailable right now.');
      });
    }).then(function (blob) {
      if (controller.signal.aborted) return;
      state.audio.busy = false;
      state.audio.controller = null;
      if (state.audio.objectUrl) URL.revokeObjectURL(state.audio.objectUrl);
      state.audio.objectUrl = URL.createObjectURL(blob);
      refs.audioPlayer.src = state.audio.objectUrl;
      refs.playBtn.disabled = false;
      return refs.audioPlayer.play();
    }).catch(function (err) {
      if (err && err.name === 'AbortError') return;
      state.audio.busy = false;
      state.audio.controller = null;
      resetAudioUI();
      showToast((err && err.message) || 'Audio is unavailable right now.', true);
    });
  }

  /* ------------------------------------------------------------ rules library */
  function renderCategoryChips() {
    refs.categoryChips.replaceChildren();
    var counts = {};
    state.rules.forEach(function (r) { counts[r.category] = (counts[r.category] || 0) + 1; });
    var cats = ['All'].concat(state.categories);
    cats.forEach(function (cat) {
      var count = cat === 'All' ? state.rules.length : (counts[cat] || 0);
      var btn = el('button', { type: 'button', class: 'cat-filter' + (state.libCategory === cat ? ' is-active' : ''), 'aria-pressed': state.libCategory === cat ? 'true' : 'false' },
        cat, el('span', { class: 'n', text: String(count) })
      );
      btn.addEventListener('click', function () {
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
      if (state.libCategory !== 'All' && rule.category !== state.libCategory) return false;
      if (!q) return true;
      var haystack = [rule.id, rule.title, rule.summary, rule.category].concat(rule.examples || []).join(' ').toLowerCase();
      return haystack.indexOf(q) !== -1;
    });
    refs.ruleCount.textContent = 'Showing ' + filtered.length + ' of ' + state.rules.length + ' rules'
      + (state.libCategory !== 'All' ? ' in ' + state.libCategory : '')
      + (q ? ' matching “' + state.libQuery.trim() + '”' : '') + '.';
    refs.rulesLibrary.replaceChildren();
    if (!filtered.length) {
      refs.rulesLibrary.append(el('div', { class: 'empty-state' },
        el('strong', { text: 'No rules match that search.' }),
        'Try a different spelling, a word such as “leabhar”, or clear the filters.'
      ));
      return;
    }
    filtered.forEach(function (rule) {
      var card = el('article', {
        class: 'library-rule cat-' + categoryClassForCategory(rule.category),
        id: 'rule-' + rule.id,
        dataset: { ruleId: rule.id }
      });
      var head = el('div', { class: 'rule-head' },
        el('span', { class: 'cat-pill', text: rule.category }),
        el('h3', { text: rule.title })
      );
      if (rule.dialect_sensitive) head.append(el('span', { class: 'vary-pill', text: 'Varies by dialect' }));
      card.append(head, el('p', { text: rule.summary }));
      if (rule.examples && rule.examples.length) {
        var row = el('div', { class: 'rule-examples' }, el('span', { class: 'mini-label', text: 'Hear it' }));
        rule.examples.forEach(function (example) {
          var btn = el('button', { type: 'button', class: 'example-chip', text: example, title: 'Pronounce “' + example + '”' });
          btn.addEventListener('click', function () { pronounceExample(example); });
          row.append(btn);
        });
        card.append(row);
      }
      refs.rulesLibrary.append(card);
    });
  }

  function openRuleInLibrary(ruleId) {
    state.libCategory = 'All';
    state.libQuery = '';
    refs.ruleSearch.value = '';
    renderCategoryChips();
    renderRulesLibrary();
    switchView('rules', true);
    setTimeout(function () {
      var card = document.getElementById('rule-' + ruleId);
      if (!card) return;
      card.scrollIntoView({ behavior: prefersReducedMotion() ? 'auto' : 'smooth', block: 'center' });
      card.classList.add('is-flash');
      setTimeout(function () { card.classList.remove('is-flash'); }, 1800);
    }, 80);
  }

  function copyIpa() {
    if (!state.data) return;
    var text = state.data.ipa;
    function fallback() {
      var ta = document.createElement('textarea');
      ta.value = text;
      ta.setAttribute('readonly', '');
      ta.style.position = 'fixed';
      ta.style.opacity = '0';
      document.body.append(ta);
      ta.select();
      try { document.execCommand('copy'); showToast('IPA copied to clipboard'); }
      catch (e) { showToast('Could not copy — select the IPA and copy it manually.', true); }
      ta.remove();
    }
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(function () { showToast('IPA copied to clipboard'); }, fallback);
    } else {
      fallback();
    }
  }

  /* ------------------------------------------------------------ events */
  function bindEvents() {
    refs.searchForm.addEventListener('submit', function (event) {
      event.preventDefault();
      lookup(refs.wordInput.value, state.dialect, { scroll: true, updateUrl: true });
    });

    refs.dialectGroup.addEventListener('click', function (event) {
      var btn = event.target.closest('[data-dialect]');
      if (!btn) return;
      setDialect(btn.dataset.dialect, { relookup: !!state.data });
      if (!state.data) updateUrl();
    });

    document.querySelectorAll('.try-chip').forEach(function (chip) {
      chip.addEventListener('click', function () { pronounceExample(chip.dataset.example); });
    });

    refs.tabLookup.addEventListener('click', function () { switchView('lookup'); });
    refs.tabRules.addEventListener('click', function () { switchView('rules'); });
    refs.brandHome.addEventListener('click', function () { switchView('lookup'); });

    refs.copyIpa.addEventListener('click', copyIpa);
    refs.playBtn.addEventListener('click', toggleAudio);

    refs.audioPlayer.addEventListener('playing', function () {
      state.audio.busy = false;
      state.audio.playing = true;
      refs.playBtn.disabled = false;
      refs.playBtn.classList.add('is-playing');
      refs.playIcon.textContent = '■';
      refs.playLabel.textContent = 'Stop audio';
    });
    refs.audioPlayer.addEventListener('pause', function () {
      if (refs.audioPlayer.ended) return;
      resetAudioUI();
    });
    refs.audioPlayer.addEventListener('ended', function () { resetAudioUI(); });
    refs.audioPlayer.addEventListener('error', function () {
      if (!refs.audioPlayer.getAttribute('src')) return;
      resetAudioUI();
      showToast('Playback failed. Please try again.', true);
    });

    refs.ruleSearch.addEventListener('input', function () {
      state.libQuery = refs.ruleSearch.value;
      renderRulesLibrary();
    });

    /* Hover / focus a sound to find its rule, and the other way round. */
    refs.soundMap.addEventListener('mouseover', function (e) {
      var t = e.target.closest('.sound-token');
      if (t) highlightRule(t.dataset.primary, true);
    });
    refs.soundMap.addEventListener('mouseout', function (e) {
      var t = e.target.closest('.sound-token');
      if (t && !(e.relatedTarget && t.contains(e.relatedTarget))) highlightRule(t.dataset.primary, false);
    });
    refs.soundMap.addEventListener('focusin', function (e) {
      var t = e.target.closest('.sound-token');
      if (t) highlightRule(t.dataset.primary, true);
    });
    refs.soundMap.addEventListener('focusout', function (e) {
      var t = e.target.closest('.sound-token');
      if (t) highlightRule(t.dataset.primary, false);
    });
    refs.soundMap.addEventListener('click', function (e) {
      var t = e.target.closest('.sound-token');
      if (!t) return;
      var card = refs.resultRules.querySelector('.applied-rule[data-rule-id="' + t.dataset.primary + '"]');
      if (card) card.scrollIntoView({ behavior: prefersReducedMotion() ? 'auto' : 'smooth', block: 'nearest' });
    });
    refs.resultRules.addEventListener('mouseover', function (e) {
      var card = e.target.closest('.applied-rule');
      if (card) highlightRule(card.dataset.ruleId, true);
    });
    refs.resultRules.addEventListener('mouseout', function (e) {
      var card = e.target.closest('.applied-rule');
      if (card && !(e.relatedTarget && card.contains(e.relatedTarget))) highlightRule(card.dataset.ruleId, false);
    });

    /* "/" focuses the search box from anywhere outside an input. */
    document.addEventListener('keydown', function (e) {
      if (e.key !== '/' || e.metaKey || e.ctrlKey || e.altKey) return;
      var tag = (document.activeElement && document.activeElement.tagName) || '';
      if (tag === 'INPUT' || tag === 'TEXTAREA') return;
      if (state.view === 'lookup') {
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
    var urlDialect = (params.get('dialect') || '').toLowerCase();
    if (['connacht', 'munster', 'ulster'].indexOf(urlDialect) !== -1) state.dialect = urlDialect;
    var urlWord = params.get('word');
    if (urlWord) refs.wordInput.value = urlWord;
    applyDialectUI();

    fetchJSON('/api/rules').then(function (lib) {
      state.rules = lib.rules || [];
      state.categories = lib.categories || [];
      state.dialects = lib.dialects || {};
      state.rulesById = {};
      state.rules.forEach(function (r) { state.rulesById[r.id] = r; });
      renderCategoryChips();
      renderRulesLibrary();
      applyDialectUI();
    }).catch(function (err) {
      refs.rulesLibrary.replaceChildren(el('div', { class: 'empty-state' }, el('strong', { text: 'Rules could not be loaded.' }), err.message || ''));
    });

    var initialWord = urlWord || 'Gaeilge';
    if (location.hash === '#rules') {
      switchView('rules', false);
      lookup(initialWord, state.dialect, { scroll: false, updateUrl: false });
    } else {
      lookup(initialWord, state.dialect, { scroll: false, updateUrl: false });
    }
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
</script>
</body>
</html>
"""


# --------------------------------------------------------------------------
# HTTP server
# --------------------------------------------------------------------------
class FocalHandler(BaseHTTPRequestHandler):
    server_version = "Focal/1.0"

    def log_message(self, fmt, *args):  # quieter, single-line access log
        if getattr(self.server, "quiet", False):
            return
        sys.stderr.write("  %s %s\n" % (self.command, self.path.split("?")[0]))

    # -- helpers ---------------------------------------------------------
    def _send(self, status, body: bytes, content_type: str, extra=None):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        if self.command != "HEAD":
            try:
                self.wfile.write(body)
            except (BrokenPipeError, ConnectionResetError):
                pass

    def _json(self, status, obj, extra=None):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        hdrs = {"Cache-Control": "no-store"}
        hdrs.update(extra or {})
        self._send(status, body, "application/json; charset=utf-8", hdrs)

    def _error(self, status, message):
        self._json(status, {"error": message})

    # -- routes ----------------------------------------------------------
    def do_GET(self):
        parsed = urllib.parse.urlsplit(self.path)
        path = parsed.path
        query = urllib.parse.parse_qs(parsed.query)
        try:
            if path in ("/", "/index.html"):
                body = APP_HTML.encode("utf-8")
                csp = (
                    "default-src 'self'; style-src 'unsafe-inline'; "
                    "script-src 'unsafe-inline'; img-src 'self' data:; "
                    "media-src 'self' blob:; connect-src 'self'; "
                    "base-uri 'none'; form-action 'none'"
                )
                self._send(200, body, "text/html; charset=utf-8", {
                    "Cache-Control": "no-cache",
                    "Content-Security-Policy": csp,
                    "X-Frame-Options": "DENY",
                })
            elif path == "/favicon.ico":
                self._send(204, b"", "image/x-icon")
            elif path == "/api/rules":
                self._json(200, list_rules())
            elif path == "/api/pronounce":
                self._handle_pronounce(query)
            elif path == "/api/audio":
                self._handle_audio(query)
            elif path == "/api/health":
                self._json(200, {"ok": True, "dialects": list(DIALECTS)})
            else:
                if path.startswith("/api/"):
                    self._error(404, "No such API route.")
                else:
                    self._send(404, b"Not found", "text/plain; charset=utf-8")
        except Exception as exc:  # keep the server alive, report cleanly
            sys.stderr.write(f"  error handling {path}: {exc!r}\n")
            try:
                self._error(500, "Something went wrong on the server.")
            except Exception:
                pass

    do_HEAD = do_GET

    def _param(self, query, *names):
        for name in names:
            if name in query and query[name]:
                return query[name][0]
        return None

    def _handle_pronounce(self, query):
        raw = self._param(query, "word", "q", "text")
        dialect = (self._param(query, "dialect") or DEFAULT_DIALECT).lower()
        if dialect not in DIALECTS:
            self._error(400, "Unknown dialect. Choose connacht, munster or ulster.")
            return
        if raw is None:
            self._error(400, "Missing 'word' parameter.")
            return
        try:
            result = pronounce(raw, dialect)
        except PronunciationError as exc:
            self._error(400, str(exc))
            return
        self._json(200, result)

    def _handle_audio(self, query):
        raw = self._param(query, "text", "word", "q")
        dialect = (self._param(query, "dialect") or DEFAULT_DIALECT).lower()
        if dialect not in DIALECTS:
            self._error(400, "Unknown dialect.")
            return
        if raw is None:
            self._error(400, "Missing 'text' parameter.")
            return
        try:
            text = normalize_text(raw)
            validate_normalized(text)
        except PronunciationError as exc:
            self._error(400, str(exc))
            return
        if getattr(self.server, "no_audio", False):
            self._error(503, "Audio is disabled on this server.")
            return
        try:
            audio, _phonemes = fetch_abair_audio(text, dialect)
        except TTSError as exc:
            self._error(502, str(exc))
            return
        self._send(200, audio, "audio/wav", {
            "Cache-Control": "private, max-age=86400",
            "Content-Disposition": 'inline; filename="focal.wav"',
        })


class FocalServer(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True

    def __init__(self, addr, handler, quiet=False, no_audio=False):
        self.quiet = quiet
        self.no_audio = no_audio
        super().__init__(addr, handler)


def _print_cli(words, dialect):
    for word in words:
        try:
            r = pronounce(word, dialect)
        except PronunciationError as exc:
            print(f"{word}: {exc}", file=sys.stderr)
            continue
        print(f"{r['display_word']}  [{r['dialect_label']}]  {r['ipa']}")
        for rule in r["rules"]:
            chunks = "  ".join(
                f"{c['text']} → {'silent' if c['silent'] else c['ipa']}" for c in rule["chunks"]
            )
            line = f"  • {rule['title']}"
            if chunks:
                line += f"   ({chunks})"
            print(line)


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="focal.py",
        description="Focal — Irish pronunciation, explained (web app + CLI).",
    )
    parser.add_argument("words", nargs="*", help="words to pronounce in the terminal, then exit")
    parser.add_argument("--dialect", "-d", choices=list(DIALECTS), default=DEFAULT_DIALECT,
                        help="dialect for CLI output (default: connacht)")
    parser.add_argument("--host", default="127.0.0.1", help="address to bind (default: 127.0.0.1)")
    parser.add_argument("--port", "-p", type=int, default=8765, help="port (default: 8765)")
    parser.add_argument("--no-browser", action="store_true", help="do not open a browser on start")
    parser.add_argument("--no-audio", action="store_true", help="disable the ABAIR audio proxy")
    parser.add_argument("--quiet", action="store_true", help="suppress request logging")
    args = parser.parse_args(argv)

    if args.words:
        _print_cli(args.words, args.dialect)
        return 0

    url_host = "127.0.0.1" if args.host in ("0.0.0.0", "::") else args.host
    url = f"http://{url_host}:{args.port}/"
    try:
        server = FocalServer((args.host, args.port), FocalHandler,
                             quiet=args.quiet, no_audio=args.no_audio)
    except OSError as exc:
        print(f"Could not start the server on {args.host}:{args.port}: {exc}", file=sys.stderr)
        print("Try another port, for example: python3 focal.py --port 8766", file=sys.stderr)
        return 1
    actual_port = server.server_address[1]
    url = f"http://{url_host}:{actual_port}/"
    print()
    print("  Focal — Irish pronunciation, explained")
    print(f"  Open {url}")
    print(f"  Dialects: {', '.join(m['label'] for m in DIALECTS.values())}  ·  "
          f"Audio: {'ABAIR (on demand)' if not args.no_audio else 'disabled'}")
    print("  Press Ctrl+C to stop.\n")
    if not args.no_browser and not os.environ.get("FOCAL_NO_BROWSER"):
        import webbrowser
        threading.Timer(0.4, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n  Stopped.")
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
