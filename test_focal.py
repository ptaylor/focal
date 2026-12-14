#!/usr/bin/env python3
"""Tests for Focal — the Irish pronunciation engine, HTTP API and CLI.

Run with:  python3 -m unittest -v
"""
import json
import os
import subprocess
import sys
import threading
import unittest
import urllib.error
import urllib.parse
import urllib.request
from unittest import mock

import focal


class PronounceCase(unittest.TestCase):
    def check(self, word, dialect, expected_ipa, expected_rules=()):
        r = focal.pronounce(word, dialect)
        self.assertEqual(r["ipa"], expected_ipa, f"{word} [{dialect}] → {r['ipa']}")
        for rid in expected_rules:
            self.assertIn(rid, r["applied_rules"], f"{word} [{dialect}] missing rule {rid}")
        return r


class TestCoreWords(PronounceCase):
    def test_headline_words(self):
        self.check("Gaeilge", "connacht", "/ˈɡeːlʲ.ɟə/", ["ae", "consonant-quality", "unstressed-reduction", "stress-first"])
        self.check("Gaeilge", "munster", "/ˈɡeːlʲ.ɟə/")
        self.check("Gaeilge", "ulster", "/ˈɡeːlʲ.ɟə/")
        self.check("bád", "connacht", "/bˠaːd̪ˠ/", ["fada"])
        self.check("báid", "connacht", "/bˠaːdʲ/", ["fada"])
        self.check("bó", "connacht", "/bˠoː/")
        self.check("beo", "connacht", "/bʲoː/", ["eo"])
        self.check("leathan", "connacht", "/ˈl̠ʲa.hənˠ/")
        self.check("cailín", "connacht", "/ˈka.lʲiːnʲ/", ["fada", "stress-first"])
        self.check("cailín", "munster", "/ka.ˈlʲiːnʲ/", ["stress-munster"])
        self.check("cailín", "ulster", "/ˈka.lʲiːnʲ/")

    def test_ao_and_dialects(self):
        self.check("caol", "connacht", "/kiːlˠ/", ["ao"])
        self.check("caol", "munster", "/keːlˠ/", ["ao"])
        self.check("caol", "ulster", "/kiːlˠ/")
        self.check("naoi", "connacht", "/n̪ˠiː/")
        self.check("naoi", "munster", "/n̪ˠeː/")
        self.check("saol", "connacht", "/sˠiːlˠ/")
        self.check("gaoth", "connacht", "/ɡiː/", ["ao", "lenition-th"])
        self.check("taoiseach", "connacht", "/ˈt̪ˠiː.ʃəx/")
        self.check("taoiseach", "munster", "/ˈt̪ˠeː.ʃəx/")

    def test_single_short_and_long_vowels(self):
        self.check("mac", "connacht", "/mˠak/")
        self.check("te", "connacht", "/tʲɛ/")
        self.check("pic", "connacht", "/pʲɪc/")
        self.check("post", "connacht", "/pˠɔsˠt̪ˠ/")
        self.check("cáis", "connacht", "/kaːʃ/", ["fada"])
        self.check("dáil", "connacht", "/d̪ˠaːlʲ/", ["fada"])
        self.check("éan", "connacht", "/eːnˠ/", ["fada"])
        self.check("croí", "connacht", "/kɾˠiː/", ["long-i-digraph"])
        self.check("buí", "connacht", "/bˠiː/", ["long-i-digraph"])
        self.check("bián", "connacht", "/ˈbʲiː.aːnˠ/", ["hiatus"])
        self.check("sióg", "connacht", "/ˈʃiː.oːɡ/", ["hiatus"])
        self.check("sióg", "munster", "/ʃiː.ˈoːɡ/", ["hiatus", "stress-munster"])
        self.check("séú", "connacht", "/ˈʃeː.uː/", ["hiatus"])
        self.check("ruán", "munster", "/ɾˠuː.ˈaːnˠ/")

    def test_diphthongs_and_digraphs(self):
        self.check("fuar", "connacht", "/fˠuəɾˠ/", ["ia-ua"])
        self.check("fuair", "connacht", "/fˠuəɾʲ/", ["ia-ua"])
        self.check("bliain", "connacht", "/bʲl̠ʲiənʲ/", ["ia-ua", "fortis-l-n"])
        self.check("ceol", "connacht", "/coːlˠ/", ["eo"])
        self.check("seo", "connacht", "/ʃɔ/", ["eo"])
        self.check("deoch", "connacht", "/dʲɔx/", ["eo", "lenition-ch"])
        self.check("eochair", "connacht", "/ˈɔ.xəɾʲ/", ["eo"])
        self.check("Gaelach", "connacht", "/ˈɡeː.lˠəx/", ["ae"])
        self.check("faoistin", "connacht", "/ˈfˠiː.ʃtʲənʲ/")
        self.check("faoistin", "munster", "/ˈfˠeː.ʃtʲənʲ/")

    def test_io_iu_ui_ei_oi_ai_ea(self):
        self.check("fios", "connacht", "/fʲɪsˠ/", ["io"])
        self.check("bior", "connacht", "/bʲɪɾˠ/", ["io"])
        self.check("cion", "connacht", "/cɪnˠ/", ["io"])
        self.check("giota", "connacht", "/ˈɟɪ.t̪ˠə/", ["io"])
        self.check("siopa", "connacht", "/ˈʃʊ.pˠə/", ["io"])
        self.check("liom", "connacht", "/l̠ʲʊmˠ/", ["io"])
        self.check("ionga", "connacht", "/ˈʊŋ.ɡə/", ["io", "nc-ng"])
        self.check("fionn", "connacht", "/fʲʊn̪ˠ/", ["io"])
        self.check("fliuch", "connacht", "/fʲl̠ʲʊx/", ["iu"])
        self.check("duine", "connacht", "/ˈd̪ˠɪ.nʲə/", ["ui"])
        self.check("fuinneog", "connacht", "/ˈfˠɪ.n̠ʲoːɡ/", ["ui", "eo"])
        self.check("fuinneog", "munster", "/fˠɪ.ˈn̠ʲoːɡ/", ["stress-munster"])
        self.check("tuirne", "connacht", "/ˈt̪ˠuːɾˠ.nʲə/", ["ui"])
        self.check("suim", "connacht", "/sˠiːmʲ/", ["ui"])
        self.check("coill", "connacht", "/kəil̠ʲ/", ["oi"])
        self.check("coill", "munster", "/kiːl̠ʲ/")
        self.check("coillte", "connacht", "/ˈkəil̠ʲ.tʲə/")
        self.check("scoil", "connacht", "/sˠkɛlʲ/", ["oi"])
        self.check("troid", "connacht", "/t̪ˠɾˠɛdʲ/")
        self.check("oibre", "connacht", "/ˈɛ.bʲɾʲə/")
        self.check("coirnéal", "connacht", "/ˈkoːɾˠ.nʲeːlˠ/", ["oi"])
        self.check("gloine", "connacht", "/ˈɡl̪ˠɪ.nʲə/", ["oi"])
        self.check("anois", "connacht", "/ə.ˈnˠɪʃ/", ["oi", "stress-late"])
        self.check("cois", "connacht", "/kɔʃ/", ["oi"])
        self.check("goirt", "connacht", "/ɡɔɾˠtʲ/", ["oi", "r-broad"])
        self.check("boichte", "connacht", "/ˈbˠɔx.tʲə/", ["oi", "lenition-ch"])
        self.check("ceist", "connacht", "/cɛʃtʲ/", ["ei"])
        self.check("ceird", "connacht", "/ceːɾˠdʲ/", ["ei", "r-broad"])
        self.check("creimeadh", "connacht", "/ˈcɾʲɪ.mʲə/", ["ei"])
        self.check("greim", "connacht", "/ɟɾʲiːmʲ/", ["ei"])
        self.check("greim", "munster", "/ɟɾʲəimʲ/")
        self.check("baile", "connacht", "/ˈbˠa.lʲə/", ["ai-ea"])
        self.check("bean", "connacht", "/bʲanˠ/", ["ai-ea"])
        self.check("airde", "connacht", "/ˈaːɾˠ.dʲə/", ["ai-ea", "r-broad"])
        self.check("bearna", "connacht", "/ˈbʲaːɾˠ.nˠə/", ["ai-ea", "r-broad"])
        self.check("cill", "connacht", "/ciːl̠ʲ/", ["i-before-ll-nn-m"])
        self.check("cinnte", "connacht", "/ˈciːn̠ʲ.tʲə/", ["i-before-ll-nn-m"])
        self.check("im", "connacht", "/iːmʲ/", ["i-before-ll-nn-m"])
        self.check("imeacht", "connacht", "/ˈɪ.mʲəxt̪ˠ/")
        self.check("milis", "connacht", "/ˈmʲɪ.lʲəʃ/", ["unstressed-reduction"])

    def test_lengthening_before_sonorants(self):
        self.check("garda", "connacht", "/ˈɡaːɾˠ.d̪ˠə/", ["lengthening-r"])
        self.check("bord", "connacht", "/bˠoːɾˠd̪ˠ/", ["lengthening-r"])
        self.check("orlach", "connacht", "/ˈoːɾˠ.lˠəx/", ["lengthening-r"])
        self.check("burla", "connacht", "/ˈbˠuːɾˠ.lˠə/", ["lengthening-r"])
        self.check("murnán", "connacht", "/ˈmˠuːɾˠ.nˠaːnˠ/", ["lengthening-r"])
        self.check("carr", "connacht", "/kaːɾˠ/", ["r-broad"])
        self.check("fearr", "connacht", "/fʲaːɾˠ/")

    def test_ll_nn_m_ng_by_dialect(self):
        self.check("ceann", "connacht", "/caːn̪ˠ/", ["ll-nn-lengthening"])
        self.check("ceann", "munster", "/cəun̪ˠ/", ["ll-nn-lengthening"])
        self.check("ceann", "ulster", "/ciːn̪ˠ/", ["ll-nn-lengthening"])
        self.check("mall", "connacht", "/mˠaːl̪ˠ/")
        self.check("mall", "munster", "/mˠəul̪ˠ/")
        self.check("mall", "ulster", "/mˠal̪ˠ/")
        self.check("poll", "connacht", "/pˠəul̪ˠ/")
        self.check("poll", "ulster", "/pˠɔl̪ˠ/")
        self.check("trom", "connacht", "/t̪ˠɾˠuːmˠ/")
        self.check("trom", "munster", "/t̪ˠɾˠəumˠ/")
        self.check("trom", "ulster", "/t̪ˠɾˠɔmˠ/")
        self.check("long", "connacht", "/l̪ˠuːŋɡ/")
        self.check("long", "ulster", "/l̪ˠɔŋɡ/")
        self.check("feanntach", "connacht", "/ˈfʲaːn̪ˠ.t̪ˠəx/")
        self.check("dom", "connacht", "/d̪ˠɔmˠ/")   # preposition keeps a short vowel


