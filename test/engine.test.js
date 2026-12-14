import test from "node:test";
import assert from "node:assert/strict";
import {
  RULES, RULES_BY_ID, RULE_CATEGORIES, DIALECTS, DEFAULT_DIALECT,
  PronunciationError, pronounce, listRules, normalizeText, abairAudioUrl, ABAIR_ENDPOINT,
} from "../js/engine.js";

function check(word, dialect, expectedIpa, expectedRules = []) {
  const r = pronounce(word, dialect);
  assert.equal(r.ipa, expectedIpa, `${word} [${dialect}] → ${r.ipa}`);
  for (const rid of expectedRules) {
    assert.ok(r.applied_rules.includes(rid), `${word} [${dialect}] missing rule ${rid}`);
  }
  return r;
}

test("headline words", () => {
  check("Gaeilge", "connacht", "/ˈɡeːlʲ.ɟə/", ["ae", "consonant-quality", "unstressed-reduction", "stress-first"]);
  check("Gaeilge", "munster", "/ˈɡeːlʲ.ɟə/");
  check("Gaeilge", "ulster", "/ˈɡeːlʲ.ɟə/");
  check("bád", "connacht", "/bˠaːd̪ˠ/", ["fada"]);
  check("báid", "connacht", "/bˠaːdʲ/", ["fada"]);
  check("bó", "connacht", "/bˠoː/");
  check("beo", "connacht", "/bʲoː/", ["eo"]);
  check("leathan", "connacht", "/ˈl̠ʲa.hənˠ/");
  check("cailín", "connacht", "/ˈka.lʲiːnʲ/", ["fada", "stress-first"]);
  check("cailín", "munster", "/ka.ˈlʲiːnʲ/", ["stress-munster"]);
  check("cailín", "ulster", "/ˈka.lʲiːnʲ/");
});

test("ao and dialect splits", () => {
  check("caol", "connacht", "/kiːlˠ/", ["ao"]);
  check("caol", "munster", "/keːlˠ/", ["ao"]);
  check("caol", "ulster", "/kiːlˠ/");
  check("naoi", "connacht", "/n̪ˠiː/");
  check("naoi", "munster", "/n̪ˠeː/");
  check("saol", "connacht", "/sˠiːlˠ/");
  check("gaoth", "connacht", "/ɡiː/", ["ao", "lenition-th"]);
  check("taoiseach", "connacht", "/ˈt̪ˠiː.ʃəx/");
  check("taoiseach", "munster", "/ˈt̪ˠeː.ʃəx/");
});

test("fada, long digraphs and hiatus", () => {
  check("mac", "connacht", "/mˠak/");
  check("te", "connacht", "/tʲɛ/");
  check("pic", "connacht", "/pʲɪc/");
  check("post", "connacht", "/pˠɔsˠt̪ˠ/");
  check("cáis", "connacht", "/kaːʃ/", ["fada"]);
  check("dáil", "connacht", "/d̪ˠaːlʲ/", ["fada"]);
  check("éan", "connacht", "/eːnˠ/", ["fada"]);
  check("croí", "connacht", "/kɾˠiː/", ["long-i-digraph"]);
  check("buí", "connacht", "/bˠiː/", ["long-i-digraph"]);
  check("bián", "connacht", "/ˈbʲiː.aːnˠ/", ["hiatus"]);
  check("sióg", "connacht", "/ˈʃiː.oːɡ/", ["hiatus"]);
  check("sióg", "munster", "/ʃiː.ˈoːɡ/", ["hiatus", "stress-munster"]);
  check("séú", "connacht", "/ˈʃeː.uː/", ["hiatus"]);
  check("ruán", "munster", "/ɾˠuː.ˈaːnˠ/");
});

