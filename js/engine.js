export const DIALECTS = {
  "connacht": {
    "label": "Connacht",
    "ga": "Cúige Chonnacht",
    "region": "Conamara / Mayo",
    "voice": "ga_CO_snc_piper",
    "speaker": "Sibéal",
    "blurb": "Stress on the first syllable. ao is /iː/; word-final -adh is a light /ə/."
  },
  "munster": {
    "label": "Munster",
    "ga": "Cúige Mumhan",
    "region": "Corca Dhuibhne / An Rinn",
    "voice": "ga_MU_nnc_piper",
    "speaker": "Neasa",
    "blurb": "Long vowels pull stress rightwards. ao is /eː/; broad bh/mh is /vˠ/."
  },
  "ulster": {
    "label": "Ulster",
    "ga": "Cúige Uladh",
    "region": "Tír Chonaill",
    "voice": "ga_UL_anb_piper",
    "speaker": "Áine",
    "blurb": "First-syllable stress. Short vowels stay short before ll/nn; word-final -adh is /uː/."
  }
};

export const RULE_CATEGORIES = ["Vowels", "Consonants", "Lenition & eclipsis", "Stress & rhythm"];

export const RULES = [
  {"id": "fada", "category": "Vowels", "title": "The fada makes a vowel long", "summary": "An acute accent (síneadh fada) lengthens the vowel: á /aː/, é /eː/, í /iː/, ó /oː/, ú /uː/. A fada also wins over unstressed reduction — long vowels stay long in every syllable. Unaccented vowels beside it (as in éa, eá, ái, iú) are usually silent markers of consonant quality.", "examples": ["bád", "sé", "bí", "bó", "úll"], "dialect_sensitive": false},
  {"id": "long-i-digraph", "category": "Vowels", "title": "aí, oí, uí → /iː/", "summary": "In these digraphs the fada sits on the second vowel, and the pair is pronounced as a single long /iː/: aí, oí and uí all rhyme with í. Compare ái, ói, úi, where the fada is on the first vowel and it is that vowel which is long.", "examples": ["maígh", "gutaí", "croí", "buí", "buíon"], "dialect_sensitive": false},
  {"id": "hiatus", "category": "Vowels", "title": "iá, uá, ió, uó → two vowels", "summary": "A fada on the second vowel after i or u gives two long vowels in separate syllables: iá /iː.aː/, uá /uː.aː/, ió /iː.oː/, uó /uː.oː/. A trailing i is only a slender marker. Two accented vowels in a row (séú) are likewise both pronounced.", "examples": ["bián", "ruán", "sióg", "cruóg", "séú"], "dialect_sensitive": false},
  {"id": "ao", "category": "Vowels", "title": "ao, aoi → /iː/ or /eː/", "summary": "ao is always long. In Connacht and Ulster it is /iː/ (naoi, saol, caol); in Munster it shifts to /eː/. The i in aoi is silent.", "examples": ["caol", "saol", "naoi", "gaoth"], "dialect_sensitive": true},
  {"id": "ae", "category": "Vowels", "title": "ae, aei → /eː/", "summary": "ae is a long /eː/ digraph; an i after it is silent and only marks the following consonant as slender. Note that ae counts as a broad vowel for spelling rules, so a consonant right after it is broad (Gaelach), though an i can still make the next consonant slender (Gaeilge).", "examples": ["Gaeilge", "Gaelach", "Gaeil", "Gael"], "dialect_sensitive": false},
  {"id": "eo", "category": "Vowels", "title": "eo, eoi → /oː/", "summary": "eo is normally long /oː/, even without a fada (ceol, dreoilín, teolaí). A small set of everyday words keeps a short /ɔ/: seo, anseo, deoch and eochair.", "examples": ["ceol", "dreoilín", "seo", "deoch", "eochair"], "dialect_sensitive": false},
  {"id": "ia-ua", "category": "Vowels", "title": "ia, ua → /iə/, /uə/", "summary": "ia and ua are diphthongs: the first element is a short glide [i] or [u] and the stress falls on the second element [ə]. A trailing i (iai, uai) is silent.", "examples": ["bliain", "Dia", "fuar", "fuair", "fuaim"], "dialect_sensitive": false},
  {"id": "io", "category": "Vowels", "title": "io → /ɪ/ or /ʊ/", "summary": "Stressed io is /ɪ/ before a coronal consonant (t, d, n, s, l, r, th — fios, bior, cion, giota) and /ʊ/ before a labial or dorsal one (p, b, m, f, c, g, ng — siopa, liom, tiocfaidh, ionga).", "examples": ["fios", "bior", "giota", "siopa", "liom", "ionga"], "dialect_sensitive": false},
  {"id": "iu", "category": "Vowels", "title": "iu → /ʊ/", "summary": "iu is a short /ʊ/ (fliuch). Before bh it joins the ubh rule: tiubh is /tʲʊw/.", "examples": ["fliuch", "tiubh"], "dialect_sensitive": false},
  {"id": "ui", "category": "Vowels", "title": "ui → /ɪ/, /uː/ or /iː/", "summary": "Stressed ui is usually /ɪ/ (duine, fuinneog, cuid). Before rd, rl or rn it is long /uː/ (tuirne, duirling); before syllable-final ll, nn or word-final m it is /iː/ (coillte, puinn, suim). Unstressed ui reduces to /ə/.", "examples": ["duine", "fuinneog", "tuirne", "suim", "coillte"], "dialect_sensitive": true},
  {"id": "oi", "category": "Vowels", "title": "oi → /ɛ/, /ɔ/, /ɪ/ or /oː/", "summary": "Stressed oi is usually /ɛ/ (scoil, troid, oibre). It is /oː/ before rd, rl, rn, rr (coirnéal); /ɪ/ next to m or n (gloine, roimh, anois); /ɔ/ before r + consonant, s/ʃ or cht (cois, goirt, boichte); /əi/ (or /iː/ in Munster, /ɔ/ in Ulster) before syllable-final ll; and /iː/ (or /ɪ/ in Ulster) before syllable-final nn or -m. Unstressed oi is /ə/.", "examples": ["scoil", "troid", "coirnéal", "gloine", "anois", "cois", "coill"], "dialect_sensitive": true},
  {"id": "ei", "category": "Vowels", "title": "ei → /ɛ/, /eː/ or /ɪ/", "summary": "Stressed ei is usually /ɛ/ (ceist). Before rd, rl, rn or rr it is long /eː/ (ceird, eirleach). Before m, mh or n it is /ɪ/ (creimeadh, sceimhle, seinm). Before word-final m it is /iː/ in Connacht and Ulster but /əi/ in Munster (greim).", "examples": ["ceist", "ceird", "creimeadh", "greim"], "dialect_sensitive": true},
  {"id": "ai-ea", "category": "Vowels", "title": "ai, ea → /a/ (or /aː/ before r + consonant)", "summary": "Stressed ai and ea are short /a/ (baile, bean, leathan, ceist has ei). Before rd, rl, rn or rr they lengthen to /aː/ (airde, bearna, ceird). Before ll, nn or m the result depends on dialect — see the next rule.", "examples": ["baile", "bean", "leathan", "airde", "bearna"], "dialect_sensitive": false},
  {"id": "short-vowels", "category": "Vowels", "title": "Short vowels: a, e, i, o, u", "summary": "The short vowels are a /a/, e /ɛ/, i /ɪ/, o /ɔ/, u /ʊ/. Two contextual shifts: stressed o is /ʊ/ before n or m in the next syllable (conradh, cromóg), and stressed e is /ɪ/ before m, mh or n (as with ei).", "examples": ["bac", "te", "pic", "post", "dubh", "conradh", "cromóg"], "dialect_sensitive": false},
  {"id": "lengthening-r", "category": "Vowels", "title": "Lengthening before rd, rl, rn, rr", "summary": "A short vowel followed by rd, rl, rn or rr lengthens: a → /aː/, e → /eː/, o → /oː/, u → /uː/ (garda, orlach, bord, burla). A vowel already marked with a fada stays long regardless.", "examples": ["garda", "bord", "orlach", "burla", "murnán"], "dialect_sensitive": false},
  {"id": "ll-nn-lengthening", "category": "Vowels", "title": "a, ea, o before syllable-final ll, nn, m, ng", "summary": "This is where the dialects part ways. Connacht lengthens: ea/a → /aː/, o → /uː/ before nn/m/ng and /əu/ before ll. Munster diphthongises to /əu/ (and keeps /uː/ before ng). Ulster leaves a short (a → /a/, o → /ɔ/) except ea before nn, which fronts to /iː/. Compare ceann, mall, poll, trom, long, fonn.", "examples": ["ceann", "mall", "feanntach", "poll", "trom", "long"], "dialect_sensitive": true},
  {"id": "i-before-ll-nn-m", "category": "Vowels", "title": "i → /iː/ before syllable-final ll, nn or -m", "summary": "Stressed i lengthens to /iː/ before syllable-final ll or nn, or word-final m: cill, cinnte, im. Before a vowel or other consonants it stays short /ɪ/ (pic, ifreann, imeacht).", "examples": ["cill", "cinnte", "im", "pic", "imeacht"], "dialect_sensitive": false},
  {"id": "unstressed-reduction", "category": "Vowels", "title": "Unstressed short vowels become /ə/", "summary": "Every short vowel (a, e, i, o, u, ea, ai, oi, ui …) in an unstressed syllable reduces to a light schwa /ə/: míle, agus, obair, Domhnach, Gaeilge. Long vowels and the special word-final endings keep their length.", "examples": ["míle", "agus", "obair", "Domhnach", "Gaeilge"], "dialect_sensitive": false},
  {"id": "abh-amh", "category": "Vowels", "title": "abh, eabh, amh, eamh → /əu/ (or /oː/ in Ulster)", "summary": "A short a/ea before bh or mh becomes the diphthong /əu/ (roughly ‘ow’), and a short vowel immediately after the bh/mh is swallowed into the same syllable: leabhar, leabhair, Samhain, abhainn, Feabhra, samhradh. In Ulster, -abh- is commonly a long /oː/. If the next vowel is itself long or accented, it is not swallowed (gabháil keeps its /aː/).", "examples": ["leabhar", "leabhair", "Samhain", "samhradh", "Feabhra", "abhainn"], "dialect_sensitive": true},
  {"id": "omh-umh", "category": "Vowels", "title": "omh → /oː/, umh → /uː/", "summary": "o or u before mh lengthens, and the mh itself is silent: Domhnach /ˈd̪ˠoː.nˠəx/, comhar /koːɾˠ/, domhain /d̪ˠoːnʲ/, Mumhan /mˠuːnˠ/, cumhra /ˈkuː.ɾˠə/, ciumhais /cuːʃ/. A short vowel directly after the mh (as in comhar, Mumhan, ciumhais) belongs to the same syllable.", "examples": ["Domhnach", "comhar", "domhain", "Mumhan", "cumhra", "ciumhais"], "dialect_sensitive": false},
  {"id": "odh-ogh-obh", "category": "Vowels", "title": "obh, odh, ogh → /əu/", "summary": "For short o (not ó or oi), obh, odh and ogh give /əu/ — like abh: bodhar, doghra, lobhra, obair has a single b. A following short vowel right after the digraph is absorbed (bodhar /bˠəuɾˠ/).", "examples": ["bodhar", "doghra", "lobhra"], "dialect_sensitive": false},
  {"id": "adh-agh", "category": "Vowels", "title": "Stressed adh, agh, aidh, aigh → /əi/", "summary": "In a stressed syllable these spellings are the diphthong /əi/ (roughly ‘eye’ with a schwa start): adharc, adhairt, aghaidh, meadhg, aidhleann. The vowel after the dh/gh is only a marker and is absorbed; a final -idh is part of the same sound (aghaidh).", "examples": ["adharc", "adhairt", "aghaidh", "meadhg"], "dialect_sensitive": false},
  {"id": "idh-igh", "category": "Vowels", "title": "idh, igh, uidh, uigh → /iː/; unstressed -aidh/-aigh → /iː/", "summary": "After i or ui (without a fada), dh/gh is silent and the vowel is long /iː/: nigh, ligh, guigh, tuillidh. Unstressed -aidh, -aigh, -idh, -igh at the end of a word also give /iː/: bacaigh, cleachtaidh. (Before a following pronoun these endings can reduce to /ə/.)", "examples": ["nigh", "ligh", "guigh", "bacaigh", "tuillidh"], "dialect_sensitive": false},
  {"id": "eidh-eigh", "category": "Vowels", "title": "eidh, eigh, oidh, oigh → /əi/", "summary": "ei/oi followed by dh or gh is the diphthong /əi/: feidhm /fʲəimʲ/, leigheas, oidhre, oigheann. A short vowel directly after the digraph joins the same syllable (oigheann).", "examples": ["feidhm", "leigheas", "oidhre", "oigheann"], "dialect_sensitive": false},
  {"id": "ubh", "category": "Vowels", "title": "ubh, iubh → /ʊw/", "summary": "A short u/i before bh stays short and the bh is vocalised to /w/ (or /vˠ/ according to dialect): dubh, ubh, tiubh. Compare the long /uː/ of umh.", "examples": ["dubh", "ubh", "tiubh"], "dialect_sensitive": false},
  {"id": "adh-unstressed", "category": "Vowels", "title": "Unstressed -adh, -eadh → /ə/ (Ulster /uː/)", "summary": "The verbal-noun and past-participle ending -adh/-eadh is unstressed. In Connacht and Munster it is a plain /ə/ (briseadh, margadh, samhradh); in Ulster it is /uː/. The d and h are not pronounced separately. After a verbal f (conditional -fadh) Connacht and Munster keep a final /x/: dhófadh /ˈɣoː.həx/; Ulster has /ə/.", "examples": ["briseadh", "margadh", "samhradh"], "dialect_sensitive": true},
  {"id": "unstressed-amh", "category": "Vowels", "title": "Unstressed -amh, -eamh → /əw/, /əvˠ/ or /uː/", "summary": "The ending -amh/-eamh is weak. Connacht finishes with /əw/ (déanamh, creideamh); Munster voices the broad mh to /əvˠ/; Ulster drops to a long /uː/.", "examples": ["déanamh", "creideamh", "acadamh"], "dialect_sensitive": true},
  {"id": "consonant-quality", "category": "Consonants", "title": "Broad and slender consonants", "summary": "Every consonant (except h) has a broad and a slender form, written with ˠ and ʲ in IPA. A consonant next to a slender vowel (e, é, i, í) is slender — the tongue is raised towards the palate; next to a broad vowel (a, á, o, ó, u, ú) it is broad — velarised. When the two sides disagree, the following vowel wins. This is the rule ‘caol le caol agus leathan le leathan’: bó /bˠoː/ vs beo /bʲoː/, bád /bˠaːd̪ˠ/ vs báid /bˠaːdʲ/.", "examples": ["bó", "beo", "bád", "báid", "cáis", "mac", "dearg", "geata"], "dialect_sensitive": false},
  {"id": "fortis-l-n", "category": "Consonants", "title": "l and n: fortis and lenis", "summary": "Irish has four l-sounds and four n-sounds. A single l/n after a vowel is the lenis l /lˠ, lʲ/ or n /nˠ, nʲ/ (béal, cailín, siúil); word-initially (and in ll, nn) it is the tenser fortis l̪ˠ/l̠ʲ, n̪ˠ/n̠ʲ (luí, naoi, poll, ceann, coill, tinneas).", "examples": ["béal", "luí", "poll", "ceann", "coill", "naoi"], "dialect_sensitive": false},
  {"id": "r-broad", "category": "Consonants", "title": "r is broad before d, h, l, n, r, s, t — and in rr", "summary": "Although slender by spelling, r is pronounced broad /ɾˠ/ before d, h, l, n, r, s or t (airde, ceird, goirt, oirthear, tuirne) and after s in a cluster (sreang). Written rr is always broad /ɾˠ/ and lengthens the preceding vowel (carr, fearr). Elsewhere r is slender /ɾʲ/ next to slender vowels (tirim, fuair, obair).", "examples": ["airde", "ceird", "goirt", "sreang", "carr", "obair"], "dialect_sensitive": false},
  {"id": "n-after-consonant", "category": "Consonants", "title": "Initial cn, gn, mn → /ɾˠ/ or /ɾʲ/", "summary": "In a word-initial cluster after a consonant other than s, n is pronounced like r: cn → /kɾ/ (cnoc, cnaipe), gn → /ɟɾʲ/ (gnéas), mn → /mɾ/ (mná). After s it stays n. The cluster takes its broad or slender colour from the following vowel.", "examples": ["cnoc", "cnaipe", "gnéas", "mná"], "dialect_sensitive": false},
  {"id": "nc-ng", "category": "Consonants", "title": "nc → /ŋk/, /ɲc/; non-initial ng → /ŋɡ/, /ɲɟ/", "summary": "n before c is a velar nasal: ancaire /ˈaŋkəɾʲə/, rinc /ɾˠɪɲc/. Inside a word ng is pronounced /ŋɡ/ or /ɲɟ/ (long, teanga, cuing); at the very start it is the eclipsis of g, so only /ŋ/ or /ɲ/ is heard (ngasúr, ngeata).", "examples": ["ancaire", "rinc", "long", "teanga", "cuing"], "dialect_sensitive": false},
  {"id": "s-clusters", "category": "Consonants", "title": "s before slender f, m, p, r stays broad", "summary": "Spelling says slender, but s keeps its broad /sˠ/ before f, m, p or r: sféar, speal, sméar, sreang. Before other slender consonants it is /ʃ/: scéal, seán, sibh.", "examples": ["sféar", "speal", "sméar", "sreang", "scéal"], "dialect_sensitive": false},
  {"id": "loan-letters", "category": "Consonants", "title": "Loanword letters: j, k, q, v, w, x, y, z", "summary": "These letters occur mainly in borrowings and names. j = /dʒ/, k = /k~c/, q = /k/, v = /w/ or /vʲ/, w = /w/, y = /j/, z = /zˠ~ʒ/. Initial x is /z/ (xileafón); elsewhere x is /ks/.", "examples": ["jab", "vóta", "veidhlín", "zú", "xileafón"], "dialect_sensitive": false},
  {"id": "eclipsis", "category": "Lenition & eclipsis", "title": "Eclipsis: bp, dt, gc, mb, nd, ng, bhf, ts", "summary": "An eclipsis pair at the start of a word makes only one sound. bp, dt and gc are pronounced as a voiced b, d, g (bpoll /bˠəul̪ˠ/, dtír /dʲiːɾʲ/, gceist /ɟɛʃtʲ/). In mb, nd and ng the nasal is pronounced and the stop is silent (mbéal /mʲeːlˠ/, ndorn /n̪ˠoːɾˠnˠ/, ngasúr /ˈŋa.sˠuːɾˠ/). bhf is pronounced like bh (bhfuil /wɪlʲ/), and ts, used after an with a mutated s, is pronounced like t (tsolais /ˈt̪ˠɔ.lˠəʃ/).", "examples": ["bpoll", "dtír", "gceist", "mbéal", "ndorn", "ngasúr", "bhfuil", "tsolais"], "dialect_sensitive": false},
  {"id": "lenition-bh-mh", "category": "Lenition & eclipsis", "title": "Lenited bh, mh", "summary": "Slender bh/mh is /vʲ/ (bhí, sibh, nimh, uimhir). Broad bh/mh is /w/ in Connacht and Ulster (bhain, mhór, lámha) and /vˠ/ in Munster (bhí is slender; bhain, ábhar, lámha become /vˠ/). After a short stressed a/e/o/u it often joins the preceding vowel — see the abh, omh, odh and ubh rules.", "examples": ["bhain", "bhí", "mhór", "lámha", "sibh", "uimhir"], "dialect_sensitive": true},
  {"id": "lenition-ch", "category": "Lenition & eclipsis", "title": "ch → /x/ or /ç/", "summary": "Broad ch is /x/ (cháis, taoiseach, loch); slender ch is /ç/ (cheist, deich, oíche). Before t, slender ch hardens to /x/: boichte /ˈbˠɔxtʲə/.", "examples": ["cháis", "cheist", "deich", "oíche", "boichte", "taoiseach"], "dialect_sensitive": false},
  {"id": "lenition-dh-gh", "category": "Lenition & eclipsis", "title": "Lenited dh, gh", "summary": "At the start of a word: broad dh/gh is /ɣ/ (dhorn, ghasúr), slender is /j/ (dhearg, gheata). Inside a word the digraph is usually silent after a broad vowel (ádh, Eoghan) and /j/ after a slender one (fáidh, dóigh). Between vowels it usually fuses with the preceding vowel (aghaidh, leigheas).", "examples": ["dhorn", "dhearg", "gheata", "ádh", "fáidh", "dóigh", "Eoghan"], "dialect_sensitive": false},
  {"id": "lenition-fh", "category": "Lenition & eclipsis", "title": "fh is silent", "summary": "Lenited f has no sound at all: fhuinneog /ˈɪn̠ʲoːɡ/, fhíon /iːnˠ/, bhfuil /wɪlʲ/ (the f in bhf is silent too).", "examples": ["fhuinneog", "fhíon", "bhfuil"], "dialect_sensitive": false},
  {"id": "lenition-sh", "category": "Lenition & eclipsis", "title": "sh → /h/", "summary": "Lenited s is pronounced /h/ and never palatalised: shiúil /huːlʲ/, Shasana /ˈhasˠənˠə/.", "examples": ["shiúil", "Shasana"], "dialect_sensitive": false},
  {"id": "lenition-ph", "category": "Lenition & eclipsis", "title": "ph → /fˠ/ or /fʲ/", "summary": "Lenited p is /f/, broad or slender to match its neighbours: pholl /fˠoːl̪ˠ/, phríosún /ˈfʲɾʲiːsˠuːnˠ/.", "examples": ["pholl", "phríosún"], "dialect_sensitive": false},
  {"id": "lenition-th", "category": "Lenition & eclipsis", "title": "th → /h/, or silent at the end", "summary": "th is /h/ normally (athair, ith, coinnithe). At the end of a word after a long vowel or diphthong it is silent: bláth /bˠlˠaː/, cliath /clʲiə/, gaoth /ɡiː/. After a short vowel it is still /h/: ith /ɪh/.", "examples": ["athair", "ith", "bláth", "cliath", "gaoth"], "dialect_sensitive": false},
  {"id": "interior-dt", "category": "Lenition & eclipsis", "title": "dt inside a word → /t/", "summary": "The eclipsis dt is only voiced at the start of a word. Inside a word d is silent and t is voiceless: greadta /ˈɟɾʲat̪ˠə/, goidte /ˈɡɛtʲə/.", "examples": ["greadta", "goidte"], "dialect_sensitive": false},
  {"id": "verbal-f", "category": "Consonants", "title": "f in verb endings → /h/", "summary": "In the future and conditional endings the f is pronounced /h/, not /f/: déanfaidh /ˈdʲeːnˠ.hiː/, déarfaidh /ˈdʲeːɾˠ.hiː/, déanfaimid, déanfar. In Connacht and Munster the conditional ending -fadh keeps a final /x/ — dhófadh /ˈɣoː.həx/; in Ulster it is usually just /ə/.", "examples": ["déanfaidh", "déarfaidh", "dhófadh", "déanfaimid", "déanfar"], "dialect_sensitive": true},
  {"id": "stress-first", "category": "Stress & rhythm", "title": "Stress on the first syllable", "summary": "In Connacht and Ulster the first syllable of a word normally carries the main stress, marked ˈ before that syllable in IPA. Long vowels in later syllables keep their length but are not stressed: Gaeilge, leathan, samhradh, fuinneog, cailín.", "examples": ["Gaeilge", "leathan", "samhradh", "fuinneog", "cailín"], "dialect_sensitive": false},
  {"id": "stress-munster", "category": "Stress & rhythm", "title": "Munster stress moves rightwards", "summary": "In Munster a long vowel or diphthong in the second or third syllable attracts the stress away from the first: cailín /kaˈlʲiːnʲ/, bádóir /bˠaːˈd̪ˠoːɾʲ/, fuinneog /fˠɪˈn̠ʲoːɡ/, cruóg /kɾˠuˈoːɡ/. The a of a final -ach also takes stress when the preceding vowel is short: bacach /bˠəˈkax/ (but Gaelach keeps first-syllable stress because ae is long).", "examples": ["cailín", "bádóir", "fuinneog", "cruóg", "bacach", "Gaelach"], "dialect_sensitive": true},
  {"id": "stress-late", "category": "Stress & rhythm", "title": "Everyday words stressed on the second syllable", "summary": "A small set of adverbs and loanwords break the first-syllable rule in every dialect: amháin /əˈwaːnʲ/, tobac /təˈbak/, amach, abhaile, amárach, arís, inniu, inné, isteach, anseo.", "examples": ["amháin", "tobac", "amach", "abhaile", "amárach", "inniu"], "dialect_sensitive": false},
  {"id": "epenthesis", "category": "Stress & rhythm", "title": "Epenthetic vowel (svarabhakti)", "summary": "In a one- or two-syllable word, an unwritten /ə/ is inserted between a sonorant (l, n, r) and a following labial or dorsal consonant (b, bh, ch, f, g, m, mh) after a short vowel: gorm /ˈɡɔɾˠəmˠ/, dearg /ˈdʲaɾˠəɡ/, dorcha /ˈd̪ˠɔɾˠəxə/, ainm /ˈanʲəmʲ/, leanbh /ˈlʲanˠəw/, marbh /mˠaɾˠəw/, airgead /ˈaɾʲəɟəd̪ˠ/. It is blocked before voiceless stops and after long vowels or diphthongs (bord, téarma).", "examples": ["gorm", "dearg", "dorcha", "ainm", "leanbh", "marbh", "airgead"], "dialect_sensitive": false},
  {"id": "compound-stress", "category": "Stress & rhythm", "title": "Compound stress", "summary": "In a hyphenated compound the final element normally takes the main stress and the earlier element a secondary stress (marked ˌ) if it has more than one syllable: an-mhaith /anˠ ˈwah/, mór-roinn /mˠoːɾˠ ˈɾˠiːnʲ/. A monosyllabic first element is left unmarked.", "examples": ["an-mhaith", "ró-mhór"], "dialect_sensitive": false},
];