class TestLenitionEclipsisAndVowelUnits(PronounceCase):
    def test_lenition(self):
        self.check("bhí", "connacht", "/vʲiː/", ["lenition-bh-mh"])
        self.check("bhain", "connacht", "/wanʲ/", ["lenition-bh-mh"])
        self.check("bhain", "munster", "/vˠanʲ/")
        self.check("bhain", "ulster", "/wanʲ/")
        self.check("mhór", "connacht", "/woːɾˠ/")
        self.check("mhór", "munster", "/vˠoːɾˠ/")
        self.check("lámha", "connacht", "/ˈl̪ˠaː.wə/")
        self.check("lámha", "munster", "/ˈl̪ˠaː.vˠə/")
        self.check("sibh", "connacht", "/ʃɪvʲ/")
        self.check("uimhir", "connacht", "/ˈɪ.vʲəɾʲ/")
        self.check("cháis", "connacht", "/xaːʃ/", ["lenition-ch"])
        self.check("cheist", "connacht", "/çɛʃtʲ/")
        self.check("deich", "connacht", "/dʲɛç/")
        self.check("oíche", "connacht", "/ˈiː.çə/")
        self.check("taoiseach", "connacht", "/ˈt̪ˠiː.ʃəx/")
        self.check("dhorn", "connacht", "/ɣoːɾˠnˠ/", ["lenition-dh-gh"])
        self.check("dhearg", "connacht", "/ˈjaɾˠəɡ/")
        self.check("gheata", "connacht", "/ˈja.t̪ˠə/")
        self.check("ádh", "connacht", "/aː/")
        self.check("fáidh", "connacht", "/fˠaːj/")
        self.check("dóigh", "connacht", "/d̪ˠoːj/")
        self.check("Eoghan", "connacht", "/ˈoː.ənˠ/")
        self.check("fhuinneog", "connacht", "/ˈɪ.n̠ʲoːɡ/", ["lenition-fh"])
        self.check("shiúil", "connacht", "/huːlʲ/", ["lenition-sh"])
        self.check("pholl", "connacht", "/fˠəul̪ˠ/", ["lenition-ph"])
        self.check("phríosún", "connacht", "/ˈfʲɾʲiː.sˠuːnˠ/")
        self.check("athair", "connacht", "/ˈa.həɾʲ/", ["lenition-th"])
        self.check("ith", "connacht", "/ɪh/")
        self.check("maith", "connacht", "/mˠah/")
        self.check("bláth", "connacht", "/bˠl̪ˠaː/", ["lenition-th"])
        self.check("cliath", "connacht", "/cl̠ʲiə/")
        self.check("gaoth", "connacht", "/ɡiː/")

    def test_eclipsis_and_initial_clusters(self):
        self.check("bpoll", "connacht", "/bˠəul̪ˠ/", ["eclipsis"])
        self.check("dtír", "connacht", "/dʲiːɾʲ/", ["eclipsis"])
        self.check("gceist", "connacht", "/ɟɛʃtʲ/", ["eclipsis"])
        self.check("mbéal", "connacht", "/mʲeːlˠ/", ["eclipsis"])
        self.check("ndorn", "connacht", "/n̪ˠoːɾˠnˠ/", ["eclipsis"])
        self.check("ngasúr", "connacht", "/ˈŋa.sˠuːɾˠ/", ["eclipsis"])
        self.check("bhfuil", "connacht", "/wɪlʲ/", ["eclipsis"])
        self.check("bhfuil", "munster", "/vˠɪlʲ/")
        self.check("bhfuil", "ulster", "/wɪlʲ/")
        self.check("tsolais", "connacht", "/ˈt̪ˠɔ.lˠəʃ/", ["eclipsis"])
        self.check("an tsolais", "connacht", "/anˠ ˈt̪ˠɔ.lˠəʃ/")
        self.check("cnoc", "connacht", "/kɾˠɔk/", ["n-after-consonant"])
        self.check("cnaipe", "connacht", "/ˈkɾˠa.pʲə/")
        self.check("gnéas", "connacht", "/ɟɾʲeːsˠ/")
        self.check("mná", "connacht", "/mˠɾˠaː/")
        self.check("sreang", "connacht", "/sˠɾˠaŋɡ/", ["s-clusters"])
        self.check("sféar", "connacht", "/sˠfʲeːɾˠ/", ["s-clusters"])
        self.check("speal", "connacht", "/sˠpʲalˠ/")
        self.check("sméar", "connacht", "/sˠmʲeːɾˠ/")
        self.check("scéal", "connacht", "/ʃceːlˠ/")
        self.check("ancaire", "connacht", "/ˈaŋ.kə.ɾʲə/", ["nc-ng"])
        self.check("rinc", "connacht", "/ɾʲɪɲc/")
        self.check("teanga", "connacht", "/ˈtʲaŋ.ɡə/")
        self.check("cuing", "connacht", "/kɪɲɟ/")
        self.check("greadta", "connacht", "/ˈɟɾʲa.t̪ˠə/", ["interior-dt"])
        self.check("goidte", "connacht", "/ˈɡɛ.tʲə/")
        self.check("carr", "connacht", "/kaːɾˠ/")
        self.check("air", "connacht", "/aɾʲ/")
        self.check("obair", "connacht", "/ˈɔ.bˠəɾʲ/")
        self.check("jab vóta veidhlín zú xileafón", "connacht", "/dʒabˠ ˈwoː.t̪ˠə ˈvʲəi.lʲiːnʲ zˠuː ˈzɪ.lʲə.fˠoːnˠ/", ["loan-letters"])

    def test_verbal_f_endings(self):
        self.check("déanfaidh", "connacht", "/ˈdʲeːnˠ.hiː/", ["verbal-f", "idh-igh"])
        self.check("déarfaidh", "connacht", "/ˈdʲeːɾˠ.hiː/", ["verbal-f"])
        self.check("dhófadh", "connacht", "/ˈɣoː.həx/", ["verbal-f", "adh-unstressed"])
        self.check("dhófadh", "ulster", "/ˈɣoː.huː/")
        self.check("déanfar", "connacht", "/ˈdʲeːnˠ.həɾˠ/", ["verbal-f"])
        self.check("déanfaimid", "connacht", "/ˈdʲeːnˠ.hə.mʲədʲ/", ["verbal-f"])
        # Ordinary f stays /f/.
        self.check("fear", "connacht", "/fʲaɾˠ/")
        self.assertNotIn("verbal-f", focal.pronounce("fear")["applied_rules"])

    def test_lenited_coda_vowel_units(self):
        self.check("samhradh", "connacht", "/ˈsˠəu.ɾˠə/", ["abh-amh", "adh-unstressed"])
        self.check("samhradh", "munster", "/ˈsˠəu.ɾˠə/")
        self.check("samhradh", "ulster", "/ˈsˠəu.ɾˠuː/")
        self.check("leabhar", "connacht", "/l̠ʲəuɾˠ/", ["abh-amh"])
        self.check("leabhar", "ulster", "/l̠ʲoːɾˠ/")
        self.check("leabhair", "connacht", "/l̠ʲəuɾʲ/")
        self.check("Feabhra", "connacht", "/ˈfʲəu.ɾˠə/")
        self.check("abhainn", "connacht", "/əun̠ʲ/")
        self.check("gabháil", "connacht", "/ˈɡa.waːlʲ/")
        self.check("gabháil", "munster", "/ɡa.ˈvˠaːlʲ/")
        self.check("Domhnach", "connacht", "/ˈd̪ˠoː.nˠəx/", ["omh-umh"])
        self.check("comhar", "connacht", "/koːɾˠ/")
        self.check("comhairle", "connacht", "/ˈkoːɾˠ.lʲə/")
        self.check("domhain", "connacht", "/d̪ˠoːnʲ/")
        self.check("Mumhan", "connacht", "/mˠuːnˠ/")
        self.check("cumhra", "connacht", "/ˈkuː.ɾˠə/")
        self.check("ciumhais", "connacht", "/cuːʃ/")
        self.check("bodhar", "connacht", "/bˠəuɾˠ/", ["odh-ogh-obh"])
        self.check("doghra", "connacht", "/ˈd̪ˠəu.ɾˠə/")
        self.check("lobhra", "connacht", "/ˈl̪ˠəu.ɾˠə/")
        self.check("aghaidh", "connacht", "/əi/", ["adh-agh"])
        self.check("adharc", "connacht", "/əiɾˠk/")
        self.check("adhairt", "connacht", "/əiɾˠtʲ/")
        self.check("meadhg", "connacht", "/mʲəiɡ/")
        self.check("aidhleann", "connacht", "/ˈəi.lʲən̪ˠ/")
        self.check("bacaigh", "connacht", "/ˈbˠa.kiː/", ["idh-igh"])
        self.check("nigh", "connacht", "/n̠ʲiː/")
        self.check("ligh", "connacht", "/l̠ʲiː/")
        self.check("guigh", "connacht", "/ɡiː/")
        self.check("tuillidh", "connacht", "/ˈt̪ˠɪ.l̠ʲiː/")
        self.check("feidhm", "connacht", "/fʲəimʲ/", ["eidh-eigh"])
        self.check("leigheas", "connacht", "/l̠ʲəisˠ/")
        self.check("oidhre", "connacht", "/ˈəi.ɾʲə/")
        self.check("oigheann", "connacht", "/əin̪ˠ/")
        self.check("ubh", "connacht", "/ʊw/", ["ubh"])
        self.check("dubh", "connacht", "/d̪ˠʊw/")
        self.check("dubh", "munster", "/d̪ˠʊvˠ/")
        self.check("tiubh", "connacht", "/tʲʊw/")
        self.check("déanamh", "connacht", "/ˈdʲeː.nˠəw/", ["unstressed-amh"])
        self.check("déanamh", "munster", "/ˈdʲeː.nˠəvˠ/")
        self.check("déanamh", "ulster", "/ˈdʲeː.nˠuː/")
        self.check("creideamh", "connacht", "/ˈcɾʲɛ.dʲəw/")
        self.check("briseadh", "connacht", "/ˈbʲɾʲɪ.ʃə/", ["adh-unstressed"])
        self.check("briseadh", "ulster", "/ˈbʲɾʲɪ.ʃuː/")
        self.check("margadh", "connacht", "/ˈmˠaɾˠə.ɡə/", ["adh-unstressed", "epenthesis"])


