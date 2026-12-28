import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLATFORM_DIR = ROOT / "platform"
if str(PLATFORM_DIR) not in sys.path:
    sys.path.insert(0, str(PLATFORM_DIR))

import verifier  # noqa: E402


class TestVerifier(unittest.TestCase):
    def test_parse_query_samples(self):
        q1 = verifier.parse_query("MARCO POLO SAMOA-PRK916")
        self.assertEqual(q1["factory"], "AGT")
        self.assertEqual(q1["article"], "PRK916")
        self.assertEqual(q1["collection"], "Marco Polo")

        q2 = verifier.parse_query("50167 Дуб Янте Eventum Aqua Lock")
        self.assertEqual(q2["factory"], "Свисс Кроно")
        self.assertEqual(q2["article"], "50167")
        self.assertEqual(q2["collection"], "Eventum")
        self.assertTrue(q2["hasAquaOut"])

        q3 = verifier.parse_query("EPL178 Дуб Сория Светло-серый")
        self.assertEqual(q3["factory"], "Эггер Гагарин")
        self.assertEqual(q3["article"], "EPL178")

        q4 = verifier.parse_query("ЛП 8мм 33кл без фаски")
        self.assertEqual(q4["thickness"], "8")
        self.assertEqual(q4["loadClass"], "33")
        self.assertEqual(q4["bevel"], "-")

    def test_empty_value_of_official_record_is_not_refilled(self):
        # AGT: "24 h" without what is protected was dropped by the owner on 2026-12-26; collections.json still has it.
        for coll in ("Effect", "Effect Elegance", "Natura Line", "PRUVA"):
            r = verifier.lookup_product(f"AGT {coll}", factory="AGT", collection=coll, online=False)
            self.assertEqual(r["collection"], coll)
            self.assertEqual(r["collObject"]["waterHours"], "", coll)
        self.assertEqual(verifier.lookup_product("AGT MOOD", factory="AGT", collection="MOOD", online=False)["collObject"]["waterHours"], "72")

    def test_article_in_several_collections(self):
        row = {"sheet": "Ламинат", "factory": "AGT", "spec": "", "art": "PRK903", "key": "PRK903", "decor": "Everest", "ch": True}
        cat = [{**row, "coll": c, "nom": c + " PRK903 Everest", "th": t, "cl": k}
               for c, t, k in (("Effect Elegance", "12", "33"), ("Effect Premium", "12", "33"), ("Effect", "8", "32"))]
        old = dict(verifier._CATALOG_CACHE)
        verifier._CATALOG_CACHE.update(items=cat)
        try:
            for coll, tc in (("Effect", "8/32"), ("Effect Premium", "12/33"), ("Effect Elegance", "12/33")):
                r = verifier.lookup_product(f"AGT {coll} PRK903 Everest", online=False)
                self.assertEqual((r["collection"], r["collObject"]["thickClass"], r["warnings"]), (coll, tc, []))
            self.assertIn("нескольких коллекциях", " ".join(verifier.lookup_product("PRK903 Everest", online=False)["warnings"]))
        finally:
            verifier._CATALOG_CACHE.clear()
            verifier._CATALOG_CACHE.update(old)

    def test_official_record_is_not_overwritten_from_the_studio(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "v.json"
            p.write_text(verifier.VERIFIED_PATH.read_text(encoding="utf-8"), encoding="utf-8")
            before = p.read_bytes()
            for coll, tc in (("Effect", "8/32"), ("EFFECT", "12/33"), ("Marco Polo", "")):
                with self.assertRaisesRegex(ValueError, "подтверждены заводом"):
                    verifier.save_verified_entry({"factory": "AGT", "collection": coll, "thickClass": tc, "source": "x",
                                                  "verifiedBy": "platform_saved"}, path=p)
            self.assertEqual(p.read_bytes(), before)

    def test_saving_keeps_fields_the_form_does_not_show(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "v.json"
            base = {"factory": "AGT", "collection": "Effect", "thickClass": "8/32", "source": "x"}
            verifier.save_verified_entry({**base, "boardWidth": "191"}, path=p)
            self.assertEqual(verifier.save_verified_entry({**base, "ac": "4"}, path=p)["boardWidth"], "191")

    def test_aqua_plus_alone_gives_no_hours(self):
        # Egger Classic Aqua+ is 24 h, PRO 48 is 48 h: plain "Aqua+" must not imply 48.
        q = verifier.parse_query("EPL139 Дуб Муром Classic Aqua+ 8мм 33кл")
        self.assertTrue(q["hasAquaPlus"])
        self.assertFalse(q["hasPro48"])
        self.assertTrue(verifier.parse_query("ПРО 48 АКВА+ EPL178")["hasPro48"])

    def test_extract_specs_from_text(self):
        text_agt = (
            "Ламинат AGT Marco Polo Samoa PRK916. Толщина: 8 мм. "
            "Класс нагрузки: 32 класс (AC4). Класс эмиссии E0. "
            "Водостойкость 24 часа. Фаска V4 с 4-х сторон. Замок L2C Lock System. "
            "Страна производства: Турция."
        )
        sp = verifier.extract_specs_from_text(text_agt, url="https://example.com/agt")
        self.assertEqual(sp["thickness"]["value"], "8")
        self.assertEqual(sp["loadClass"]["value"], "32")
        self.assertEqual(sp["ac"]["value"], "4")
        self.assertEqual(sp["emission"]["value"], "E0")
        self.assertEqual(sp["waterHours"]["value"], "24")
        self.assertEqual(sp["bevel"]["value"], "+")
        self.assertEqual(sp["bevelType"]["value"], "V4")
        self.assertEqual(sp["lock"]["value"], "L2C Lock System")
        self.assertEqual(sp["country"]["value"], "Турция")

        text_sk = (
            "Swiss Krono ламинат 8 мм 33 класс AC5. Сертификат пожарной безопасности КМ2. "
            "Технология Aqua Out защищает стыки 24 часа. Класс эмиссии Е1."
        )
        sp2 = verifier.extract_specs_from_text(text_sk, url="https://example.ru/sk")
        self.assertEqual(sp2["fireClass"]["value"], "КМ2")
        self.assertEqual(sp2["waterHours"]["value"], "24")
        self.assertEqual(sp2["lock"]["value"], "AquaOut")
        self.assertEqual(sp2["emission"]["value"], "E1")

    def test_multisource_consensus_and_conflict(self):
        pages = [
            {
                "ok": True,
                "url": "https://site-a.ru/p1",
                "domain": "site-a.ru",
                "specs": {
                    "fireClass": {"value": "КМ2", "url": "https://site-a.ru/p1", "snippet": "КМ2"},
                    "ac": {"value": "4", "url": "https://site-a.ru/p1", "snippet": "AC4"},
                    "lock": {"value": "5G", "url": "https://site-a.ru/p1", "snippet": "5G"},
                },
            },
            {
                "ok": True,
                "url": "https://site-b.by/p2",
                "domain": "site-b.by",
                "specs": {
                    "fireClass": {"value": "КМ2", "url": "https://site-b.by/p2", "snippet": "КМ2"},
                    "ac": {"value": "4", "url": "https://site-b.by/p2", "snippet": "AC4"},
                },
            },
            {
                "ok": True,
                "url": "https://site-c.kz/p3",
                "domain": "site-c.kz",
                "specs": {
                    "ac": {"value": "5", "url": "https://site-c.kz/p3", "snippet": "AC5"},
                },
            },
            {
                "ok": True,
                "url": "https://site-d.com/p4",
                "domain": "site-d.com",
                "specs": {
                    "ac": {"value": "5", "url": "https://site-d.com/p4", "snippet": "AC5"},
                },
            },
        ]
        agreed, warns = verifier.consensus_from_pages(pages, min_domains=2)
        self.assertEqual(agreed["fireClass"]["value"], "КМ2")
        self.assertEqual(agreed["fireClass"]["status"], "multi_source")
        self.assertEqual(len(agreed["fireClass"]["sources"]), 2)
        self.assertNotIn("lock", agreed)  # only 1 domain
        self.assertEqual(agreed["ac"]["status"], "conflict")
        self.assertEqual(agreed["ac"]["value"], "")
        self.assertTrue(any("ac:" in w for w in warns))

    def test_lookup_offline_seven_specs(self):
        r1 = verifier.lookup_product("MARCO POLO SAMOA-PRK916", online=False)
        self.assertEqual(r1["factory"], "AGT")
        self.assertEqual(r1["sevenReady"], 7)
        self.assertEqual(r1["fields"]["emission"]["value"], "E0")
        self.assertEqual(r1["fields"]["country"]["value"], "Турция")

        r2 = verifier.lookup_product("50167 Дуб Янте Eventum Aqua Lock", online=False)
        self.assertEqual(r2["factory"], "Свисс Кроно")
        self.assertEqual(r2["sevenReady"], 7)
        self.assertEqual(r2["fields"]["lock"]["value"], "AquaOut")
        self.assertEqual(r2["fields"]["lock"]["status"], "nomenclature_rule")
        self.assertEqual(r2["fields"]["waterHours"]["value"], "25")
        self.assertEqual(r2["fields"]["country"]["value"], "Россия")

    def test_kronopol_aqua_block_and_zero(self):
        b = verifier.lookup_product("Paloma Aqua block 8мм 80194 Дуб Хуберто", factory="Кронопол", online=False)["fields"]
        self.assertEqual(b["waterHours"]["value"], "24")
        z = verifier.lookup_product("Aurum Fiori Aqua Zero 10/33 фаска", factory="Кронопол", online=False)["fields"]
        self.assertEqual(z["waterHours"]["value"], "72")
        self.assertEqual(z["lock"]["value"], "Aqua Pearl")
        i = verifier.lookup_product("Aurum Infinity Aqua Zero 10/33 фаска", factory="Кронопол", online=False)["fields"]
        self.assertNotEqual(i.get("waterHours", {}).get("value"), "72")

    def test_aqua_lock_rule_swiss_krono_only(self):
        r = verifier.lookup_product("ЛП 8мм 32кл 59967 Caspian Дуб Литакия Lock", factory="Свисс Кроно", online=False)
        self.assertEqual(r["fields"]["lock"]["value"], "AquaOut")
        self.assertEqual(r["fields"]["waterHours"]["value"], "25")
        other = verifier.lookup_product("EPL139 Дуб Муром Aqua Lock", factory="Эггер Гагарин", online=False)
        f = other["fields"]
        self.assertNotEqual(f.get("lock", {}).get("value"), "AquaOut")
        self.assertNotEqual(f.get("waterHours", {}).get("value"), "25")

    def test_save_and_delete_verified_entry(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "verified.json"
            saved = verifier.save_verified_entry(
                {
                    "factory": "AGT",
                    "collection": "TestColl",
                    "thickClass": "8/32",
                    "ac": "4",
                    "emission": "E0",
                    "source": "https://www.agtwood.com/test",
                },
                path=p,
            )
            self.assertEqual(saved["key"], "agt::testcoll::8/32")
            items = verifier.load_verified(path=p)
            self.assertEqual(len(items), 1)
            self.assertTrue(verifier.delete_verified_entry(saved["key"], path=p))
            self.assertEqual(len(verifier.load_verified(path=p)), 0)


if __name__ == "__main__":
    unittest.main()