// ---------------------------------------------------------------------------
// Constants and small helpers
// ---------------------------------------------------------------------------
export const DEFAULT_DIALECT = "connacht";
export const ABAIR_ENDPOINT = "https://synthesis.abair.ie/api/synthesise";

const VOWELS = new Set(Array.from("aeiouáéíóú"));
const SLENDER_VOWELS = new Set(Array.from("eiéí"));
const BROAD_VOWELS = new Set(Array.from("aáoóuú"));
const FADA = new Set(Array.from("áéíóú"));
const LONG_VOWEL = { "á": "aː", "é": "eː", "í": "iː", "ó": "oː", "ú": "uː" };
const DOTTED_LENITION = {
  "ḃ": "bh", "ċ": "ch", "ḋ": "dh", "ḟ": "fh", "ġ": "gh",
  "ṁ": "mh", "ṗ": "ph", "ṡ": "sh", "ṫ": "th",
};

export class PronunciationError extends Error {
  constructor(message) {
    super(message);
    this.name = "PronunciationError";
  }
}

export const RULES_BY_ID = Object.fromEntries(RULES.map((rule) => [rule.id, rule]));

// Words whose lexical stress falls on the second syllable in every dialect.
const LATE_STRESS_WORDS = new Set([
  "amháin", "tobac", "aréir", "arís", "amach", "abhaile", "amárach",
  "aniar", "anoir", "anall", "anonn", "anuas", "inniu", "inné", "isteach",
  "anseo", "ansin", "anois", "amáireach", "abhus",
]);