class TestStressAndRhythm(PronounceCase):
    def test_munster_stress(self):
        self.check("bádóir", "connacht", "/ˈbˠaː.d̪ˠoːɾʲ/")
        self.check("bádóir", "munster", "/bˠaː.ˈd̪ˠoːɾʲ/", ["stress-munster"])
        self.check("bacach", "connacht", "/ˈbˠa.kəx/")
        self.check("bacach", "munster", "/bˠə.ˈkax/", ["stress-munster"])
        self.check("Gaelach", "munster", "/ˈɡeː.lˠəx/", ["stress-first"])
        self.check("cruóg", "connacht", "/ˈkɾˠuː.oːɡ/")
        self.check("cruóg", "munster", "/kɾˠuː.ˈoːɡ/")
        self.check("naíonán", "munster", "/n̪ˠiː.ˈnˠaːnˠ/")
        self.check("oibríonn", "munster", "/ɛ.ˈbʲɾʲiːn̪ˠ/")

    def test_late_stress_words(self):
        self.check("amháin", "connacht", "/ə.ˈwaːnʲ/", ["stress-late"])
        self.check("amháin", "munster", "/ə.ˈvˠaːnʲ/")
        self.check("tobac", "connacht", "/t̪ˠə.ˈbˠak/")
        self.check("amach", "connacht", "/ə.ˈmˠax/")
        self.check("abhaile", "connacht", "/ə.ˈwa.lʲə/")
        self.check("amárach", "connacht", "/ə.ˈmˠaː.ɾˠəx/")
        self.check("inniu", "connacht", "/ɪ.ˈn̠ʲuː/")
        self.check("inné", "connacht", "/ɪ.ˈn̠ʲeː/")
        self.check("isteach", "connacht", "/ɪ.ˈʃtʲax/")
        self.check("anseo", "connacht", "/ənʲ.ˈʃɔ/")
        self.check("arís", "connacht", "/ə.ˈɾʲiːʃ/")

    def test_compounds_and_phrases(self):
        r = self.check("an-mhaith", "connacht", "/anˠ ˈwah/", ["compound-stress", "lenition-bh-mh"])
        self.assertEqual(r["orth_display"], "an-mhaith")
        self.assertEqual(r["syllables"], ["anˠ", "ˈwah"])
        self.check("an-mhaith", "munster", "/anˠ ˈvˠah/")
        self.check("mór-roinn", "connacht", "/mˠoːɾˠ ˈɾˠiːn̠ʲ/", ["compound-stress"])
        self.check("Dia duit", "connacht", "/dʲiə d̪ˠɪtʲ/")
        self.check("Conas atá tú?", "connacht", "/ˈkʊ.nˠəsˠ ˈa.t̪ˠaː t̪ˠuː/")
        self.check("d'fhág", "connacht", "/d̪ˠaːɡ/", ["lenition-fh"])

    def test_epenthesis(self):
        self.check("gorm", "connacht", "/ˈɡɔɾˠəmˠ/", ["epenthesis"])
        self.check("dearg", "connacht", "/ˈdʲaɾˠəɡ/", ["epenthesis"])
        self.check("dorcha", "connacht", "/ˈd̪ˠɔɾˠə.xə/", ["epenthesis"])
        self.check("ainm", "connacht", "/ˈanʲəmʲ/", ["epenthesis"])
        self.check("leanbh", "connacht", "/ˈl̠ʲanˠəw/", ["epenthesis"])
        self.check("leanbh", "munster", "/ˈl̠ʲanˠəvˠ/")
        self.check("marbh", "connacht", "/ˈmˠaɾˠəw/")
        self.check("banbh", "connacht", "/ˈbˠanˠəw/")
        self.check("bolg", "connacht", "/ˈbˠɔlˠəɡ/")
        self.check("dearmad", "connacht", "/ˈdʲaɾˠə.mˠəd̪ˠ/")
        self.check("airgead", "connacht", "/ˈaɾʲə.ɟəd̪ˠ/")
        # No epenthesis after a long vowel or before a voiceless stop.
        self.check("bord", "connacht", "/bˠoːɾˠd̪ˠ/")
        self.assertNotIn("epenthesis", focal.pronounce("bord")["applied_rules"])
        self.assertNotIn("epenthesis", focal.pronounce("ort")["applied_rules"])