test("diphthongs and long digraphs", () => {
  check("fuar", "connacht", "/fˠuəɾˠ/", ["ia-ua"]);
  check("fuair", "connacht", "/fˠuəɾʲ/", ["ia-ua"]);
  check("bliain", "connacht", "/bʲl̠ʲiənʲ/", ["ia-ua", "fortis-l-n"]);
  check("ceol", "connacht", "/coːlˠ/", ["eo"]);
  check("seo", "connacht", "/ʃɔ/", ["eo"]);
  check("deoch", "connacht", "/dʲɔx/", ["eo", "lenition-ch"]);
  check("eochair", "connacht", "/ˈɔ.xəɾʲ/", ["eo"]);
  check("Gaelach", "connacht", "/ˈɡeː.lˠəx/", ["ae"]);
  check("faoistin", "connacht", "/ˈfˠiː.ʃtʲənʲ/");
  check("faoistin", "munster", "/ˈfˠeː.ʃtʲənʲ/");
});

test("io, iu, ui, oi, ei, ai, ea and i", () => {
  check("fios", "connacht", "/fʲɪsˠ/", ["io"]);
  check("bior", "connacht", "/bʲɪɾˠ/", ["io"]);
  check("cion", "connacht", "/cɪnˠ/", ["io"]);
  check("giota", "connacht", "/ˈɟɪ.t̪ˠə/", ["io"]);
  check("siopa", "connacht", "/ˈʃʊ.pˠə/", ["io"]);
  check("liom", "connacht", "/l̠ʲʊmˠ/", ["io"]);
  check("ionga", "connacht", "/ˈʊŋ.ɡə/", ["io", "nc-ng"]);
  check("fionn", "connacht", "/fʲʊn̪ˠ/", ["io"]);
  check("fliuch", "connacht", "/fʲl̠ʲʊx/", ["iu"]);
  check("duine", "connacht", "/ˈd̪ˠɪ.nʲə/", ["ui"]);
  check("fuinneog", "connacht", "/ˈfˠɪ.n̠ʲoːɡ/", ["ui", "eo"]);
  check("fuinneog", "munster", "/fˠɪ.ˈn̠ʲoːɡ/", ["stress-munster"]);
  check("tuirne", "connacht", "/ˈt̪ˠuːɾˠ.nʲə/", ["ui"]);
  check("suim", "connacht", "/sˠiːmʲ/", ["ui"]);
  check("coill", "connacht", "/kəil̠ʲ/", ["oi"]);
  check("coill", "munster", "/kiːl̠ʲ/");
  check("coillte", "connacht", "/ˈkəil̠ʲ.tʲə/");
  check("scoil", "connacht", "/sˠkɛlʲ/", ["oi"]);
  check("troid", "connacht", "/t̪ˠɾˠɛdʲ/");
  check("oibre", "connacht", "/ˈɛ.bʲɾʲə/");
  check("coirnéal", "connacht", "/ˈkoːɾˠ.nʲeːlˠ/", ["oi"]);
  check("gloine", "connacht", "/ˈɡl̪ˠɪ.nʲə/", ["oi"]);
  check("anois", "connacht", "/ə.ˈnˠɪʃ/", ["oi", "stress-late"]);
  check("cois", "connacht", "/kɔʃ/", ["oi"]);
  check("goirt", "connacht", "/ɡɔɾˠtʲ/", ["oi", "r-broad"]);
  check("boichte", "connacht", "/ˈbˠɔx.tʲə/", ["oi", "lenition-ch"]);
  check("ceist", "connacht", "/cɛʃtʲ/", ["ei"]);
  check("ceird", "connacht", "/ceːɾˠdʲ/", ["ei", "r-broad"]);
  check("creimeadh", "connacht", "/ˈcɾʲɪ.mʲə/", ["ei"]);
  check("greim", "connacht", "/ɟɾʲiːmʲ/", ["ei"]);
  check("greim", "munster", "/ɟɾʲəimʲ/");
  check("baile", "connacht", "/ˈbˠa.lʲə/", ["ai-ea"]);
  check("bean", "connacht", "/bʲanˠ/", ["ai-ea"]);
  check("airde", "connacht", "/ˈaːɾˠ.dʲə/", ["ai-ea", "r-broad"]);
  check("bearna", "connacht", "/ˈbʲaːɾˠ.nˠə/", ["ai-ea", "r-broad"]);
  check("cill", "connacht", "/ciːl̠ʲ/", ["i-before-ll-nn-m"]);
  check("cinnte", "connacht", "/ˈciːn̠ʲ.tʲə/", ["i-before-ll-nn-m"]);
  check("im", "connacht", "/iːmʲ/", ["i-before-ll-nn-m"]);
  check("imeacht", "connacht", "/ˈɪ.mʲəxt̪ˠ/");
  check("milis", "connacht", "/ˈmʲɪ.lʲəʃ/", ["unstressed-reduction"]);
});