// eo is short /ɔ/ in these everyday words rather than long /oː/.
const EO_SHORT_WORDS = new Set([
  "seo", "anseo", "deoch", "deochanna", "deochraid", "eochair", "eochracha",
]);

const VERBAL_F_ENDINGS = [
  "faidh", "fidh", "fadh", "faimid", "faimis", "faimís", "fainn",
  "fimis", "fidís", "fidis", "faí", "fá", "far",
];

const SHORT_MONOPHTHONGS = new Set(["a", "ɛ", "ɪ", "ɔ", "ʊ"]);
const SONORANTS = new Set(["ɾˠ", "ɾʲ", "lˠ", "lʲ", "l̪ˠ", "l̠ʲ", "nˠ", "nʲ", "n̪ˠ", "n̠ʲ"]);
const EPENTHESIS_TRIGGERS = new Set([
  "bˠ", "bʲ", "mˠ", "mʲ", "fˠ", "fʲ", "vˠ", "vʲ", "w",
  "ɡ", "ɟ", "x", "ç", "ɣ", "ŋ", "ɲ",
]);
const ONSET_STOPS = new Set(["pˠ", "pʲ", "t̪ˠ", "tʲ", "k", "c", "bˠ", "bʲ", "d̪ˠ", "dʲ", "fˠ", "fʲ", "mˠ", "mʲ"]);
const ONSET_LIQUIDS = new Set(["lˠ", "lʲ", "l̪ˠ", "l̠ʲ", "ɾˠ", "ɾʲ", "nˠ", "nʲ", "n̪ˠ", "n̠ʲ"]);
const HIATUS = {
  "iá": [["i", "iː"], ["á", "aː"]],
  "iái": [["i", "iː"], ["ái", "aː"]],
  "uá": [["u", "uː"], ["á", "aː"]],
  "uái": [["u", "uː"], ["ái", "aː"]],
  "ió": [["i", "iː"], ["ó", "oː"]],
  "iói": [["i", "iː"], ["ói", "oː"]],
  "uó": [["u", "uː"], ["ó", "oː"]],
  "uói": [["u", "uː"], ["ói", "oː"]],
};