class TestOutputShape(unittest.TestCase):
    def test_gaeilge_trace_and_syllables(self):
        r = focal.pronounce("Gaeilge")
        self.assertEqual(r["word"], "gaeilge")
        self.assertEqual(r["display_word"], "Gaeilge")
        self.assertEqual(r["orth_display"], "gaeil·ge")
        self.assertEqual(r["syllables"], ["ˈɡeːlʲ", "ɟə"])
        self.assertEqual([(t["text"], t["ipa"]) for t in r["tokens"]],
                         [("g", "ɡ"), ("aei", "eː"), ("l", "lʲ"), ("g", "ɟ"), ("e", "ə")])
        self.assertEqual(len(r["comparison"]), 3)
        self.assertTrue(r["comparison"][0]["current"])
        self.assertEqual(r["ipa"], r["comparison"][0]["ipa"])
        self.assertIn("/api/audio?", r["audio"]["url"])
        self.assertEqual(r["audio"]["voice"], "ga_CO_snc_piper")
        self.assertIn("Rule-based", r["disclaimer"])

    def test_chunks_include_absorbed_letters(self):
        r = focal.pronounce("aghaidh")
        self.assertEqual([(t["text"], t["ipa"]) for t in r["tokens"]], [("aghaidh", "əi")])
        self.assertEqual(r["orth_display"], "aghaidh")
        leabhar = focal.pronounce("leabhar")
        self.assertEqual([t["text"] for t in leabhar["tokens"]], ["l", "eabha", "r"])
        eabh = [rule for rule in leabhar["rules"] if rule["id"] == "abh-amh"][0]
        self.assertEqual([(c["text"], c["ipa"]) for c in eabh["chunks"]], [("eabha", "əu")])
        comhairle = focal.pronounce("comhairle")
        omh = [rule for rule in comhairle["rules"] if rule["id"] == "omh-umh"][0]
        self.assertEqual([(c["text"], c["ipa"]) for c in omh["chunks"]], [("omhai", "oː")])
        self.assertEqual([t["text"] for t in comhairle["tokens"]], ["c", "omhai", "r", "l", "e"])

    def test_token_rules_all_known_and_applied_order(self):
        corpus = ["Gaeilge", "leabhar", "geimhreadh", "Domhnach", "bhfuil", "an-mhaith",
                  "d'fhág", "gorm", "bhí", "jab", "xileafón", "gceist", "nigh", "baint"]
        for word in corpus:
            for dialect in focal.DIALECTS:
                r = focal.pronounce(word, dialect)
                self.assertTrue(r["applied_rules"])
                for rid in r["applied_rules"]:
                    self.assertIn(rid, focal.RULES_BY_ID, f"{word}: unknown rule {rid}")
                for t in r["tokens"]:
                    for rid in t["rules"]:
                        self.assertIn(rid, focal.RULES_BY_ID)
                # rule cards follow applied_rules order
                self.assertEqual([c["id"] for c in r["rules"]], r["applied_rules"])
                self.assertEqual(r["ipa"], "/" + r["ipa_body"] + "/")

    def test_spelling_rules_have_chunks(self):
        skip = {"stress-first", "stress-munster", "stress-late", "compound-stress", "epenthesis"}
        for word in ["Gaeilge", "leabhar", "fuinneog", "bhfuil", "an-mhaith", "samhradh"]:
            for dialect in focal.DIALECTS:
                r = focal.pronounce(word, dialect)
                for card in r["rules"]:
                    if card["id"] in skip:
                        continue
                    self.assertTrue(card["chunks"], f"{word} [{dialect}] {card['id']} has no chunks")

    def test_normalisation(self):
        base = focal.pronounce("Gaeilge")
        for variant in ["  GAEILGE!! ", "gaeilge", "Gaeilge.", "Gaeilge…".replace("…", "")]:
            got = focal.pronounce(variant)
            self.assertEqual(got["ipa"], base["ipa"])
            self.assertEqual(got["word"], "gaeilge")
        self.assertEqual(focal.pronounce("  GAEILGE!! ")["display_word"], "Gaeilge")
        self.assertEqual(focal.pronounce("Ḃean")["ipa"], focal.pronounce("bhean")["ipa"])
        self.assertEqual(focal.pronounce("Dia   duit")["ipa"], "/dʲiə d̪ˠɪtʲ/")
        self.assertEqual(focal.pronounce("Dia duit")["orth_display"], "dia duit")

    def test_errors(self):
        for bad in ["", "   ", "...", "hello123", "foo_bar", "😀", "a" * 81]:
            with self.assertRaises(focal.PronunciationError, msg=repr(bad)):
                focal.pronounce(bad)
        with self.assertRaises(focal.PronunciationError):
            focal.pronounce("Gaeilge", "leinster")
        with self.assertRaises(focal.PronunciationError):
            focal.pronounce("Gaeilge", "not-a-dialect")