test("lengthening before sonorants", () => {
  check("garda", "connacht", "/ˈɡaːɾˠ.d̪ˠə/", ["lengthening-r"]);
  check("bord", "connacht", "/bˠoːɾˠd̪ˠ/", ["lengthening-r"]);
  check("orlach", "connacht", "/ˈoːɾˠ.lˠəx/", ["lengthening-r"]);
  check("burla", "connacht", "/ˈbˠuːɾˠ.lˠə/", ["lengthening-r"]);
  check("murnán", "connacht", "/ˈmˠuːɾˠ.nˠaːnˠ/", ["lengthening-r"]);
  check("carr", "connacht", "/kaːɾˠ/", ["r-broad"]);
  check("fearr", "connacht", "/fʲaːɾˠ/");
});

test("ll, nn, m and ng by dialect", () => {
  check("ceann", "connacht", "/caːn̪ˠ/", ["ll-nn-lengthening"]);
  check("ceann", "munster", "/cəun̪ˠ/", ["ll-nn-lengthening"]);
  check("ceann", "ulster", "/ciːn̪ˠ/", ["ll-nn-lengthening"]);
  check("mall", "connacht", "/mˠaːl̪ˠ/");
  check("mall", "munster", "/mˠəul̪ˠ/");
  check("mall", "ulster", "/mˠal̪ˠ/");
  check("poll", "connacht", "/pˠəul̪ˠ/");
  check("poll", "ulster", "/pˠɔl̪ˠ/");
  check("trom", "connacht", "/t̪ˠɾˠuːmˠ/");
  check("trom", "munster", "/t̪ˠɾˠəumˠ/");
  check("trom", "ulster", "/t̪ˠɾˠɔmˠ/");
  check("long", "connacht", "/l̪ˠuːŋɡ/");
  check("long", "ulster", "/l̪ˠɔŋɡ/");
  check("feanntach", "connacht", "/ˈfʲaːn̪ˠ.t̪ˠəx/");
  check("dom", "connacht", "/d̪ˠɔmˠ/"); // preposition keeps a short vowel
});

