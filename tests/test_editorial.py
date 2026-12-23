import copy
import re
import sys
import unittest
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from wiki_catalog import validate_catalog
from wiki_data import DataError
from wiki_details import load_publication_inputs
from wiki_display import content_model, dependencies, page_namespace
from wiki_render import (
    RETIRED_PAGES, acquisition_probability, audit_report, base_value_text, build_pages, count_range,
    image_for, known, pixel_image, validate_reader_pages, validate_reader_text,
)


def gameplay_record(record):
    """Fingerprint quantities, conditions' IDs and provenance separately from prose."""
    return {
        key: ({k: v for k, v in value.items() if k != "scope"}
              if key == "probability" and isinstance(value, dict) else value)
        for key, value in record.items() if key not in {"condition", "odds_note", "summary"}
    }


class EditorialTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data, cls.catalog, cls.details = load_publication_inputs(ROOT)
        cls.pages = build_pages(ROOT, cls.data, cls.catalog, cls.details)

    def test_base_values_use_coins_and_state_sub_copper_fractions(self):
        for value, expected in ((Decimal("2.2"), "{{Coins|220}}"), (0, "{{Coins|0}}"),
                                (Decimal("0.005"), "<nowiki>0.5</nowiki> copper"), (Decimal("0.002"), "<nowiki>0.2</nowiki> copper"),
                                (Decimal("0.001"), "<nowiki>0.1</nowiki> copper"), (Decimal("0.125"), "<nowiki>12.5</nowiki> copper")):
            self.assertEqual(base_value_text(value), expected)
        for value in ("-1", "NaN"):
            with self.subTest(value=value), self.assertRaises(DataError):
                base_value_text(Decimal(value))
        self.assertFalse(any("silver equivalents" in text for text in self.pages.values()))
        self.assertIn("<td>{{Coins|100}} = {{Coins|100|copper}}</td>", self.pages["Silver Coin"])

    def test_patch_1026_weight_fixes_preserve_costs_pocket_scope_and_menu_limits(self):
        fire = self.pages["Fire"]
        self.assertIn("weight of the whole consumed amount", fire)
        self.assertIn("1, 1.4, 1.8, 2.2, 2.6 and 3 AP", fire)
        self.assertIn("charged before the success roll", fire)
        self.assertIn("Lighting a held torch does not consume the selected batch", fire)
        hood = self.pages["Clay's Magus Hood"]
        self.assertIn("3 x 3 pocket", hood)
        self.assertIn("Stacking, splitting, transferring or consuming items keeps the pocket's contents weightless", hood)
        initializer = next(row for row in self.details["profiles"] if row["id"] == "item-264-initializer")
        self.assertEqual(initializer["values"]["initial-weight"], 0.6)
        self.assertIn("without closing an unrelated open inventory", self.pages["Placing objects"])
        self.assertIn("Empty temporary stashes still close normally", self.pages["Version 1.0.2.6"])
        self.assertIn("Drop Item can be rebound and saved for both keyboard and controller", self.pages["Controls"])
        for title in ("Fire", "Placing objects"):
            guide = next(row for row in self.catalog["guides"] if row["title"] == title)
            self.assertTrue(any(ref["source"] == "game-data-1026" for ref in guide["evidence"]), title)
        effect = next(row for row in self.catalog["item_effects"] if row["entity"] == "item-264")
        self.assertTrue(any(ref["source"] == "game-data-1026" for ref in effect["evidence"]))

    def test_patch_1027_harvest_stages_bonus_gate_and_rebinding(self):
        controls = self.pages["Controls"]
        self.assertIn("Drop Item can be rebound and saved for both keyboard and controller", controls)
        self.assertNotIn("Drop rebinding is unreliable", controls)
        self.assertNotIn("rebinding limitation", controls)
        self.assertIn("Ordinary search-result stashes still block that selection", controls)
        planting = next(row for row in self.catalog["guides"] if row["title"] == "Planting")
        harvest = next(row for row in planting["tables"] if row["after"] == 11)
        self.assertEqual([row[1:3] for row in harvest["rows"]],
                         [["1", "0"], ["1", "0"], ["1", "1"], ["2", "1"], ["2", "2"]])
        self.assertIn("Green Fingers can add one only when the base harvest already contains an item", self.pages["Planting"])
        for title in ("Creepy-Crawlies", "Green Fingers"):
            self.assertIn("nonempty base", self.pages[title], title)
        self.assertIn("Repeated ground-plant rolls require", self.pages["Creepy-Crawlies"])
        self.assertIn("Bramble and Elderwort berries use the separate check", self.pages["Creepy-Crawlies"])
        self.assertIn("one roll plus another for every three ranks", self.pages["Planting"])
        self.assertIn("Not in the patch notes:", self.pages["Version 1.0.2.7"])
        for title in ("Controls", "Planting"):
            guide = next(row for row in self.catalog["guides"] if row["title"] == title)
            self.assertTrue(any(ref["source"] == "game-data-1027" for ref in guide["evidence"]), title)
        self.assertIn("Crawl to Safety", self.pages["Death"])
        self.assertIn("same fixed price", self.pages["Currency and trading"])

    def test_patch_1028_scopes_turnip_harvesting_languages_and_unknown_date(self):
        planting = next(row for row in self.catalog["guides"] if row["title"] == "Planting")
        harvest = next(row for row in planting["tables"] if row["after"] == 11)
        self.assertEqual([row[3] for row in harvest["rows"]], ["0", "1", "1", "2", "2"])
        self.assertIn("Ordinary harvesting is unavailable at the first stage", self.pages["Planting"])
        self.assertIn("special tile-state overrides remain", self.pages["Planting"])
        source = next(row for row in self.catalog["acquisition"]["sources"] if row["id"] == "plant-harvesting")
        turnip = next(row for row in source["rows"] if row["id"] == "harvest-turnip")
        self.assertIn("zero at the first stage", turnip["probability"]["scope"])
        self.assertEqual(turnip["quantity"], {"min": 0, "max": 2})
        self.assertEqual({ref["source"] for ref in turnip["evidence"]}, {"game-data-1028"})
        self.assertIn("NatureData1-or3-override", turnip["evidence"][1]["key"])
        self.assertIn("UI file still lacks three keys", self.pages["Game mechanics"])
        self.assertIn("Bestiary files now cover every corresponding English key", self.pages["Game mechanics"])
        self.assertIn("literal word <code>unknown</code>", self.pages["Game mechanics"])
        self.assertIn("release date is unconfirmed", self.pages["Version 1.0.2.8"])
        self.assertNotIn("released on", self.pages["Version 1.0.2.8"])
        self.assertIn("third-person address", self.pages["Version 1.0.2.8"])

    def test_patch_1050_keeps_brewery_generation_and_consumable_limits_explicit(self):
        brewery = self.pages["Ancient Brewery"]
        self.assertIn("37.5%", brewery)
        self.assertIn("Already generated areas are not retrofitted", brewery)
        self.assertIn("not an item that can be carried or crafted", brewery)
        self.assertNotIn("item-301", {row["id"] for row in self.data["entities"]})
        recipes = [row for row in self.data["entries"]
                   if row["kind"] == "recipe" and row["details"]["station"] == "Ancient Brewery"]
        self.assertEqual(len(recipes), 8)
        arrow = next(row for row in recipes if row["details"]["outputs"][0]["item"] == "item-306")
        self.assertEqual(arrow["details"]["outputs"], [{"item": "item-306", "quantity": 4}])
        self.assertIn("not a flat 3.4 damage", self.pages["Poison Arrow IV"])
        self.assertIn("does not fill every wounded or missing health cell", self.pages["Salve of Wonders"])
        self.assertIn("not a uniform roll", self.pages["Intact Bat Eye"])
        self.assertIn("4.5 tiles", self.pages["Dark Vision"])
        self.assertIn("does not create a missing map", self.pages["Placing objects"])
        self.assertIn("direct dismantle branches do not spend AP", self.pages["Placing objects"])
        self.assertIn("80-tile-ring search limit", self.pages["Areas"])
        self.assertIn("0.256", self.pages["Distinct Cairn"])
        self.assertIn("0.35", self.pages["Flask of Fire"])
        image = image_for("item-38", self.data["illustrations"])
        self.assertEqual(image["file_title"], "File:Campfire icon (1.0.5.0, cropped).png")
        self.assertEqual(image["cropped_from"]["file_title"], "File:Campfire icon (1.0.5.0).png")

    def test_patch_1051_prices_capacity_saved_contents_and_optional_controls(self):
        oil = self.pages["Lamp Oil"]
        for phrase in ("220 oil units", "up to 10 units", "keeps its saved amount",
                       "full bottle still weighs 1.6 kg", "5-121 units"):
            self.assertIn(phrase, oil)
        self.assertIn("100 and 120 fuel units", oil)
        for entity in ("item-110", "item-112"):
            row = next(r for r in self.catalog["unit_prices"]["prices"] if r["entity"] == entity)
            self.assertEqual(row["value"], 5)
            self.assertEqual(row["evidence"][0]["source"], "game-data-1051")
        pools = {row["id"]: row for row in self.catalog["acquisition"]["pools"]}
        self.assertNotIn("item-110", pools["skeleton-outdoors"]["eligible_item_ids"])
        self.assertIn("item-112", pools["skeleton-indoors"]["eligible_item_ids"])
        controls = self.pages["Controls"]
        self.assertIn("off by default when no preference has been saved", controls)
        self.assertIn("choice is saved between sessions", controls)
        self.assertIn("Mouse control is unchanged".lower(), controls.lower())
        self.assertNotIn("the cursor now snaps", controls)
        version = self.pages["Version 1.0.5.1"]
        self.assertIn("5-82", version)
        self.assertIn("22 December 2026", version)
        self.assertNotIn("This wiki shows 1.0.5.0 values", self.pages["Version 1.0.5.0"])

    def test_construction_action_listing_shows_its_world_sprite(self):
        # Finish Raft is never an {{Item}}, but the Items list still shows its reviewed world sprite.
        raft = image_for("item-171", self.data["illustrations"])
        line = next(line for line in self.pages["Items"].splitlines() if 'id="item-Finish_Raft"' in line)
        self.assertNotIn("{{Item|", line)
        self.assertIn(pixel_image(raft, 32, 32, "Finish Raft", "Finish Raft") + " [[Finish Raft|", line)

    def test_complete_publication_is_reader_facing(self):
        validate_reader_pages(self.pages)
        audit = audit_report(self.data, self.catalog, self.details)
        for source in self.data["sources"]:
            self.assertIn(source["sha256"], audit)
            self.assertFalse(any(source["sha256"] in text for text in self.pages.values()))
        self.assertNotIn("25000", self.pages["World generation"])
        self.assertIn('id="area-seed-ceiling"', self.pages["World generation"])
        for title in ("Main Page", "Items", "Bestiary", "NPCs", "Nature", "Skills",
                      "Crafting", "Weather", "Quests and journal", "World generation"):
            intro = re.split(r"\n(?:== |<div|<span)", self.pages[title], maxsplit=1)[0]
            self.assertLess(len(intro.split()), 180, title)

    def test_shared_copy_drops_generic_disclaimers_but_keeps_useful_item_details(self):
        for title, text in self.pages.items():
            for phrase in ("Base stats can change with equipment, condition and other effects.",
                           "Base values; equipment, condition and other effects can change them.",
                           "An individual item's condition can be lower."):
                self.assertNotIn(phrase, text, title)
        self.assertIn("Maximum durability:", self.pages["Steel Chestplate"])
        self.assertIn("See [[Resting]] for recovery rates.", self.pages["Improvised Bedroll"])
        self.assertIn("Base weight is before crafting adjustments", self.pages["Steel Chestplate"])

    def test_inferred_version_mentions_are_grouped_without_claiming_changes(self):
        for title in ("Controls", "Mirk Lurker"):
            text = self.pages[title]
            history = [line for line in text.splitlines() if line.startswith("Version history: ")]
            self.assertEqual(len(history), 1, title)
            versions = re.findall(r"\[\[Version ([\d.]+)\|", history[0])
            self.assertEqual(versions, sorted(versions, key=lambda version: tuple(map(int, version.split(".")))))
            self.assertNotIn("\nChanged in [[", text)
        self.assertIn("[[Version 1.0.0.0|", self.pages["Mirk Lurker"])
        self.assertTrue(any("\nNew in [[Version " in text for text in self.pages.values()))
        self.assertFalse(any("The wiki now shows values from" in text for text in self.pages.values()))
        self.assertIn("no separate 0.9.6.1 binary comparison", self.pages["Version 0.9.6.1"])

    def test_current_guides_resolve_conflicting_prose_without_losing_restrictions(self):
        terrain = next(row for row in self.catalog["guides"] if row["title"] == "Terrain")
        movement = {row[0]["tile"]: row[1] for table in terrain["tables"]
                    for row in table["rows"] if isinstance(row[0], dict) and "tile" in row[0]}
        self.assertEqual(movement["Sand"], "1.2 when bare and dry")
        self.assertEqual(movement["Mud"], "1.4 when bare and dry")
        self.assertNotIn("the same as sand", self.pages["Mud"])
        self.assertIn("Most trees lose life very slowly", self.pages["Tree health and chopping"])
        self.assertIn("until the story restriction is lifted", self.pages["Planting"])
        self.assertIn("A separate nearby pickup holds", self.pages["Toadkin Shaman"])
        pickup_ref = {
            "source": "game-data-1018",
            "section": "gml_Object_obj_being_Alarm_0",
            "key": "index42.lootArray.item162/extraArr/obj_container",
        }
        shaman = next(row for row in self.catalog["classifications"] if row["entity"] == "being-42")
        loot = next(row for row in self.catalog["acquisition"]["sources"] if row["id"] == "shaman-remains")
        self.assertIn(pickup_ref, shaman["ability"]["evidence"])
        self.assertIn(pickup_ref, loot["evidence"])
        self.assertIn("=== <nowiki>Window options</nowiki> ===", self.pages["Controls"])
        self.assertIn("=== <nowiki>Moving and linking menus</nowiki> ===", self.pages["Controls"])
        self.assertNotIn("The drop branch adds no explicit AP charge", self.pages["Controls"])
        self.assertNotIn("Dropping this way costs no AP", self.pages["Controls"])

    def test_audit_and_contributor_credits_never_reach_published_pages(self):
        audit = audit_report(self.data, self.catalog, self.details)
        headings = set(re.findall(r"^==+ *(.+?) *==+$", audit, re.M))
        self.assertIn("Artwork review", headings)
        intro = audit.split("\n", 1)[0]
        self.assertFalse([title for title in self.pages if "audit" in title.lower()])
        game_artists, contributors, notes = set(), set(), set()
        for record in self.data["illustrations"]:
            notes.add(record.get("rights_note", ""))
            for part in record.get("creator", "").split(";"):
                part = part.strip()
                if part.lower().startswith("game artwork by "):
                    game_artists.add(part[16:].strip())
                elif part:
                    contributors.add(part.split(" (")[0].strip())
        contributors -= game_artists
        self.assertIn("DavidLokison", contributors)
        for title, text in self.pages.items():
            page_headings = set(re.findall(r"^==+ *(.+?) *==+$", text, re.M))
            self.assertFalse(headings & page_headings, title)
            self.assertNotIn(intro, text, title)
            for name in contributors:
                self.assertNotIn(name, text, title)
            for note in filter(None, notes):
                self.assertNotIn(note, text, title)

    def test_research_retirement_keeps_managed_safe_redirects(self):
        for title, target in RETIRED_PAGES.items():
            self.assertEqual(self.pages[title], f"#REDIRECT [[{target}]]\n")
            self.assertNotIn(target, RETIRED_PAGES)
            self.assertIn(target, self.pages)
        self.assertEqual(self.pages["Getting started"], "#REDIRECT [[Starting equipment]]\n")
        self.assertEqual(self.pages["World seed logic"], "#REDIRECT [[World generation]]\n")

    def test_uncertainty_is_local_not_a_blanket_source_disclaimer(self):
        marker = self.pages["Template:Unverified"]
        self.assertEqual(page_namespace("Template:Unverified"), 10)
        self.assertEqual(content_model("Template:Unverified"), "wikitext")
        self.assertIn("[unverified]", marker)
        self.assertIn('title="This claim has not been confirmed."', marker)
        marked = {title for title, text in self.pages.items()
                  if "{{Unverified}}" in text and not title.startswith("Template:")}
        self.assertEqual(marked, {"Alchemy workstation"})
        self.assertEqual(self.pages["Alchemy workstation"].count("{{Unverified}}"), 2)
        self.assertIn("Template:Unverified", dependencies(self.pages["Alchemy workstation"]))
        self.assertNotIn("{{Unverified}}", self.pages["Strider"])
        self.assertNotIn("{{Unverified}}", self.pages["Ranger Bhato"])
        self.assertEqual(known(None), "Unknown")
        self.assertEqual(count_range(None), "Unknown")
        self.assertEqual(known(0), "<nowiki>0</nowiki>")
        self.assertEqual(known(False), "No")
        # 0.8.9.9 documented the former Unwanted Guard (now Survivor), so it no longer shows Unknown.
        for title in ("Firesteel", "Mixed ground debris"):
            self.assertIn("Unknown", self.pages[title])
        variable = next(row for source in self.catalog["acquisition"]["sources"]
                        for row in source["rows"] if row["probability"] is None)
        self.assertIn("Unknown", acquisition_probability(variable))
        self.assertNotIn("0%", acquisition_probability(variable))

    def test_visible_text_tooltips_transcluded_copy_and_retired_links_are_checked(self):
        for bad in (
            "Missing evidence", '<span title="Reviewed initializer">5</span>',
            "<span title='Reviewed initializer'>5</span>",
            '<span title = "Missing evidence">5</span>',
            "<span alt\t=\t'Missing evidence'>5</span>",
            '<span aria-label\n =\n "Missing evidence">5</span>',
            "<span title = provenance>5</span>",
            '<span title="Missing evid&#101;nce">5</span>',
            "<onlyinclude>Source-inspected result</onlyinclude>",
            "[[Source provenance#Profiles|More details]]",
            "#REDIRECT [[Research policy]]",
            "The prior correction of the ordinary population updater remains valid.",
            "Neither new settings row has a matching save case.",
        ):
            with self.subTest(bad=bad), self.assertRaises(DataError):
                validate_reader_pages({"Example": bad})
        validate_reader_text("Example", '<span id="stats-base"></span>Base weight: Unknown.')
        validate_reader_text("Quest", "Collect evidence for Clay's research.")
        validate_reader_text("Controls", "Ground containers cannot be locked. Drop rebinding is unreliable.")
        validate_reader_text("Cave", "Placement can fail; existing inhabitants remain.")
        self.assertIn("Research in progress", self.pages["Quests and journal"])
        self.assertIn("Search the target ruins for surviving evidence.", self.pages["Quests and journal"])
        with self.assertRaises(DataError):
            validate_reader_pages({"Source provenance": "The former ledger."})

    def test_fact_editorial_overrides_cannot_change_values_or_scope(self):
        for change in (
            {"fact": "turn-minutes", "value": 0},
            {"fact": "turn-minutes", "confidence": "observed"},
            {"fact": "not-a-fact", "description": "Text."},
            {"fact": "turn-minutes", "description": ""},
        ):
            catalog = copy.deepcopy(self.catalog)
            catalog["fact_display"] = [change]
            with self.assertRaises(DataError):
                validate_catalog(catalog, self.data)

    def test_retirement_respects_human_edits_and_never_deletes(self):
        from test_sync import FakeWiki, ours
        from sync_wiki import sync
        desired = {title: self.pages[title] for title in RETIRED_PAGES}
        wiki = FakeWiki({
            "Source provenance": ours("Old source ledger"),
            "Research policy": ("Human contribution", "Editor", "Update"),
            "Evidence and spoilers": ours("Old caveats"),
        })
        wiki.username = "WikiAdmin"
        report = sync(wiki, desired, "repo-sync: editorial", apply=True, log=lambda _: None)
        self.assertEqual(wiki.text("Source provenance"), desired["Source provenance"].strip())
        self.assertEqual(wiki.text("Evidence and spoilers"), desired["Evidence and spoilers"].strip())
        self.assertEqual(wiki.text("Research policy"), "Human contribution")
        self.assertEqual([row["title"] for row in report["skipped"]], ["Research policy"])
        self.assertFalse(any(call["action"] in {"delete", "move"} for call in wiki.calls))


if __name__ == "__main__":
    unittest.main()