class TestRulesCatalog(unittest.TestCase):
    def test_catalog_shape(self):
        ids = [r["id"] for r in focal.RULES]
        self.assertEqual(len(ids), len(set(ids)))
        for rule in focal.RULES:
            self.assertIn(rule["category"], focal.RULE_CATEGORIES)
            self.assertTrue(rule["title"])
            self.assertTrue(rule["summary"])
            self.assertTrue(rule["examples"], rule["id"])
            for ex in rule["examples"]:
                focal.pronounce(ex)   # every example must be pronounceable

    def test_every_rule_reachable_by_its_examples(self):
        for rule in focal.RULES:
            hit = False
            for ex in rule["examples"]:
                for dialect in focal.DIALECTS:
                    if rule["id"] in focal.pronounce(ex, dialect)["applied_rules"]:
                        hit = True
            self.assertTrue(hit, f"rule {rule['id']} is never applied to its own examples")

    def test_list_rules_includes_dialects(self):
        lib = focal.list_rules()
        self.assertEqual(lib["categories"], focal.RULE_CATEGORIES)
        self.assertEqual(set(lib["dialects"]), set(focal.DIALECTS))
        self.assertEqual(len(lib["rules"]), len(focal.RULES))


class TestHTML(unittest.TestCase):
    def test_page_is_self_contained_and_complete(self):
        html = focal.APP_HTML
        self.assertNotIn("__APP_HTML_PLACEHOLDER__", html)
        self.assertTrue(html.lstrip().startswith("<!doctype html>"))
        self.assertIn("</html>", html)
        for marker in ['id="search-form"', 'id="sound-map"', 'id="result-rules"',
                       'id="rules-library"', 'id="play-btn"', 'id="view-rules"']:
            self.assertIn(marker, html)
        # No external scripts/styles: the app must work offline (audio aside).
        self.assertNotIn("<script src=", html)
        self.assertNotIn('rel="stylesheet"', html)
        self.assertNotIn("http://", html.replace("http://www.w3.org/2000/svg", ""))
        # Only the ABAIR link is an external URL.
        self.assertEqual(html.count("https://"), 1)
        self.assertIn("https://www.abair.ie", html)