test("lenition", () => {
  check("bhí", "connacht", "/vʲiː/", ["lenition-bh-mh"]);
  check("bhain", "connacht", "/wanʲ/", ["lenition-bh-mh"]);
  check("bhain", "munster", "/vˠanʲ/");
  check("bhain", "ulster", "/wanʲ/");
  check("mhór", "connacht", "/woːɾˠ/");
  check("mhór", "munster", "/vˠoːɾˠ/");
  check("lámha", "connacht", "/ˈl̪ˠaː.wə/");
  check("lámha", "munster", "/ˈl̪ˠaː.vˠə/");
  check("sibh", "connacht", "/ʃɪvʲ/");
  check("uimhir", "connacht", "/ˈɪ.vʲəɾʲ/");
  check("cháis", "connacht", "/xaːʃ/", ["lenition-ch"]);
  check("cheist", "connacht", "/çɛʃtʲ/");
  check("deich", "connacht", "/dʲɛç/");
  check("oíche", "connacht", "/ˈiː.çə/");
  check("dhorn", "connacht", "/ɣoːɾˠnˠ/", ["lenition-dh-gh"]);
  check("dhearg", "connacht", "/ˈjaɾˠəɡ/");
  check("gheata", "connacht", "/ˈja.t̪ˠə/");
  check("ádh", "connacht", "/aː/");
  check("fáidh", "connacht", "/fˠaːj/");
  check("dóigh", "connacht", "/d̪ˠoːj/");
  check("Eoghan", "connacht", "/ˈoː.ənˠ/");
  check("fhuinneog", "connacht", "/ˈɪ.n̠ʲoːɡ/", ["lenition-fh"]);
  check("shiúil", "connacht", "/huːlʲ/", ["lenition-sh"]);
  check("pholl", "connacht", "/fˠəul̪ˠ/", ["lenition-ph"]);
  check("phríosún", "connacht", "/ˈfʲɾʲiː.sˠuːnˠ/");
  check("athair", "connacht", "/ˈa.həɾʲ/", ["lenition-th"]);
  check("ith", "connacht", "/ɪh/");
  check("maith", "connacht", "/mˠah/");
  check("bláth", "connacht", "/bˠl̪ˠaː/", ["lenition-th"]);
  check("cliath", "connacht", "/cl̠ʲiə/");
  check("gaoth", "connacht", "/ɡiː/");
});

test("eclipsis, clusters and loan letters", () => {
  check("bpoll", "connacht", "/bˠəul̪ˠ/", ["eclipsis"]);
  check("dtír", "connacht", "/dʲiːɾʲ/", ["eclipsis"]);
  check("gceist", "connacht", "/ɟɛʃtʲ/", ["eclipsis"]);
  check("mbéal", "connacht", "/mʲeːlˠ/", ["eclipsis"]);
  check("ndorn", "connacht", "/n̪ˠoːɾˠnˠ/", ["eclipsis"]);
  check("ngasúr", "connacht", "/ˈŋa.sˠuːɾˠ/", ["eclipsis"]);
  check("bhfuil", "connacht", "/wɪlʲ/", ["eclipsis"]);
  check("bhfuil", "munster", "/vˠɪlʲ/");
  check("bhfuil", "ulster", "/wɪlʲ/");
  check("tsolais", "connacht", "/ˈt̪ˠɔ.lˠəʃ/", ["eclipsis"]);
  check("an tsolais", "connacht", "/anˠ ˈt̪ˠɔ.lˠəʃ/");
  check("cnoc", "connacht", "/kɾˠɔk/", ["n-after-consonant"]);
  check("cnaipe", "connacht", "/ˈkɾˠa.pʲə/");
  check("gnéas", "connacht", "/ɟɾʲeːsˠ/");
  check("mná", "connacht", "/mˠɾˠaː/");
  check("sreang", "connacht", "/sˠɾˠaŋɡ/", ["s-clusters"]);
  check("sféar", "connacht", "/sˠfʲeːɾˠ/", ["s-clusters"]);
  check("speal", "connacht", "/sˠpʲalˠ/");
  check("sméar", "connacht", "/sˠmʲeːɾˠ/");
  check("scéal", "connacht", "/ʃceːlˠ/");
  check("ancaire", "connacht", "/ˈaŋ.kə.ɾʲə/", ["nc-ng"]);
  check("rinc", "connacht", "/ɾʲɪɲc/");
  check("teanga", "connacht", "/ˈtʲaŋ.ɡə/");
  check("cuing", "connacht", "/kɪɲɟ/");
  check("greadta", "connacht", "/ˈɟɾʲa.t̪ˠə/", ["interior-dt"]);
  check("goidte", "connacht", "/ˈɡɛ.tʲə/");
  check("air", "connacht", "/aɾʲ/");
  check("obair", "connacht", "/ˈɔ.bˠəɾʲ/");
  check("jab vóta veidhlín zú xileafón", "connacht",
    "/dʒabˠ ˈwoː.t̪ˠə ˈvʲəi.lʲiːnʲ zˠuː ˈzɪ.lʲə.fˠoːnˠ/", ["loan-letters"]);
});