function isVowel(ch) { return VOWELS.has(ch); }

function has(arr, value) { return arr.includes(value); }

// ---------------------------------------------------------------------------
// Text normalisation
// ---------------------------------------------------------------------------
export function normalizeText(text) {
  if (typeof text !== "string") throw new PronunciationError("Give me a word to pronounce.");
  let s = text.trim().toLowerCase();
  s = s.replace(/[’‘`]/g, "'");
  for (const [dotted, plain] of Object.entries(DOTTED_LENITION)) {
    s = s.split(dotted).join(plain);
  }
  s = s.replace(/^[ \t\r\n.,!?;:"()[\]{}]+|[ \t\r\n.,!?;:"()[\]{}]+$/g, "");
  s = s.replace(/\s+/g, " ");
  return s.replace(/'/g, "");
}

export function validateNormalized(s) {
  if (!s) throw new PronunciationError("Type an Irish word to hear how it is said.");
  if (s.length > 80) throw new PronunciationError("That is a bit long — try a single word or a short phrase.");
  if (!/^[a-záéíóú]+(?:[-\s]+[a-záéíóú]+)*$/.test(s)) {
    throw new PronunciationError(
      "I can read Irish letters a–z and vowels with fadas (á é í ó ú), plus hyphens and spaces."
    );
  }
  if (!/[aeiouáéíóú]/.test(s)) {
    throw new PronunciationError("Irish words need at least one vowel letter — try a word like “Gaeilge”.");
  }
}

// ---------------------------------------------------------------------------
// Runs and consonant quality
// ---------------------------------------------------------------------------
function splitRuns(word) {
  const runs = [];
  let i = 0;
  while (i < word.length) {
    const kind = isVowel(word[i]) ? "V" : "C";
    let j = i + 1;
    while (j < word.length && (isVowel(word[j]) ? "V" : "C") === kind) j++;
    runs.push({ kind, text: word.slice(i, j), start: i, end: j });
    i = j;
  }
  return runs;
}

function vowelRunLong(run) {
  for (const c of run) if (FADA.has(c)) return true;
  return ["ao", "ae", "eo", "ia", "ua"].some((p) => run.includes(p));
}

function qualityAt(word, pos) {
  let left = null;
  let j = pos - 1;
  while (j >= 0) {
    const c = word[j];
    if (VOWELS.has(c)) {
      // ae is a long digraph, but leaves a following consonant broad
      if (c === "e" && j - 1 >= 0 && word[j - 1] === "a") left = "B";
      else left = SLENDER_VOWELS.has(c) ? "S" : "B";
      break;
    }
    j--;
  }
  let right = null;
  j = pos + 1;
  while (j < word.length) {
    const c = word[j];
    if (VOWELS.has(c)) {
      right = SLENDER_VOWELS.has(c) ? "S" : "B";
      break;
    }
    j++;
  }
  if (left && right) return left === right ? left : right; // the following vowel wins
  return left || right || "B";
}

function vowelExistsBefore(word, pos) {
  for (let i = 0; i < pos; i++) if (VOWELS.has(word[i])) return true;
  return false;
}

function rIsBroad(word, pos) {
  const nxt = pos + 1 < word.length ? word[pos + 1] : "";
  if (nxt && "dhlnrst".includes(nxt)) return true;
  if (pos > 0 && word[pos - 1] === "s") return true;
  return false;
}

function precedingVowelLong(word, pos) {
  let j = pos - 1;
  if (j < 0 || !VOWELS.has(word[j])) return false;
  while (j >= 0 && VOWELS.has(word[j])) j--;
  const run = word.slice(j + 1, pos);
  for (const c of run) if (FADA.has(c)) return true;
  return ["ao", "ae", "eo", "ia", "ua"].some((p) => run.includes(p));
}

function isVerbalF(word, pos) {
  if (word[pos] !== "f" || pos === 0) return false;
  for (const ending of VERBAL_F_ENDINGS) {
    if (word.endsWith(ending) && pos === word.length - ending.length) return true;
  }
  return false;
}

function tok(text, ipa, rule, kind = "consonant") {
  return {
    text, ipa, rule,
    rules: rule ? [rule] : [],
    kind,
    silent: ipa === "",
  };
}

// ---------------------------------------------------------------------------
// Consonants
// ---------------------------------------------------------------------------
function parseConsonants(word, run, start, dialect) {
  const text = run.text;
  const tokens = [];
  let k = start;
  const n = text.length;
  while (k < n) {
    const ch = text[k];
    const pos = run.start + k;

    // Word-initial eclipsis and the particle-driven ts- spelling.
    if (pos === 0) {
      if (text.startsWith("bhf", k)) {
        const q = qualityAt(word, pos);
        const ipa = q === "B" ? (dialect === "munster" ? "vˠ" : "w") : "vʲ";
        tokens.push(tok("bhf", ipa, "eclipsis"));
        k += 3;
        continue;
      }
      const ECL = {
        bp: ["bˠ", "bʲ"], dt: ["d̪ˠ", "dʲ"], gc: ["ɡ", "ɟ"],
        mb: ["mˠ", "mʲ"], nd: ["n̪ˠ", "n̠ʲ"], ng: ["ŋ", "ɲ"],
        ts: ["t̪ˠ", "tʲ"],
      };
      const pair = text.slice(k, k + 2);
      if (Object.prototype.hasOwnProperty.call(ECL, pair)) {
        const q = qualityAt(word, pos);
        tokens.push(tok(pair, q === "B" ? ECL[pair][0] : ECL[pair][1], "eclipsis"));
        k += 2;
        continue;
      }
    }

    // dt inside a word is voiceless: greadta, goidte.
    if (pos > 0 && text.startsWith("dt", k)) {
      const q = qualityAt(word, pos);
      tokens.push(tok("dt", q === "B" ? "t̪ˠ" : "tʲ", "interior-dt"));
      k += 2;
      continue;
    }

    // Lenited digraphs (bh, ch, dh, fh, gh, mh, ph, sh, th).
    if (k + 1 < n && text[k + 1] === "h" && "bcdfgmnpst".includes(ch)) {
      const pair = ch + "h";
      const q = qualityAt(word, pos);
      let ipa;
      let rule;
      if (pair === "ch") {
        const afterT = pos + 2 < word.length && word[pos + 2] === "t";
        ipa = (q === "B" || afterT) ? "x" : "ç";
        rule = "lenition-ch";
      } else if (pair === "bh" || pair === "mh") {
        ipa = q === "S" ? "vʲ" : (dialect === "munster" ? "vˠ" : "w");
        rule = "lenition-bh-mh";
      } else if (pair === "dh" || pair === "gh") {
        const initial = pos === 0;
        if (q === "B") ipa = initial ? "ɣ" : "";
        else ipa = "j";
        rule = "lenition-dh-gh";
      } else if (pair === "fh") {
        ipa = "";
        rule = "lenition-fh";
      } else if (pair === "ph") {
        ipa = q === "B" ? "fˠ" : "fʲ";
        rule = "lenition-ph";
      } else if (pair === "sh") {
        ipa = "h";
        rule = "lenition-sh";
      } else if (pair === "th") {
        ipa = (pos + 2 === word.length && precedingVowelLong(word, pos)) ? "" : "h";
        rule = "lenition-th";
      } else {
        tokens.push(tok(ch, singleConsonant(word, pos, ch, dialect)[0], "consonant-quality"));
        k += 1;
        continue;
      }
      tokens.push(tok(pair, ipa, rule));
      k += 2;
      continue;
    }

    // f in verb endings is pronounced /h/ (déanfaidh, dhófadh, déanfar).
    if (ch === "f" && isVerbalF(word, pos)) {
      tokens.push(tok("f", "h", "verbal-f"));
      k += 1;
      continue;
    }

    // Doubled sonorants: ll, nn, rr.
    if (k + 1 < n && text[k + 1] === ch && "lnr".includes(ch)) {
      const q = qualityAt(word, pos);
      if (ch === "l") tokens.push(tok("ll", q === "B" ? "l̪ˠ" : "l̠ʲ", "fortis-l-n"));
      else if (ch === "n") tokens.push(tok("nn", q === "B" ? "n̪ˠ" : "n̠ʲ", "fortis-l-n"));
      else tokens.push(tok("rr", "ɾˠ", "r-broad"));
      k += 2;
      continue;
    }

    // n before g or c: ng → /ŋ(ɡ)/, /ɲ(ɟ)/; nc → /ŋk/, /ɲc/.
    if (ch === "n" && k + 1 < n && "gc".includes(text[k + 1])) {
      const q = qualityAt(word, pos);
      tokens.push(tok("n", q === "B" ? "ŋ" : "ɲ", "nc-ng"));
      k += 1;
      continue;
    }

    // Initial clusters cn, gn, mn (after a consonant other than s).
    if (ch === "n" && pos > 0 && !vowelExistsBefore(word, pos)
        && word[pos - 1] !== "s" && !VOWELS.has(word[pos - 1])) {
      const q = qualityAt(word, pos);
      tokens.push(tok("n", q === "B" ? "ɾˠ" : "ɾʲ", "n-after-consonant"));
      k += 1;
      continue;
    }

    // Doubled consonants in loans (not ll/nn/rr): pronounce once.
    if (k + 1 < n && text[k + 1] === ch && "bcdfgmpstvz".includes(ch)) {
      const [ipa, rule] = singleConsonant(word, pos, ch, dialect);
      tokens.push(tok(ch + ch, ipa, rule));
      k += 2;
      continue;
    }

    const [ipa, rule] = singleConsonant(word, pos, ch, dialect);
    if (ipa === null) tokens.push(tok(ch, "", "loan-letters"));
    else tokens.push(tok(ch, ipa, rule));
    k += 1;
  }
  return tokens;
}

function singleConsonant(word, pos, ch, dialect) {
  const q = qualityAt(word, pos);
  let rule = "consonant-quality";
  let ipa = null;
  switch (ch) {
    case "b": ipa = q === "B" ? "bˠ" : "bʲ"; break;
    case "c": ipa = q === "B" ? "k" : "c"; break;
    case "d": ipa = q === "B" ? "d̪ˠ" : "dʲ"; break;
    case "f": ipa = q === "B" ? "fˠ" : "fʲ"; break;
    case "g": ipa = q === "B" ? "ɡ" : "ɟ"; break;
    case "h": ipa = "h"; break;
    case "l":
      if (!vowelExistsBefore(word, pos)) {
        ipa = q === "B" ? "l̪ˠ" : "l̠ʲ";
        rule = "fortis-l-n";
      } else ipa = q === "B" ? "lˠ" : "lʲ";
      break;
    case "m": ipa = q === "B" ? "mˠ" : "mʲ"; break;
    case "p": ipa = q === "B" ? "pˠ" : "pʲ"; break;
    case "r":
      if (q === "B" || rIsBroad(word, pos)) {
        ipa = "ɾˠ";
        rule = "r-broad";
      } else ipa = "ɾʲ";
      break;
    case "s": {
      const nxt = pos + 1 < word.length ? word[pos + 1] : "";
      if (q === "S") {
        if (nxt && "fmpr".includes(nxt)) {
          ipa = "sˠ";
          rule = "s-clusters";
        } else ipa = "ʃ";
      } else ipa = "sˠ";
      break;
    }
    case "t": ipa = q === "B" ? "t̪ˠ" : "tʲ"; break;
    case "n":
      if (!vowelExistsBefore(word, pos)) {
        ipa = q === "B" ? "n̪ˠ" : "n̠ʲ";
        rule = "fortis-l-n";
      } else ipa = q === "B" ? "nˠ" : "nʲ";
      break;
    case "v":
      ipa = q === "B" ? "w" : "vʲ";
      rule = "loan-letters";
      break;
    case "z":
      ipa = q === "B" ? "zˠ" : "ʒ";
      rule = "loan-letters";
      break;
    case "j": ipa = "dʒ"; rule = "loan-letters"; break;
    case "k": ipa = q === "B" ? "k" : "c"; rule = "loan-letters"; break;
    case "q": ipa = "k"; rule = "loan-letters"; break;
    case "w": ipa = "w"; rule = "loan-letters"; break;
    case "x": ipa = pos === 0 ? "z" : "ks"; rule = "loan-letters"; break;
    case "y": ipa = "j"; rule = "loan-letters"; break;
    default: ipa = null;
  }
  return [ipa, rule];
}

// ---------------------------------------------------------------------------
// Vowels
// ---------------------------------------------------------------------------
function makePlan(nuclei, tokens, consumeC = 0, consumeVNext = null, consumeCTrailing = null) {
  return {
    nuclei, tokens,
    consume_c_prefix: consumeC,
    consume_v_next: consumeVNext,
    consume_c_trailing: consumeCTrailing,
  };
}

function vplanSingle({
  ipa, rule, inherent = false, consumeC = 0, consumeV = false,
  consumeTrailing = false, runs = null, r = 0, extraText = "",
}) {
  let consumeVNext = null;
  let consumeCTrailing = null;
  if (consumeV && runs !== null) {
    consumeVNext = r + 2;
    if (consumeTrailing) consumeCTrailing = r + 3;
  }
  const token = {
    text: extraText, ipa, rule, rules: [rule],
    kind: "vowel", silent: false,
  };
  const nucleus = { ipa, inherent_long: !!inherent, rule, text: extraText };
  return makePlan([nucleus], [token], consumeC, consumeVNext, consumeCTrailing);
}

function canConsumeNextVowel(runs, r, nc, dg, allowTrailing = false) {
  if (nc !== dg) return [false, false];
  if (r + 2 >= runs.length || runs[r + 2].kind !== "V") return [false, false];
  const nv = runs[r + 2];
  if (vowelRunLong(nv.text)) return [false, false];
  let trailing = false;
  if (allowTrailing && r + 3 < runs.length && runs[r + 3].kind === "C") {
    if ((runs[r + 3].text === "dh" || runs[r + 3].text === "gh") && r + 3 === runs.length - 1) {
      trailing = true;
    }
  }
  return [true, trailing];
}

function computeVowelPlan(word, runs, r, dialect, flags) {
  const v = runs[r].text;
  const nc = (r + 1 < runs.length && runs[r + 1].kind === "C") ? runs[r + 1].text : "";
  const pc = (r - 1 >= 0 && runs[r - 1].kind === "C") ? runs[r - 1].text : "";
  const ncEnd = (r + 1 === runs.length - 1);
  const stressed = flags && flags.length ? flags[0] : true;
  const dg = nc.slice(0, 2);

  function consumedText(consumeV, consumeTrailing) {
    let t = v + nc.slice(0, 2);
    if (consumeV) {
      t += runs[r + 2].text;
      if (consumeTrailing) t += runs[r + 3].text;
    }
    return t;
  }

  function special(ipa, rule, inherent, consumeV, consumeTrailing = false, consumeC = 2) {
    return vplanSingle({
      ipa, rule, inherent, consumeC, consumeV, consumeTrailing, runs, r,
      extraText: consumedText(consumeV, consumeTrailing),
    });
  }

  // ---- lenited-coda vowel units ----------------------------------------
  // umh / iumh → /uː/ (Mumhan, cumhra, ciumhais)
  if (dg === "mh" && (v === "u" || v === "iu")) {
    const [cv] = canConsumeNextVowel(runs, r, nc, dg);
    return special("uː", "omh-umh", true, cv);
  }

  // omh → /oː/ (comhar, Domhnach, domhain)
  if (dg === "mh" && v === "o" && stressed) {
    const [cv] = canConsumeNextVowel(runs, r, nc, dg);
    return special("oː", "omh-umh", true, cv);
  }

  // ubh / iubh → /ʊw/ (dubh, ubh, tiubh); Munster voices broad bh to /vˠ/
  if (dg === "bh" && (v === "u" || v === "iu") && stressed) {
    return special(dialect === "munster" ? "ʊvˠ" : "ʊw", "ubh", false, false);
  }

  // obh / odh / ogh → /əu/ (bodhar, doghra, lobhra)
  if ((dg === "bh" || dg === "dh" || dg === "gh") && v === "o" && stressed) {
    const [cv, ct] = canConsumeNextVowel(runs, r, nc, dg, true);
    return special("əu", "odh-ogh-obh", true, cv, ct);
  }

  // dh / gh after a short vowel: adh, agh, aidh, aigh, eidh, eigh, oidh,
  // oigh, idh, igh, uidh, uigh.
  if ((dg === "dh" || dg === "gh") && has(["a", "ea", "ai", "e", "ei", "oi", "i", "ui", "iu"], v)) {
    // A bare word-final -dh/-gh reduces when unstressed, so it must not
    // attract Munster stress during the provisional pass.
    const bareFinal = nc === dg && r + 1 === runs.length - 1;
    if (v === "a" || v === "ea") {
      if (stressed) {
        const [cv, ct] = canConsumeNextVowel(runs, r, nc, dg, true);
        return special("əi", "adh-agh", !bareFinal, cv, ct);
      }
      // The conditional ending -fadh keeps a final /x/ in Connacht and
      // Munster (dhófadh /ˈɣoːhəx/); otherwise -adh is a plain schwa.
      if (bareFinal && v === "a" && word.endsWith("fadh") && pc.endsWith("f") && dialect !== "ulster") {
        return special("əx", "adh-unstressed", false, false);
      }
      const ipa = dialect === "ulster" ? "uː" : "ə";
      return special(ipa, "adh-unstressed", ipa === "uː", false);
    }
    if (v === "ai") {
      if (stressed) {
        const [cv, ct] = canConsumeNextVowel(runs, r, nc, dg, true);
        return special("əi", "adh-agh", !bareFinal, cv, ct);
      }
      return special("iː", "idh-igh", false, false);
    }
    if (v === "e" || v === "ei" || v === "oi") {
      if (stressed) {
        const [cv, ct] = canConsumeNextVowel(runs, r, nc, dg, true);
        return special("əi", "eidh-eigh", !bareFinal, cv, ct);
      }
      return special("iː", "idh-igh", false, false);
    }
    if (v === "i" || v === "ui" || v === "iu") {
      if (stressed) {
        const [cv, ct] = canConsumeNextVowel(runs, r, nc, dg, true);
        return special("iː", "idh-igh", !bareFinal, cv, ct);
      }
      return special("iː", "idh-igh", false, false);
    }
  }

  // abh / eabh / amh / eamh → /əu/ (leabhar, Samhain, abhainn, Feabhra)
  if ((dg === "bh" || dg === "mh") && (v === "a" || v === "ea")) {
    if (stressed) {
      // If the bh/mh is followed directly by a long/accented vowel
      // (gabháil, comhábhar), the digraph is not a diphthong unit: keep
      // the consonant and let the long vowel have its own syllable.
      const followedByLongVowel = (
        nc === dg && r + 2 < runs.length && runs[r + 2].kind === "V"
        && vowelRunLong(runs[r + 2].text)
      );
      if (!followedByLongVowel) {
        const [cv] = canConsumeNextVowel(runs, r, nc, dg);
        const bareFinal = nc === dg && r + 1 === runs.length - 1;
        const ipa = dg === "bh" ? (dialect === "ulster" ? "oː" : "əu") : "əu";
        return special(ipa, "abh-amh", !bareFinal, cv);
      }
    } else if (dg === "mh" && !(r + 2 < runs.length && runs[r + 2].kind === "V")) {
      // Only a final / pre-consonantal -amh/-eamh is an ending. If a vowel
      // follows (amháin, amharc), the mh stays a consonant.
      const ipa = { connacht: "əw", munster: "əvˠ", ulster: "uː" }[dialect];
      return special(ipa, "unstressed-amh", true, false);
    }
  }

  // ---- ordinary vowel runs ---------------------------------------------
  return regularVowelPlan(word, runs, r, dialect, flags);
}

function regularVowelPlan(word, runs, r, dialect, flags) {
  const v = runs[r].text;
  const nc = (r + 1 < runs.length && runs[r + 1].kind === "C") ? runs[r + 1].text : "";
  const pc = (r - 1 >= 0 && runs[r - 1].kind === "C") ? runs[r - 1].text : "";
  const ncEnd = (r + 1 === runs.length - 1);
  const stressed = flags && flags.length ? flags[0] : true;

  function single(ipa, rule, inherent = false) {
    return vplanSingle({ ipa, rule, inherent, runs, r, extraText: v });
  }

  // ---- vowels with a fada ----------------------------------------------
  let anyFada = false;
  for (const c of v) if (FADA.has(c)) { anyFada = true; break; }
  if (anyFada) {
    const accented = [];
    for (let i = 0; i < v.length; i++) if (FADA.has(v[i])) accented.push(i);
    if (accented.length >= 2) {
      // Two long vowels in a row: both are pronounced (séú).
      const nuclei = [];
      const tokens = [];
      accented.forEach((posInRun, idx) => {
        const start = posInRun;
        const end = idx + 1 < accented.length ? accented[idx + 1] : v.length;
        const text = v.slice(start, end);
        const ipa = LONG_VOWEL[v[posInRun]];
        const rule = "hiatus";
        tokens.push({ text, ipa, rule, rules: [rule], kind: "vowel", silent: false });
        nuclei.push({ ipa, inherent_long: true, rule, text });
      });
      return makePlan(nuclei, tokens);
    }

    if (Object.prototype.hasOwnProperty.call(HIATUS, v)) {
      const nuclei = [];
      const tokens = [];
      for (const [text, ipa] of HIATUS[v]) {
        const rule = "hiatus";
        tokens.push({ text, ipa, rule, rules: [rule], kind: "vowel", silent: false });
        nuclei.push({ ipa, inherent_long: true, rule, text });
      }
      return makePlan(nuclei, tokens);
    }

    const ipa = LONG_VOWEL[v[accented[0]]];
    const rule = has(["aí", "aío", "oí", "oío", "uí", "uío"], v) ? "long-i-digraph" : "fada";
    return single(ipa, rule, true);
  }

  // ---- unaccented long digraphs and diphthongs --------------------------
  if (v === "ao" || v === "aoi") return single(dialect === "munster" ? "eː" : "iː", "ao", true);
  if (v === "ae" || v === "aei") return single("eː", "ae", true);
  if (v === "eo" || v === "eoi") {
    if (EO_SHORT_WORDS.has(word)) return single("ɔ", "eo", false);
    return single("oː", "eo", true);
  }
  if (v === "ia" || v === "iai") return single("iə", "ia-ua", true);
  if (v === "ua" || v === "uai") return single("uə", "ia-ua", true);

  // ---- every remaining unstressed run reduces to schwa -------------------
  if (!stressed) {
    if (r === 0 && ["inniu", "inné", "isteach"].includes(word)) {
      return single("ɪ", "short-vowels", false);
    }
    return single("ə", "unstressed-reduction", false);
  }

  // ---- stressed short vowels and their digraphs --------------------------
  function startsRCluster() {
    return nc.startsWith("rd") || nc.startsWith("rl") || nc.startsWith("rn") || nc.startsWith("rr");
  }
  function syllFinalDouble(letters) {
    return nc.startsWith(letters) && (nc.length > 2 || ncEnd);
  }
  function finalM() {
    return nc === "m" && ncEnd;
  }
  function beforeLlNnM(vowel) {
    const ll = syllFinalDouble("ll");
    const nn = syllFinalDouble("nn");
    const m = finalM();
    if (vowel === "a" || vowel === "ai" || vowel === "ea") {
      if (ll || nn || m) {
        if (vowel === "ea" && dialect === "ulster") return [nn ? "iː" : "a", "ll-nn-lengthening"];
        if (dialect === "connacht") return ["aː", "ll-nn-lengthening"];
        if (dialect === "munster") return ["əu", "ll-nn-lengthening"];
        return ["a", "ll-nn-lengthening"];
      }
      return null;
    }
    if (vowel === "o") {
      if (ll) return [{ connacht: "əu", munster: "əu", ulster: "ɔ" }[dialect], "ll-nn-lengthening"];
      if (nn || m) return [{ connacht: "uː", munster: "əu", ulster: "ɔ" }[dialect], "ll-nn-lengthening"];
      if (nc.startsWith("ng")) return [{ connacht: "uː", munster: "uː", ulster: "ɔ" }[dialect], "ll-nn-lengthening"];
      return null;
    }
    return null;
  }

  if (v === "io") {
    const nxt = nc;
    let coronal = nxt.startsWith("t") || nxt.startsWith("d") || nxt.startsWith("th")
      || nxt.startsWith("s") || nxt.startsWith("l") || nxt.startsWith("r");
    if (nxt.startsWith("n") && !(nxt.startsWith("nn") || nxt.startsWith("ng") || nxt.startsWith("nc"))) {
      coronal = true;
    }
    return single(coronal ? "ɪ" : "ʊ", "io");
  }
  if (v === "iu") {
    if (word === "inniu") return single("uː", "iu");
    return single("ʊ", "iu");
  }
  if (v === "ui") {
    if (startsRCluster()) return single("uː", "ui", true);
    if (syllFinalDouble("ll") || syllFinalDouble("nn") || finalM()) {
      return single(dialect !== "ulster" ? "iː" : "ɪ", "ui");
    }
    return single("ɪ", "ui");
  }
  if (v === "oi") {
    if (startsRCluster()) return single("oː", "oi", true);
    if (syllFinalDouble("ll")) {
      const ipa = { connacht: "əi", munster: "iː", ulster: "ɔ" }[dialect];
      return single(ipa, "oi", ipa === "əi");
    }
    if (syllFinalDouble("nn") || finalM()) {
      return single(dialect !== "ulster" ? "iː" : "ɪ", "oi");
    }
    const nextToMn = (pc && "mn".includes(pc[pc.length - 1])) || nc.startsWith("m") || nc.startsWith("n");
    if (nextToMn) return single("ɪ", "oi");
    if (nc.startsWith("rt") || nc.startsWith("rs") || nc.startsWith("rth")
        || nc.startsWith("s") || nc.startsWith("cht")) {
      return single("ɔ", "oi");
    }
    return single("ɛ", "oi");
  }
  if (v === "ei") {
    if (startsRCluster()) return single("eː", "ei", true);
    if (finalM() || syllFinalDouble("nn")) return single(dialect !== "munster" ? "iː" : "əi", "ei");
    if (nc.startsWith("m") || nc.startsWith("n")) return single("ɪ", "ei");
    return single("ɛ", "ei");
  }
  if (v === "ai" || v === "ea") {
    if (startsRCluster()) return single("aː", "ai-ea", true);
    const res = beforeLlNnM(v);
    if (res) return single(res[0], res[1], false);
    return single("a", "ai-ea");
  }
  if (v === "a") {
    if (startsRCluster()) return single("aː", "lengthening-r", true);
    const res = beforeLlNnM("a");
    if (res) return single(res[0], res[1], false);
    return single("a", "short-vowels");
  }
  if (v === "o") {
    if (startsRCluster()) return single("oː", "lengthening-r", true);
    if (word === "dom" && finalM()) return single("ɔ", "short-vowels");
    const res = beforeLlNnM("o");
    if (res) return single(res[0], res[1], has(["uː", "əu"], res[0]));
    if (nc.startsWith("n") || nc.startsWith("m")) return single("ʊ", "short-vowels");
    return single("ɔ", "short-vowels");
  }
  if (v === "u") {
    if (startsRCluster()) return single("uː", "lengthening-r", true);
    return single("ʊ", "short-vowels");
  }
  if (v === "e") {
    if (startsRCluster()) return single("eː", "lengthening-r", true);
    if (finalM() || syllFinalDouble("nn")) return single(dialect !== "munster" ? "iː" : "əi", "short-vowels");
    if (nc.startsWith("m") || nc.startsWith("n")) return single("ɪ", "short-vowels");
    return single("ɛ", "short-vowels");
  }
  if (v === "i") {
    if (syllFinalDouble("ll") || syllFinalDouble("nn") || finalM()) return single("iː", "i-before-ll-nn-m");
    return single("ɪ", "short-vowels");
  }

  // Unknown vowel run: fall back to the long vowel of its first accented
  // letter, or schwa. Keeps exotic loan spellings from crashing.
  for (const c of v) {
    if (Object.prototype.hasOwnProperty.call(LONG_VOWEL, c)) return single(LONG_VOWEL[c], "fada", true);
  }
  return single("ə", "unstressed-reduction", false);
}

// ---------------------------------------------------------------------------
// Stress, syllabification, epenthesis, IPA assembly
// ---------------------------------------------------------------------------
function validOnset(seq) {
  const n = seq.length;
  if (n <= 1) return true;
  if (n === 2) {
    const [a, b] = seq;
    if ((a === "sˠ" || a === "ʃ") && b !== "sˠ" && b !== "ʃ") return true;
    return ONSET_STOPS.has(a) && ONSET_LIQUIDS.has(b);
  }
  if (n === 3) {
    const [a, b, c] = seq;
    return (a === "sˠ" || a === "ʃ") && ["pˠ", "pʲ", "t̪ˠ", "tʲ", "k", "c"].includes(b) && ONSET_LIQUIDS.has(c);
  }
  return false;
}

function parsePlans(word, runs, dialect, stressFlags, lateFirstUnstressed = false) {
  const plans = new Map();
  const skipped = new Set();
  const flat = [];
  const vIndices = [];
  runs.forEach((run, i) => { if (run.kind === "V") vIndices.push(i); });
  for (const ri of vIndices) {
    if (skipped.has(ri)) continue;
    const base = computeVowelPlan(word, runs, ri, dialect, null);
    const count = base.nuclei.length;
    let plan;
    if (stressFlags === null) {
      if (lateFirstUnstressed && flat.length === 0) {
        // First vowel of a late-stressed word is unstressed; this can
        // change how a following bh/mh behaves, so plan it that way.
        plan = computeVowelPlan(word, runs, ri, dialect, Array(count).fill(false));
      } else {
        plan = base;
      }
    } else {
      const flags = stressFlags.slice(flat.length, flat.length + count);
      plan = computeVowelPlan(word, runs, ri, dialect, flags);
      if (plan.nuclei.length !== count) plan = base;
    }
    plans.set(ri, plan);
    flat.push(...plan.nuclei);
    if (plan.consume_v_next !== null) skipped.add(plan.consume_v_next);
  }
  return { plans, skipped, flat };
}

function chooseStress(word, nuclei, dialect) {
  const n = nuclei.length;
  if (n <= 1) return [0, "stress-first", "first"];
  if (LATE_STRESS_WORDS.has(word)) return [Math.min(1, n - 1), "stress-late", "late"];
  if (dialect === "munster") {
    for (let i = 1; i < Math.min(3, n); i++) {
      if (nuclei[i].inherent_long) return [i, "stress-munster", "long"];
    }
    if ((word.endsWith("ach") || word.endsWith("each")) && !nuclei[0].inherent_long) {
      if (nuclei[1].ipa === "a" || nuclei[1].ipa === "ə") return [1, "stress-munster", "ach"];
    }
    return [0, "stress-first", "first"];
  }
  return [0, "stress-first", "first"];
}

function pronounceSimple(word, dialect) {
  const runs = splitRuns(word);
  const baseParsed = parsePlans(word, runs, dialect, null, LATE_STRESS_WORDS.has(word));
  const basePlans = baseParsed.plans;
  const baseSkipped = baseParsed.skipped;
  const baseNuclei = baseParsed.flat;
  const [stressIdx, stressRule, stressReason] = chooseStress(word, baseNuclei, dialect);
  let flags;
  if (stressReason === "long") {
    // Munster stress pulled right by a long vowel: the syllables before
    // the stress keep their full short vowels (cailín /kaˈlʲiːnʲ/,
    // fuinneog /fˠɪˈn̠ʲoːɡ/).
    flags = Array(stressIdx + 1).fill(true).concat(Array(Math.max(0, baseNuclei.length - stressIdx - 1)).fill(false));
  } else {
    flags = Array.from({ length: baseNuclei.length }, (_, i) => i === stressIdx);
  }
  let parsed = parsePlans(word, runs, dialect, flags);
  let plans = parsed.plans;
  let skipped = parsed.skipped;
  let nuclei = parsed.flat;
  if (nuclei.length !== baseNuclei.length) {
    plans = basePlans; skipped = baseSkipped; nuclei = baseNuclei;
  }
  const nNuc = nuclei.length;

  // ---- walk runs, emitting tokens in source order -----------------------
  const tokens = [];
  let nucCounter = 0;
  runs.forEach((run, ri) => {
    if (run.kind === "V") {
      if (skipped.has(ri)) return;
      const plan = plans.get(ri);
      for (const t of plan.tokens) {
        tokens.push({
          ...t,
          rules: [...(t.rules || [])],
          nucleus: nucCounter,
          syllable: nucCounter,
        });
        nucCounter += 1;
      }
    } else {
      const prevPlan = (ri - 1 >= 0 && runs[ri - 1].kind === "V") ? plans.get(ri - 1) : null;
      const trailPlan = (ri - 3 >= 0 && runs[ri - 3].kind === "V") ? plans.get(ri - 3) : null;
      if (trailPlan && trailPlan.consume_c_trailing === ri) return;
      const start = prevPlan ? prevPlan.consume_c_prefix : 0;
      for (const t of parseConsonants(word, run, start, dialect)) {
        tokens.push({
          ...t,
          rules: [...(t.rules || [])],
          nucleus: null,
          syllable: null,
        });
      }
    }
  });

  // ---- syllable assignment (maximal valid onsets) -----------------------
  const vowelPositions = [];
  tokens.forEach((t, i) => { if (t.kind === "vowel") vowelPositions.push(i); });
  if (vowelPositions.length) {
    const firstV = vowelPositions[0];
    const lastV = vowelPositions[vowelPositions.length - 1];
    for (let i = 0; i < firstV; i++) tokens[i].syllable = 0;
    for (let i = lastV + 1; i < tokens.length; i++) tokens[i].syllable = nNuc - 1;
    for (let idx = 0; idx < vowelPositions.length - 1; idx++) {
      const leftI = vowelPositions[idx];
      const rightI = vowelPositions[idx + 1];
      const jLeft = tokens[leftI].nucleus;
      const between = tokens.slice(leftI + 1, rightI);
      const active = between.filter((t) => t.ipa);
      const m = active.length;
      let take = 0;
      for (let cand = Math.min(3, m); cand >= 0; cand--) {
        if (validOnset(active.slice(m - cand).map((t) => t.ipa))) { take = cand; break; }
      }
      const splitAt = m - take;
      active.forEach((t, i) => { t.syllable = i < splitAt ? jLeft : jLeft + 1; });
      for (const t of between) if (!t.ipa) t.syllable = jLeft;
    }
    for (const t of tokens) if (t.syllable === null) t.syllable = 0;
  }

  // ---- epenthetic schwa (svarabhakti) ----------------------------------
  let hasEpenthesis = false;
  if (nNuc <= 2) {
    tokens.forEach((t, i) => {
      if (t.kind !== "vowel" || !SHORT_MONOPHTHONGS.has(t.ipa)) return;
      const cons = [];
      let j = i + 1;
      while (j < tokens.length && tokens[j].kind !== "vowel") {
        cons.push(tokens[j]);
        j++;
      }
      for (let c = 0; c + 1 < cons.length; c++) {
        const a = cons[c];
        const b = cons[c + 1];
        if (SONORANTS.has(a.ipa) && EPENTHESIS_TRIGGERS.has(b.ipa) && !a.epenthetic) {
          a.ipa = a.ipa + "ə";
          a.epenthetic = true;
          a.epenthesis_syllable = a.syllable;
          if (!a.rules.includes("epenthesis")) a.rules.push("epenthesis");
          hasEpenthesis = true;
        }
      }
    });
  }

  // ---- assemble IPA ------------------------------------------------------
  const phon = Array(nNuc).fill("");
  const orth = Array(nNuc).fill("");
  for (const t of tokens) {
    const s = Math.max(0, Math.min(nNuc - 1, t.syllable));
    phon[s] += t.ipa;
    orth[s] += t.text;
  }
  const includeStress = nNuc > 1 || hasEpenthesis;
  const rawSyllables = phon.slice();
  const syllables = rawSyllables.map((p, i) => {
    const prefix = includeStress && i === stressIdx ? "ˈ" : "";
    return prefix + p;
  });
  const ipaBody = nNuc > 0 ? syllables.join(".") : "";

  return {
    word,
    dialect,
    nuclei: nNuc,
    stress_idx: stressIdx,
    stress_rule: stressRule,
    include_stress: includeStress,
    raw_syllables: rawSyllables,
    syllables,
    orth_syllables: orth,
    ipa_body: ipaBody,
    tokens,
    has_epenthesis: hasEpenthesis,
  };
}

function collectRules(tokens, extra) {
  const seen = [];
  for (const t of tokens) {
    for (const rid of t.rules || []) if (!seen.includes(rid)) seen.push(rid);
  }
  for (const rid of extra) if (rid && !seen.includes(rid)) seen.push(rid);
  return seen;
}

function makeRuleCards(ruleIds, tokens) {
  const cards = [];
  for (const rid of ruleIds) {
    const meta = RULES_BY_ID[rid];
    if (!meta) continue;
    const chunks = [];
    for (const t of tokens) {
      if ((t.rules || []).includes(rid)) {
        chunks.push({
          text: t.text, ipa: t.ipa,
          silent: t.ipa === "", epenthetic: !!t.epenthetic,
        });
      }
    }
    cards.push({ ...meta, chunks });
  }
  return cards;
}

function pronounceFinal(text, dialect) {
  const words = text.split(" ");
  const prepared = [];
  for (const word of words) {
    const parts = word.split("-").filter(Boolean);
    if (!parts.length) continue;
    prepared.push([word, parts.map((p) => [p, pronounceSimple(p, dialect)])]);
  }

  const allTokens = [];
  const allSyllables = [];
  const allOrth = [];
  const ruleIds = [];
  let syllableBase = 0;

  function note(rid) {
    if (!ruleIds.includes(rid)) ruleIds.push(rid);
  }

  for (const [word, parts] of prepared) {
    const isCompound = parts.length > 1;
    if (isCompound) note("compound-stress");
    parts.forEach(([part, res], pIndex) => {
      const demote = isCompound && pIndex < parts.length - 1;
      const finalElement = isCompound && pIndex === parts.length - 1;
      res.raw_syllables.forEach((raw, sIdx) => {
        let prefix = "";
        if (res.include_stress && sIdx === res.stress_idx) prefix = demote ? "ˌ" : "ˈ";
        else if (finalElement && sIdx === res.stress_idx && !res.include_stress) {
          // A monosyllabic final element still carries the compound's main
          // stress (an-mhaith → an ˈwah).
          prefix = "ˈ";
        }
        allSyllables.push(prefix + raw);
      });
      if (demote && res.include_stress && res.stress_idx >= 0) note("compound-stress");
      for (const t of res.tokens) {
        const copy = { ...t, rules: [...(t.rules || [])] };
        if (copy.syllable !== null && copy.syllable !== undefined) copy.syllable += syllableBase;
        if (copy.nucleus !== null && copy.nucleus !== undefined) copy.nucleus += syllableBase;
        allTokens.push(copy);
      }
      allOrth.push(...res.orth_syllables);
      for (const rid of collectRules(res.tokens, [res.stress_rule, ...(res.has_epenthesis ? ["epenthesis"] : [])])) {
        note(rid);
      }
      syllableBase += res.nuclei;
    });
  }

  // Join IPA: dots inside each part, spaces between parts and between words.
  const bodyChunks = [];
  const orthChunks = [];
  let idx = 0;
  for (const [word, parts] of prepared) {
    const partStrs = [];
    const orthParts = [];
    for (const [part, res] of parts) {
      const cnt = res.nuclei;
      partStrs.push(allSyllables.slice(idx, idx + cnt).join("."));
      orthParts.push(res.orth_syllables.join("·"));
      idx += cnt;
    }
    bodyChunks.push(partStrs.join(" "));
    orthChunks.push(orthParts.join("-"));
  }
  const ipaBody = bodyChunks.join(" ");
  const orthDisplay = orthChunks.join(" ");

  // Spelling rules keep first-use order; the stress rule, epenthesis and the
  // compound note follow at the end where they read naturally.
  const isCore = (r) => !r.startsWith("stress-") && r !== "compound-stress" && r !== "epenthesis";
  const ordered = ruleIds.filter(isCore);
  for (const r of ruleIds) if (r.startsWith("stress-")) ordered.push(r);
  for (const tailId of ["epenthesis", "compound-stress"]) {
    if (ruleIds.includes(tailId)) ordered.push(tailId);
  }

  return {
    dialect,
    ipa_body: ipaBody,
    syllables: allSyllables,
    orth_syllables: allOrth,
    orth_display: orthDisplay,
    tokens: allTokens,
    applied_rules: ordered,
    rule_cards: makeRuleCards(ordered, allTokens),
  };
}

function displayWord(raw) {
  let s = raw.trim().toLowerCase();
  for (const [dotted, plain] of Object.entries(DOTTED_LENITION)) {
    s = s.split(dotted).join(plain);
  }
  s = s.replace(/\s+/g, " ").replace(/^[ \t\n.,!?;:"()[\]{}]+|[ \t\n.,!?;:"()[\]{}]+$/g, "");
  return s.split(" ").filter(Boolean).map((chunk) => chunk[0].toUpperCase() + chunk.slice(1)).join(" ");
}

export function abairAudioUrl(text, dialect = DEFAULT_DIALECT) {
  const meta = DIALECTS[dialect];
  if (!meta) throw new PronunciationError(`Unknown dialect: ${JSON.stringify(dialect)}`);
  const params = new URLSearchParams({ input: text, voice: meta.voice, normalise: "true" });
  return `${ABAIR_ENDPOINT}?${params.toString()}`;
}

export function listRules() {
  return { categories: RULE_CATEGORIES, rules: RULES, dialects: DIALECTS };
}

export function pronounce(text, dialect = DEFAULT_DIALECT) {
  if (!Object.prototype.hasOwnProperty.call(DIALECTS, dialect)) {
    throw new PronunciationError(`Unknown dialect: ${JSON.stringify(dialect)}`);
  }
  const s = normalizeText(text);
  validateNormalized(s);
  const res = pronounceFinal(s, dialect);
  const comparison = [];
  for (const [key, meta] of Object.entries(DIALECTS)) {
    const body = key === dialect ? res.ipa_body : pronounceFinal(s, key).ipa_body;
    comparison.push({
      key, label: meta.label, ga: meta.ga,
      ipa: "/" + body + "/", current: key === dialect,
    });
  }
  const dmeta = DIALECTS[dialect];
  return {
    input: text,
    word: s,
    display_word: displayWord(text),
    dialect,
    dialect_label: dmeta.label,
    dialect_ga: dmeta.ga,
    dialect_blurb: dmeta.blurb,
    ipa: "/" + res.ipa_body + "/",
    ipa_body: res.ipa_body,
    syllables: res.syllables,
    orth_syllables: res.orth_syllables,
    orth_display: res.orth_display,
    tokens: res.tokens,
    rules: res.rule_cards,
    applied_rules: res.applied_rules,
    comparison,
    audio: {
      available: true,
      provider: "ABAIR",
      voice: dmeta.voice,
      speaker: dmeta.speaker,
      region: dmeta.region,
      url: abairAudioUrl(s, dialect),
    },
    disclaimer: (
      "Rule-based phonemic transcription. Pronunciation varies by region and speaker; "
      + "stress and vowels in unstressed syllables are the most variable. Use the audio to hear one voice."
    ),
  };
}