class TestHTTPServer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = focal.FocalServer(("127.0.0.1", 0), focal.FocalHandler, quiet=True)
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def get(self, path):
        url = f"http://127.0.0.1:{self.port}{path}"
        try:
            with urllib.request.urlopen(url, timeout=10) as resp:
                return resp.status, dict(resp.headers), resp.read()
        except urllib.error.HTTPError as err:
            return err.code, dict(err.headers), err.read()

    def test_index(self):
        status, headers, body = self.get("/")
        self.assertEqual(status, 200)
        self.assertIn("text/html", headers["Content-Type"])
        self.assertIn("Content-Security-Policy", headers)
        self.assertIn(b"Focal", body)
        self.assertEqual(headers["X-Content-Type-Options"], "nosniff")

    def test_rules(self):
        status, _, body = self.get("/api/rules")
        self.assertEqual(status, 200)
        data = json.loads(body)
        self.assertEqual(len(data["rules"]), len(focal.RULES))
        self.assertIn("dialects", data)

    def test_pronounce(self):
        status, headers, body = self.get("/api/pronounce?word=cail%C3%ADn&dialect=munster")
        self.assertEqual(status, 200)
        self.assertIn("application/json", headers["Content-Type"])
        data = json.loads(body)
        self.assertEqual(data["ipa"], "/ka.ˈlʲiːnʲ/")
        self.assertEqual(data["dialect"], "munster")
        self.assertEqual(len(data["comparison"]), 3)
        self.assertEqual(data["comparison"][0]["ipa"], "/ˈka.lʲiːnʲ/")

    def test_pronounce_defaults_and_errors(self):
        status, _, body = self.get("/api/pronounce?word=Gaeilge")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(body)["dialect"], "connacht")

        status, _, body = self.get("/api/pronounce?word=hello123")
        self.assertEqual(status, 400)
        self.assertIn("error", json.loads(body))

        status, _, body = self.get("/api/pronounce?word=Gaeilge&dialect=leinster")
        self.assertEqual(status, 400)

        status, _, body = self.get("/api/pronounce")
        self.assertEqual(status, 400)

        status, _, body = self.get("/api/nope")
        self.assertEqual(status, 404)

    def test_audio_proxy_success(self):
        fake = b"RIFF" + b"\x00" * 60
        with mock.patch.object(focal, "fetch_abair_audio", return_value=(fake, ["1", "g"])) as m:
            status, headers, body = self.get("/api/audio?text=Gaeilge&dialect=connacht")
        self.assertEqual(status, 200)
        self.assertEqual(headers["Content-Type"], "audio/wav")
        self.assertEqual(body, fake)
        m.assert_called_once_with("gaeilge", "connacht")

    def test_audio_proxy_errors(self):
        with mock.patch.object(focal, "fetch_abair_audio", side_effect=focal.TTSError("ABAIR is down")):
            status, _, body = self.get("/api/audio?text=Gaeilge")
        self.assertEqual(status, 502)
        self.assertEqual(json.loads(body)["error"], "ABAIR is down")

        status, _, body = self.get("/api/audio?text=hello123")
        self.assertEqual(status, 400)
        status, _, body = self.get("/api/audio?text=Gaeilge&dialect=nope")
        self.assertEqual(status, 400)

    def test_audio_disabled_server(self):
        srv = focal.FocalServer(("127.0.0.1", 0), focal.FocalHandler, quiet=True, no_audio=True)
        port = srv.server_address[1]
        t = threading.Thread(target=srv.serve_forever, daemon=True)
        t.start()
        try:
            url = f"http://127.0.0.1:{port}/api/audio?text=Gaeilge"
            with self.assertRaises(urllib.error.HTTPError) as ctx:
                urllib.request.urlopen(url, timeout=5)
            self.assertEqual(ctx.exception.code, 503)
        finally:
            srv.shutdown()
            srv.server_close()

    def test_health(self):
        status, _, body = self.get("/api/health")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(body)["dialects"], ["connacht", "munster", "ulster"])