test("verbal f endings and conditional -fadh", () => {
  check("déanfaidh", "connacht", "/ˈdʲeːnˠ.hiː/", ["verbal-f", "idh-igh"]);
  check("déarfaidh", "connacht", "/ˈdʲeːɾˠ.hiː/", ["verbal-f"]);
  check("dhófadh", "connacht", "/ˈɣoː.həx/", ["verbal-f", "adh-unstressed"]);
  check("dhófadh", "ulster", "/ˈɣoː.huː/");
  check("déanfar", "connacht", "/ˈdʲeːnˠ.həɾˠ/", ["verbal-f"]);
  check("déanfaimid", "connacht", "/ˈdʲeːnˠ.hə.mʲədʲ/", ["verbal-f"]);
  check("fear", "connacht", "/fʲaɾˠ/");
  assert.ok(!pronounce("fear").applied_rules.includes("verbal-f"));
});

test("lenited-coda vowel units", () => {
  check("samhradh", "connacht", "/ˈsˠəu.ɾˠə/", ["abh-amh", "adh-unstressed"]);
  check("samhradh", "munster", "/ˈsˠəu.ɾˠə/");
  check("samhradh", "ulster", "/ˈsˠəu.ɾˠuː/");
  check("leabhar", "connacht", "/l̠ʲəuɾˠ/", ["abh-amh"]);
  check("leabhar", "ulster", "/l̠ʲoːɾˠ/");
  check("leabhair", "connacht", "/l̠ʲəuɾʲ/");
  check("Feabhra", "connacht", "/ˈfʲəu.ɾˠə/");
  check("abhainn", "connacht", "/əun̠ʲ/");
  check("gabháil", "connacht", "/ˈɡa.waːlʲ/");
  check("gabháil", "munster", "/ɡa.ˈvˠaːlʲ/");
  check("Domhnach", "connacht", "/ˈd̪ˠoː.nˠəx/", ["omh-umh"]);
  check("comhar", "connacht", "/koːɾˠ/");
  check("comhairle", "connacht", "/ˈkoːɾˠ.lʲə/");
  check("domhain", "connacht", "/d̪ˠoːnʲ/");
  check("Mumhan", "connacht", "/mˠuːnˠ/");
  check("cumhra", "connacht", "/ˈkuː.ɾˠə/");
  check("ciumhais", "connacht", "/cuːʃ/");
  check("bodhar", "connacht", "/bˠəuɾˠ/", ["odh-ogh-obh"]);
  check("doghra", "connacht", "/ˈd̪ˠəu.ɾˠə/");
  check("lobhra", "connacht", "/ˈl̪ˠəu.ɾˠə/");
  check("aghaidh", "connacht", "/əi/", ["adh-agh"]);
  check("adharc", "connacht", "/əiɾˠk/");
  check("adhairt", "connacht", "/əiɾˠtʲ/");
  check("meadhg", "connacht", "/mʲəiɡ/");
  check("aidhleann", "connacht", "/ˈəi.lʲən̪ˠ/");
  check("bacaigh", "connacht", "/ˈbˠa.kiː/", ["idh-igh"]);
  check("nigh", "connacht", "/n̠ʲiː/");
  check("ligh", "connacht", "/l̠ʲiː/");
  check("guigh", "connacht", "/ɡiː/");
  check("tuillidh", "connacht", "/ˈt̪ˠɪ.l̠ʲiː/");
  check("feidhm", "connacht", "/fʲəimʲ/", ["eidh-eigh"]);
  check("leigheas", "connacht", "/l̠ʲəisˠ/");
  check("oidhre", "connacht", "/ˈəi.ɾʲə/");
  check("oigheann", "connacht", "/əin̪ˠ/");
  check("ubh", "connacht", "/ʊw/", ["ubh"]);
  check("dubh", "connacht", "/d̪ˠʊw/");
  check("dubh", "munster", "/d̪ˠʊvˠ/");
  check("tiubh", "connacht", "/tʲʊw/");
  check("déanamh", "connacht", "/ˈdʲeː.nˠəw/", ["unstressed-amh"]);
  check("déanamh", "munster", "/ˈdʲeː.nˠəvˠ/");
  check("déanamh", "ulster", "/ˈdʲeː.nˠuː/");
  check("creideamh", "connacht", "/ˈcɾʲɛ.dʲəw/");
  check("briseadh", "connacht", "/ˈbʲɾʲɪ.ʃə/", ["adh-unstressed"]);
  check("briseadh", "ulster", "/ˈbʲɾʲɪ.ʃuː/");
  check("margadh", "connacht", "/ˈmˠaɾˠə.ɡə/", ["adh-unstressed", "epenthesis"]);
});

test("Munster stress", () => {
  check("bádóir", "connacht", "/ˈbˠaː.d̪ˠoːɾʲ/");
  check("bádóir", "munster", "/bˠaː.ˈd̪ˠoːɾʲ/", ["stress-munster"]);
  check("bacach", "connacht", "/ˈbˠa.kəx/");
  check("bacach", "munster", "/bˠə.ˈkax/", ["stress-munster"]);
  check("Gaelach", "munster", "/ˈɡeː.lˠəx/", ["stress-first"]);
  check("cruóg", "connacht", "/ˈkɾˠuː.oːɡ/");
  check("cruóg", "munster", "/kɾˠuː.ˈoːɡ/");
  check("naíonán", "munster", "/n̪ˠiː.ˈnˠaːnˠ/");
  check("oibríonn", "munster", "/ɛ.ˈbʲɾʲiːn̪ˠ/");
});

test("late-stressed words", () => {
  check("amháin", "connacht", "/ə.ˈwaːnʲ/", ["stress-late"]);
  check("amháin", "munster", "/ə.ˈvˠaːnʲ/");
  check("tobac", "connacht", "/t̪ˠə.ˈbˠak/");
  check("amach", "connacht", "/ə.ˈmˠax/");
  check("abhaile", "connacht", "/ə.ˈwa.lʲə/");
  check("amárach", "connacht", "/ə.ˈmˠaː.ɾˠəx/");
  check("inniu", "connacht", "/ɪ.ˈn̠ʲuː/");
  check("inné", "connacht", "/ɪ.ˈn̠ʲeː/");
  check("isteach", "connacht", "/ɪ.ˈʃtʲax/");
  check("anseo", "connacht", "/ənʲ.ˈʃɔ/");
  check("arís", "connacht", "/ə.ˈɾʲiːʃ/");
});

test("compounds, phrases and elision", () => {
  const r = check("an-mhaith", "connacht", "/anˠ ˈwah/", ["compound-stress", "lenition-bh-mh"]);
  assert.equal(r.orth_display, "an-mhaith");
  assert.deepEqual(r.syllables, ["anˠ", "ˈwah"]);
  check("an-mhaith", "munster", "/anˠ ˈvˠah/");
  check("mór-roinn", "connacht", "/mˠoːɾˠ ˈɾˠiːn̠ʲ/", ["compound-stress"]);
  check("Dia duit", "connacht", "/dʲiə d̪ˠɪtʲ/");
  check("Conas atá tú?", "connacht", "/ˈkʊ.nˠəsˠ ˈa.t̪ˠaː t̪ˠuː/");
  check("d'fhág", "connacht", "/d̪ˠaːɡ/", ["lenition-fh"]);
});