class TestTTSCache(unittest.TestCase):
    def test_cache_and_validation(self):
        with mock.patch.object(focal, "_audio_cache", focal.OrderedDict()):
            calls = []

            class FakeResp:
                def __init__(self, payload):
                    self.payload = payload

                def read(self):
                    return json.dumps(self.payload).encode()

                def __enter__(self):
                    return self

                def __exit__(self, *a):
                    return False

            wav = b"RIFF" + b"\x01" * 80
            payload = {"audioContent": focal.base64.b64encode(wav).decode(), "phonemes": ["1", "g"]}

            def fake_urlopen(req, timeout=0):
                calls.append(req.full_url)
                return FakeResp(payload)

            with mock.patch.object(focal.urllib.request, "urlopen", side_effect=fake_urlopen):
                audio, phonemes = focal.fetch_abair_audio("gaeilge", "connacht")
                audio2, _ = focal.fetch_abair_audio("gaeilge", "connacht")
            self.assertEqual(audio, wav)
            self.assertEqual(audio2, wav)
            self.assertEqual(phonemes, ["1", "g"])
            self.assertEqual(len(calls), 1)   # second call served from cache
            self.assertIn("voice=ga_CO_snc_piper", calls[0])
            self.assertIn("input=gaeilge", calls[0])

    def test_bad_payloads_raise_tts_error(self):
        wav = b"RIFF" + b"\x00" * 10   # too short to be a WAV file
        cases = [
            {"audioContent": focal.base64.b64encode(wav).decode()},   # too short for RIFF header
            {"audioContent": focal.base64.b64encode(b"not a wav file at all" * 4).decode()},
            {"phonemes": []},
        ]
        for payload in cases:
            class FakeResp:
                def read(self): return json.dumps(payload).encode()
                def __enter__(self): return self
                def __exit__(self, *a): return False
            with mock.patch.object(focal, "_audio_cache", focal.OrderedDict()), \
                 mock.patch.object(focal.urllib.request, "urlopen", return_value=FakeResp()):
                with self.assertRaises(focal.TTSError):
                    focal.fetch_abair_audio("gaeilge", "connacht")


class TestCLI(unittest.TestCase):
    def test_cli_prints_ipa_and_rules(self):
        out = subprocess.run(
            [sys.executable, "focal.py", "cailín", "--dialect", "munster"],
            cwd=os.path.dirname(os.path.abspath(__file__)),
            capture_output=True, text=True, timeout=20,
        )
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("Cailín  [Munster]  /ka.ˈlʲiːnʲ/", out.stdout)
        self.assertIn("Munster stress moves rightwards", out.stdout)
        self.assertNotIn("Traceback", out.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)