test("epenthetic vowel (svarabhakti)", () => {
  check("gorm", "connacht", "/ˈɡɔɾˠəmˠ/", ["epenthesis"]);
  check("dearg", "connacht", "/ˈdʲaɾˠəɡ/", ["epenthesis"]);
  check("dorcha", "connacht", "/ˈd̪ˠɔɾˠə.xə/", ["epenthesis"]);
  check("ainm", "connacht", "/ˈanʲəmʲ/", ["epenthesis"]);
  check("leanbh", "connacht", "/ˈl̠ʲanˠəw/", ["epenthesis"]);
  check("leanbh", "munster", "/ˈl̠ʲanˠəvˠ/");
  check("marbh", "connacht", "/ˈmˠaɾˠəw/");
  check("banbh", "connacht", "/ˈbˠanˠəw/");
  check("bolg", "connacht", "/ˈbˠɔlˠəɡ/");
  check("dearmad", "connacht", "/ˈdʲaɾˠə.mˠəd̪ˠ/");
  check("airgead", "connacht", "/ˈaɾʲə.ɟəd̪ˠ/");
  check("bord", "connacht", "/bˠoːɾˠd̪ˠ/");
  assert.ok(!pronounce("bord").applied_rules.includes("epenthesis"));
  assert.ok(!pronounce("ort").applied_rules.includes("epenthesis"));
});

test("output shape and trace for Gaeilge", () => {
  const r = pronounce("Gaeilge");
  assert.equal(r.word, "gaeilge");
  assert.equal(r.display_word, "Gaeilge");
  assert.equal(r.orth_display, "gaeil·ge");
  assert.deepEqual(r.syllables, ["ˈɡeːlʲ", "ɟə"]);
  assert.deepEqual(r.tokens.map((t) => [t.text, t.ipa]),
    [["g", "ɡ"], ["aei", "eː"], ["l", "lʲ"], ["g", "ɟ"], ["e", "ə"]]);
  assert.equal(r.comparison.length, 3);
  assert.equal(r.comparison[0].current, true);
  assert.equal(r.ipa, r.comparison[0].ipa);
  assert.equal(r.audio.voice, "ga_CO_snc_piper");
  assert.ok(r.audio.url.startsWith(ABAIR_ENDPOINT + "?"));
  assert.ok(r.audio.url.includes("voice=ga_CO_snc_piper"));
  assert.match(r.disclaimer, /Rule-based/);
});

test("absorbed chunks keep their letters", () => {
  const aghaidh = pronounce("aghaidh");
  assert.deepEqual(aghaidh.tokens.map((t) => [t.text, t.ipa]), [["aghaidh", "əi"]]);
  assert.equal(aghaidh.orth_display, "aghaidh");
  const leabhar = pronounce("leabhar");
  assert.deepEqual(leabhar.tokens.map((t) => t.text), ["l", "eabha", "r"]);
  const eabh = leabhar.rules.find((rule) => rule.id === "abh-amh");
  assert.deepEqual(eabh.chunks.map((c) => [c.text, c.ipa]), [["eabha", "əu"]]);
  const comhairle = pronounce("comhairle");
  const omh = comhairle.rules.find((rule) => rule.id === "omh-umh");
  assert.deepEqual(omh.chunks.map((c) => [c.text, c.ipa]), [["omhai", "oː"]]);
  assert.deepEqual(comhairle.tokens.map((t) => t.text), ["c", "omhai", "r", "l", "e"]);
});

test("every token rule is known and cards follow applied order", () => {
  const corpus = ["Gaeilge", "leabhar", "geimhreadh", "Domhnach", "bhfuil", "an-mhaith",
    "d'fhág", "gorm", "bhí", "jab", "xileafón", "gceist", "nigh", "baint", "déanfaidh"];
  for (const word of corpus) {
    for (const dialect of Object.keys(DIALECTS)) {
      const r = pronounce(word, dialect);
      assert.ok(r.applied_rules.length > 0);
      for (const rid of r.applied_rules) assert.ok(RULES_BY_ID[rid], `${word}: unknown rule ${rid}`);
      for (const t of r.tokens) for (const rid of t.rules) assert.ok(RULES_BY_ID[rid]);
      assert.deepEqual(r.rules.map((c) => c.id), r.applied_rules);
      assert.equal(r.ipa, "/" + r.ipa_body + "/");
    }
  }
});

test("spelling rules always show chunks", () => {
  const skip = new Set(["stress-first", "stress-munster", "stress-late", "compound-stress", "epenthesis"]);
  for (const word of ["Gaeilge", "leabhar", "fuinneog", "bhfuil", "an-mhaith", "samhradh"]) {
    for (const dialect of Object.keys(DIALECTS)) {
      const r = pronounce(word, dialect);
      for (const card of r.rules) {
        if (skip.has(card.id)) continue;
        assert.ok(card.chunks.length > 0, `${word} [${dialect}] ${card.id} has no chunks`);
      }
    }
  }
});

test("normalisation", () => {
  const base = pronounce("Gaeilge");
  for (const variant of ["  GAEILGE!! ", "gaeilge", "Gaeilge."]) {
    const got = pronounce(variant);
    assert.equal(got.ipa, base.ipa);
    assert.equal(got.word, "gaeilge");
  }
  assert.equal(pronounce("  GAEILGE!! ").display_word, "Gaeilge");
  assert.equal(pronounce("Ḃean").ipa, pronounce("bhean").ipa);
  assert.equal(pronounce("Dia   duit").ipa, "/dʲiə d̪ˠɪtʲ/");
  assert.equal(pronounce("Dia duit").orth_display, "dia duit");
  assert.equal(normalizeText("  An-Mhaith!! "), "an-mhaith");
  assert.equal(pronounce("an-mhaith").display_word, "An-mhaith");
});

test("errors", () => {
  for (const bad of ["", "   ", "...", "hello123", "foo_bar", "😀", "a".repeat(81), "bcd", "rhythm"]) {
    assert.throws(() => pronounce(bad), PronunciationError, `expected error for ${JSON.stringify(bad)}`);
  }
  assert.throws(() => pronounce("Gaeilge", "leinster"), PronunciationError);
  assert.throws(() => pronounce("Gaeilge", "not-a-dialect"), PronunciationError);
  assert.throws(() => pronounce(null), PronunciationError);
});

test("rule catalogue", () => {
  const ids = RULES.map((r) => r.id);
  assert.equal(ids.length, new Set(ids).size);
  assert.equal(RULES.length, 49);
  for (const rule of RULES) {
    assert.ok(RULE_CATEGORIES.includes(rule.category));
    assert.ok(rule.title && rule.summary);
    assert.ok(rule.examples.length > 0, rule.id);
    for (const ex of rule.examples) assert.doesNotThrow(() => pronounce(ex));
  }
});

test("every rule is reachable from its own examples", () => {
  for (const rule of RULES) {
    let hit = false;
    for (const ex of rule.examples) {
      for (const dialect of Object.keys(DIALECTS)) {
        if (pronounce(ex, dialect).applied_rules.includes(rule.id)) hit = true;
      }
    }
    assert.ok(hit, `rule ${rule.id} is never applied to its own examples`);
  }
});

test("listRules and dialect metadata", () => {
  const lib = listRules();
  assert.deepEqual(lib.categories, RULE_CATEGORIES);
  assert.deepEqual(Object.keys(lib.dialects), Object.keys(DIALECTS));
  assert.equal(lib.rules.length, RULES.length);
  assert.equal(DEFAULT_DIALECT, "connacht");
  assert.equal(DIALECTS.connacht.voice, "ga_CO_snc_piper");
  assert.equal(DIALECTS.munster.voice, "ga_MU_nnc_piper");
  assert.equal(DIALECTS.ulster.voice, "ga_UL_anb_piper");
});

test("ABAIR audio URL", () => {
  const url = new URL(abairAudioUrl("gaeilge", "munster"));
  assert.equal(url.origin + url.pathname, ABAIR_ENDPOINT);
  assert.equal(url.searchParams.get("input"), "gaeilge");
  assert.equal(url.searchParams.get("voice"), "ga_MU_nnc_piper");
  assert.equal(url.searchParams.get("normalise"), "true");
  assert.throws(() => abairAudioUrl("gaeilge", "nope"), PronunciationError);
});
