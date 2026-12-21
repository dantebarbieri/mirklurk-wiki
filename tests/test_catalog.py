import copy
import hashlib
import html
import json
import re
import sys
import unittest
from unittest.mock import patch
from pathlib import Path
from decimal import Decimal

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from build_wiki import build_pages, build_xml, literal, profile_value
from wiki_catalog import (
    category_definitions, default_catalog, entry_owners, entry_relations, fact_owners, page_locations,
    parse_catalog, validate_catalog,
)
from wiki_data import DataError, load_data, uncropped
from wiki_details import (
    MAX_DETAILS_BYTES, empty_details, load_publication_inputs, parse_details,
    parse_illustrations, validate_details,
)
from wiki_render import audit_report, image_caption, PAIRED_PROPERTIES, display_entry, fact_value, known, price_text, recipe_groups, recipe_profile_values
from test_wiki import illustration_data, research_data, synthetic_data
from smoke_deploy import refreshed_transclusion
from wiki_views import available_views, selective_view, transclusions
from wiki_anchors import entry_fragments, fragment, titled
from wiki_items import HIDDEN_DURABILITY as HIDDEN


class CatalogTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data, cls.catalog, cls.details = load_publication_inputs(ROOT)
        cls.pages = build_pages(ROOT, cls.data, cls.catalog, cls.details)
        cls.audit = audit_report(cls.data, cls.catalog, cls.details)
        cls.locations = page_locations(cls.data, cls.catalog)
        cls.owners = entry_owners(cls.data, cls.locations, entry_relations(cls.data, cls.catalog), cls.catalog)
        rows = sorted((display_entry(r, cls.catalog) for r in cls.data["entries"]), key=lambda r: r["id"])
        cls.shown = entry_fragments(rows, cls.owners, cls.locations, cls.catalog["construction_recipes"])

    def test_patch_1025_drop_and_fire_keep_input_stack_and_attempt_cost_limits(self):
        controls = self.pages["Controls"]
        for phrase in ("D (hold)", "D-pad Down", "entire hovered stack", "player-owned inventory bag",
                       "Keyboard input is held", "Controller input is a press", "first successful ring",
                       "item stays in inventory", "Drop Item can be rebound and saved",
                       "Strict Move uses its configured controller binding independently of Jump"):
            self.assertIn(phrase, controls)
        self.assertNotIn("Every binding can be changed", controls)
        fire = self.pages["Fire"]
        for phrase in ("1-2 cells allows up to 6", "3 cells up to 4", "4 cells up to 3",
                       "5 or more cells up to 2", "1, 1.4, 1.8, 2.2, 2.6 and 3 AP",
                       "charged before the success roll", "Lighting a held torch does not consume the selected batch"):
            self.assertIn(phrase, fire)
        self.assertIn("1 AP for a single item, plus 0.4 AP for each extra item", self.pages["Campfire"])
        self.assertNotIn("separate one-AP attempt", self.pages["Campfire"])
        guide = next(row for row in self.catalog["guides"] if row["title"] == "Controls")
        self.assertTrue(any(ref["source"] == "game-data-1027" and "Pad.StrictMove" in ref["key"]
                            for ref in guide["evidence"]))

    def test_patch_1025_crawl_is_bounded_and_lantern_offer_reaches_both_readers(self):
        death = self.pages["Death"]
        for phrase in ("From attempt 64", "at most 128 attempts", "original position",
                       "current wellbeing, not HP, to 1%", "40 to 120 durability-loss rolls"):
            self.assertIn(phrase, death)
        self.assertNotIn("Crawling moves you to a free, non-water tile at least", death)
        offer = next(row for row in self.data["entries"] if row["id"] == "merchant-26-item-110")
        self.assertEqual(offer["details"]["merchant"], "being-26")
        self.assertEqual(offer["details"]["item"], "item-110")
        self.assertIsNone(offer["details"]["price"])
        self.assertIn("|item=Lantern\n", self.pages["Gurb-Gurb"])
        self.assertIn("{{:Gurb-Gurb|view=offers|item=Lantern}}", self.pages["Lantern"])
        self.assertIn("merchant-26-item-110", self.catalog["unit_prices"]["covered_offers"])

    def test_merchants_share_fixed_prices_unlimited_wares_and_sale_rules(self):
        trading = self.pages["Currency and trading"]
        self.assertIn("same fixed price for each item", trading)
        self.assertIn("All merchants buy the same saleable items", trading)
        self.assertIn("Listed wares do not run out", trading)
        self.assertIn("unlimited buying funds", trading)
        self.assertIn("Quest items cannot be sold", trading)
        self.assertIn("Rift Weave becomes saleable after Clay's initial sample investigation", trading)
        self.assertIn("replaces the durability factor", trading)
        self.assertIn("rounded to whole copper", trading)
        self.assertIn("unlimited stock", self.pages["Merchants"])
        self.assertIn("Shop access depends on dialogue and story progress", trading)
        self.assertNotRegex(trading, r"negotiat|Template:Coins|Display quantities|finite stock|not guaranteed")
        for entry in self.data["entries"]:
            if entry["kind"] == "merchant":
                self.assertNotRegex(entry["summary"] + entry["conditions"],
                                    r"not evidence|require further verification|fixed transaction price")
                merchant = self.locations[entry["details"]["merchant"]]
                self.assertIn("Shared trading rules", self.pages[merchant])
                self.assertIn("{{:" + self.locations[entry["details"]["item"]] + "}}", self.pages[merchant])
        self.assertNotIn("negotiated", self.pages["Version 1.0.2.5"])
        lantern = next(row for row in self.catalog["unit_prices"]["prices"] if row["entity"] == "item-110")
        self.assertEqual(lantern["value"], Decimal("3.5"))
        self.assertIn("{{Coins|350}}", self.pages["Lantern"])

    def test_armor_points_guide_explains_and_lists_equipment_armor(self):
        page = self.pages["Armor points"]
        self.assertIn("rounded down to whole armor points", page)
        self.assertIn("at most three points for each HP cell", page)
        self.assertIn("multiplied by its current durability", page)
        self.assertIn("[[Armor points]]", self.pages["Game mechanics"])
        self.assertIn("[[Armor points]]", self.pages["Health and armor"])
        table = page.split("== Armor by item ==", 1)[1]
        armored = {row["entity"] for row in self.details["profiles"] if "item-armor" in row["values"]}
        locations = self.locations
        for identity in armored:
            self.assertIn("{{Item|" + locations[identity] + "}}", table)
        self.assertLess(table.index("{{Item|Steel Chestplate}}"), table.index("{{Item|Worn Socks}}"))
        self.assertIn("{{Item|Steel Chestplate}} || [[:Category:Outer torso equipment|Outer torso equipment]] || <nowiki>6</nowiki> || <nowiki>300</nowiki>", table)
        link = "[[Armor points|How equipment armor becomes armor layers in combat]]"
        self.assertIn(link, self.pages["Steel Chestplate"])
        self.assertIn(link, self.pages["Worn Socks"])
        self.assertNotIn(link, self.pages["Iron Hand Axe"])
        without = copy.deepcopy(self.catalog)
        without["guides"] = [row for row in without["guides"] if row["title"] != "Armor points"]
        pages = build_pages(ROOT, self.data, without, self.details)
        self.assertNotIn("Armor points", pages)
        self.assertNotIn(link, pages["Steel Chestplate"])

    def test_tree_health_guide_explains_life_and_lists_chopping_tools(self):
        page = self.pages["Tree health and chopping"]
        self.assertIn("Life never goes back up", page)
        self.assertIn("ten times cheaper", page)
        self.assertIn("[[Tree health and chopping]]", self.pages["Game mechanics"])
        for title in ("Willow", "Cypress", "Trollgnarl", "Elderwort Shrub", "Brambles", "Rift Vine", "Nature"):
            self.assertIn("[[Tree health and chopping]]", self.pages[title])
        self.assertIn("[[Tree health and chopping]]", self.pages["Tree and shrub harvesting"])
        table = page.split("== Tools by chopping strength ==", 1)[1]
        tools = {row["entity"] for row in self.details["profiles"] if "chopping-capability" in row["values"]}
        locations = self.locations
        self.assertEqual(len(tools), 25)
        for identity in tools:
            self.assertIn("{{Item|" + locations[identity] + "}}", table)
        self.assertLess(table.index("{{Item|Steel Felling Axe}}"), table.index("{{Item|Unarmed}}"))
        self.assertLess(table.index("{{Item|Unarmed}}"), table.index("{{Item|Serpent Fang}}"))
        self.assertIn("{{Item|Steel Felling Axe}} || <nowiki>4.2</nowiki> || <nowiki>7.6 AP</nowiki> || "
                      "<nowiki>9.2 AP</nowiki> (too high) || <nowiki>15.2 AP</nowiki> (too high)", table)
        self.assertIn("{{Item|Iron Felling Axe}} || <nowiki>4</nowiki> || <nowiki>8 AP</nowiki> ||", table)
        link = "[[Tree health and chopping|How chopping strength changes the AP cost of chopping]]"
        self.assertIn(link, self.pages["Iron Hand Axe"])
        self.assertNotIn(link, self.pages["Steel Chestplate"])


    def test_ordinary_titles_qualify_only_collisions(self):
        locations = self.locations
        self.assertEqual(locations["item-0"], "Wooden Buckler")
        self.assertEqual(locations["being-12"], "Ranger Bhato")
        self.assertEqual(locations["skill-0-0"], "Strider")
        self.assertEqual(locations["item-221"], "Turnip (item)")
        self.assertEqual(locations["nature-18"], "Turnip (nature)")
        self.assertEqual(len(self.catalog["pages"]), 391)
        self.assertEqual(sum(":" not in t and "''' groups " not in x for t, x in self.pages.items()), 522)
        self.assertEqual(sum(title.startswith("Category:") for title in self.pages), 125)
        self.assertTrue(all(row["title"] in self.pages for row in self.catalog["pages"]))
        self.assertEqual(len({row["entity"] for row in self.catalog["pages"]}), 391)

    def test_all_primary_records_and_typed_relationships_are_retained(self):
        locations = self.locations
        facts = fact_owners(self.data, locations)
        relations = entry_relations(self.data, self.catalog)
        entries = entry_owners(self.data, locations, relations, self.catalog)
        for fact in self.data["facts"]:
            with self.subTest(fact=fact["id"]):
                page = self.pages[facts[fact["id"]]]
                self.assertIn(f'id="{fragment("fact", fact["id"])}"', page)
                if not fact["id"].endswith("-base-armor") and fact["id"] != "area-seed-ceiling":
                    value = profile_value("initial-weight", fact["value"], {}, {}) if fact["id"].endswith("-base-weight") else fact_value(fact)
                    self.assertIn(value, page)
        for entry in self.data["entries"]:
            with self.subTest(entry=entry["id"]):
                page = self.pages[entries[entry["id"]]]
                self.assertIn(f'id="{self.shown[entry["id"]]}"', page)
                shown = display_entry(entry, self.catalog)
                if entry["kind"] in {"quest", "algorithm"}:
                    self.assertIn(literal(shown["summary"]), page)
                for identity in relations[entry["id"]]:
                    if entry["kind"] in {"quest", "algorithm", "recipe", "merchant"} and locations[identity] != entries[entry["id"]]:
                        if entry["kind"] == "merchant" and identity == entry["details"]["item"]:
                            self.assertIn("|item=" + locations[identity] + "\n", page)
                        elif entry["kind"] == "recipe" and identity.startswith("item-"):
                            self.assertIn("{{Item|" + locations[identity] + "|quantity=", page)
                        else:
                            self.assertIn(f'[[{locations[identity]}', page)
                    if locations[identity] != entries[entry["id"]] and "#" not in locations[identity] and entry["kind"] != "loot":
                        if entry["kind"] == "merchant" and identity == entry["details"]["item"]:
                            self.assertIn(
                                (entries[entry["id"]], (("item", locations[identity]), ("view", "offers"))),
                                transclusions(self.pages[locations[identity]]),
                            )
                            continue
                        link = "Recipes" if entry["kind"] == "recipe" else self.shown[entry["id"]]
                        self.assertIn(f'[[{entries[entry["id"]]}#{link}|', self.pages[locations[identity]])
        for entity in self.data["entities"]:
            target, _, anchor = locations[entity["id"]].partition("#")
            self.assertEqual(self.pages[target].count(f'id="{anchor}"'), 1 if anchor else 0)
        self.assertEqual(set(facts), {fact["id"] for fact in self.data["facts"]})
        self.assertEqual(set(entries), {entry["id"] for entry in self.data["entries"]})

    def test_complete_reviewed_profiles_keep_every_value_and_its_scope(self):
        self.assertEqual(
            hashlib.sha256((json.dumps({
                "schema_version": 1,
                "properties": [r for r in self.details["properties"] if r["id"] not in {
                    "equip-ap-cost", "inventory-slots-added", "storage-grid-width", "storage-grid-height"}],
                "profiles": [r for r in self.details["profiles"] if not r["id"].endswith(("-equip-cost", "-capacity"))],
            }, ensure_ascii=False, indent=2) + "\n").encode()).hexdigest(),
            "13bf13b083e107cf8101c1c3bbfb21934159c722da0de039a7b342c7dff9949c",
        )
        self.assertEqual(len(self.details["properties"]), 55)
        self.assertEqual(len(self.details["profiles"]), 648)
        self.assertEqual(len({row["entity"] for row in self.details["profiles"]}), 356)
        self.assertEqual(sum(len(row["values"]) for row in self.details["profiles"]), 3259)
        locations = self.locations
        entities = {row["id"]: row for row in self.data["entities"]}
        prices = {row["entity"]: row for row in self.catalog["unit_prices"]["prices"]}
        finals = {r["entity"] for r in self.details["profiles"] if "value" in r["values"]}
        coins = {row["entity"]: row for row in self.catalog["currency"]["coins"]}
        recipes = [row for row in self.data["entries"] if row["kind"] == "recipe"]
        for profile in self.details["profiles"]:
            with self.subTest(profile=profile["id"]):
                page = self.pages[locations[profile["entity"]]]
                self.assertEqual(page.count(f'id="{fragment("profile", profile["id"])}"'), 1)
                self.assertIn(literal(profile["context"]), self.audit)
                self.assertNotIn(literal(profile["context"]), page)
                folded = recipe_profile_values(profile, recipes, self.catalog.get("construction_recipes", []))
                for key, value in profile["values"].items():
                    grids = [grid for grid in self.details["grids"] if grid["entity"] == profile["entity"]]
                    if key == "being-armor" and any(g["kind"] == "health" for g in grids):
                        self.assertNotIn("<nowiki>Armor</nowiki> ||", page)
                    elif key in {"hp-grid-width", "hp-grid-height"} and any(g["kind"] == "health" for g in grids):
                        from wiki_display import grid_argument
                        health = next(g for g in grids if g["kind"] == "health")
                        self.assertIn("{{Health grid|" + grid_argument(health) + "}}", page)
                    elif "-pattern-" in key and any(g["kind"] == key.split("-")[0] for g in grids):
                        from wiki_display import grid_argument
                        grid = next(g for g in grids if g["kind"] == key.split("-")[0])
                        self.assertIn("{{Attack grid|" + grid_argument(grid), page)
                        for bound in ("min", "max"):
                            self.assertEqual(sum(c[bound] for row in grid["rows"] for c in row if c),
                                             profile["values"][grid["kind"] + "-pattern-" + bound])
                    elif key in folded:
                        self.assertIn(("|quantity=" + str(folded[key]) + "}}" if key == "craft-yield"
                                       else "|ap=" + known(folded[key])), page.split("== Recipes ==", 1)[1])
                    elif profile["entity"] in coins and key in {"initial-price", "initial-weight", "stack-limit"}:
                        field = {"initial-price": "value_in_silver", "initial-weight": "weight_grams", "stack-limit": "stack_limit"}[key]
                        expected = coins[profile["entity"]][field]
                        self.assertIn(price_text({"value": expected}) if key == "initial-price" else known(expected), page)
                    elif key == "initial-price" and profile["entity"] in finals:
                        continue
                    elif key == "durability-max" and (value < 2 or profile["entity"] in HIDDEN):
                        continue
                    elif key == "initial-price" and profile["entity"] in prices:
                        self.assertIn(selective_view(price_text(prices[profile["entity"]], self.data["illustrations"]), "price", True), page)
                    else:
                        self.assertIn("| No" if "treasure" in key else profile_value(key, value, entities, locations), page)
        for name in ("Flax", "Linen"):
            self.assertIn("unreleased content", self.pages[name])
            self.assertNotIn("== Stats ==", self.pages[name])

    def test_final_image_metadata_has_exact_coverage_without_guessed_frames(self):
        self.assertEqual(len(self.data["illustrations"]), 435)
        self.assertEqual(sum("cropped_from" in row for row in self.data["illustrations"]), 355)
        current = {row["id"]: row for row in self.data["illustrations"]}
        # 0.8.9.9 art, Finish Raft and the 0.9.1.0 flints came later.
        added = {f"item-{n}" for n in (*range(258, 263), *range(264, 276))} | {f"being-{n}" for n in range(36, 42)}
        later = added | {"item-171", "item-276", "item-277", "item-278", "item-279", "being-42", "being-43"}
        later |= {"item-284", "item-285", "item-286", "being-45", "being-46"}
        later |= {f"item-{n}" for n in (*range(280, 284), *range(288, 301), *range(302, 310))}
        every = [{key: value for key, value in uncropped(row).items() if key != "pixel_art"}
                 for row in self.data["illustrations"]
                 if not {"role", "guide"} & row.keys() and row.get("station") != "ancient-brewery"]
        self.assertEqual({row.get("entity") for row in every[-len(later):]}, later)
        images = [row for row in every if row.get("entity") not in later]
        # Pins include four verified 0.9.6.5 frame replacements, with new File titles.
        self.assertEqual(
            hashlib.sha256((json.dumps({"schema_version": 1, "illustrations": images}, ensure_ascii=False, indent=2) + "\n").encode()).hexdigest(),
            "09c1b9787c8dab8edc32adae529801673af0cbff6903ea858b54faa55b75439f",
        )
        replaced_trees = {"nature-4", "nature-7", "nature-17", "nature-20"}
        # 0.8.9.9 renames; old captions keep pins.
        renamed = {"skill-1-0-illustration": "Fire Striker skill icon.",
                   "being-35-illustration": "Unwanted Guard in-game sprite, shown in a representative frame."}
        self.assertTrue(all(current[key]["caption"] != old for key, old in renamed.items()))
        restored = [dict(row, caption=renamed.get(row["id"], row["caption"])) for row in images]
        old_art = {
            "item-224": "9303cca8289023e9081f543e8e8b7df2c975057a46c440f1afc1e56fa880efc3",
            "item-195": "6e7291b0134e9ee03856267e7e4403538a9a1c617829b13fe9d2861a1312742d",
            "item-58": "1a7cae3b3921719aa8550add8c1c2d4d1ee4d3700c37911b254067c67dad37fd",
            "item-260": "6982d9e34b0519c56172107a2c804b441e20c58f7a05ad2152ec76c9da8365f8",
        }
        # Restore only the replaced frames for the unchanged original-handoff pins.
        for row in restored:
            if row.get("entity") in old_art:
                suffix = "-0899" if row["entity"] == "item-260" else ""
                row.update(file_title=row["file_title"].replace(" (0.9.6.5)", ""),
                           sha256=old_art[row["entity"]],
                           evidence=[dict(ref, source=("game-data" if index == 0 else "items-en") + suffix)
                                     for index, ref in enumerate(row["evidence"])])
        buckler = next(row for row in restored if row.get("entity") == "item-0")
        buckler.update(file_title="File:Wood Buckler icon.png", caption="Wood Buckler inventory icon.")
        original_batch = {"schema_version": 1, "illustrations": [
            row for row in restored if "health_armor" not in row and row.get("entity") not in replaced_trees]}
        self.assertEqual(
            hashlib.sha256((json.dumps(original_batch, ensure_ascii=False, indent=2) + "\n").encode()).hexdigest(),
            "1dfedfdba1a92c1d22d0ddbf4831bdae54d0b6614adf9fffca1950f863810411",
        )
        self.assertEqual(len(images), 326)
        original = {"schema_version": 1, "illustrations": [
            row for row in restored if "entity" in row and row["entity"] not in replaced_trees]}
        self.assertEqual(hashlib.sha256((json.dumps(original, ensure_ascii=False, indent=2) + "\n").encode()).hexdigest(),
                         "c2469bcb4172ed9de1f4e6307af3a293593ab10c74e75bbadf8f587f297dcb6f")
        missing = {row["entity"] for row in self.catalog["pages"] if not row["entity"].startswith("damage-class-")} - {row["entity"] for row in every if "entity" in row}
        self.assertEqual(missing, {"item-31", "item-48", "item-49"})
        locations = self.locations
        for row in (row for row in self.data["illustrations"] if row.get("entity") in later):
            page = self.pages[locations[row["entity"]]]
            self.assertEqual(page.count(f'[[{row["file_title"]}|'), 1)
            self.assertIn(literal(image_caption(row).replace(" (0.9.9.7 tester)", "")), page)
            if "cropped_from" in row:
                self.assertNotIn(row["cropped_from"]["file_title"] + "|", page)
        self.assertIn("no inventory icon", self.pages[locations["item-171"]])
        self.assertNotIn("{{Item|Finish Raft", "".join(self.pages.values()))
        stations = {row["id"]: row for row in self.catalog["stations"]}
        for image in original_batch["illustrations"]:
            title = locations[image["entity"]] if "entity" in image else stations[image["station"]]["title"]
            page = self.pages[title]
            image = current[image["id"]]
            figures = [part.split("</div>", 1)[0] for part in page.split('class="pixel-art-figure"')[1:]]
            self.assertEqual(sum(figure.count(f'[[{image["file_title"]}|') for figure in figures), 1)
            self.assertIn(literal(image["sha256"]), self.audit)
            self.assertNotIn(image["sha256"], page)
            if "cropped_from" in image:
                self.assertNotIn(image["cropped_from"]["file_title"] + "|", page)
                self.assertIn(literal(image["cropped_from"]["file_title"]), self.audit)
            self.assertIn(literal(image_caption(image)), page)
        for identity in ("nature-6",):
            self.assertIn("not a complete mature specimen", self.pages[locations[identity]])

    def test_skill_specific_facts_and_algorithms_have_individual_owners(self):
        locations = self.locations
        owners = fact_owners(self.data, locations)
        mechanics = self.pages["Game mechanics"]
        for entity in self.data["entities"]:
            if entity["category"] != "skill":
                continue
            page = self.pages[locations[entity["id"]]]
            self.assertIn(f'id="{self.shown[entity["id"] + "-mechanics"]}"', page)
            for fact in self.data["facts"]:
                if fact["entity"] == entity["name"]:
                    self.assertEqual(owners[fact["id"]], locations[entity["id"]])
                    self.assertNotIn(literal(fact["description"]), mechanics)
        self.assertIn("[[Focused Mind|", self.pages["Level progression"])
        self.assertIn("[[Brewer|", self.pages["Alchemy workstation"])
        self.assertNotIn("{|", mechanics)
        self.assertNotIn("[[Getting started", self.pages["Main Page"])
        self.assertEqual(self.pages["Getting started"], "#REDIRECT [[Starting equipment]]\n")
        self.assertEqual(self.pages["Research policy"], "#REDIRECT [[Main Page]]\n")

    def test_all_internal_links_and_explicit_anchors_resolve(self):
        for title, text in self.pages.items():
            for target in re.findall(r"\[\[([^\]|]+)", text):
                target = target.removeprefix(":")
                if target.startswith("File:"):
                    continue
                page, _, anchor = target.partition("#")
                page = page or title
                with self.subTest(source=title, target=target):
                    self.assertTrue(page in self.pages, f"{title}: missing target {page}")
                    if anchor:
                        headings = {html.unescape(re.sub(r"<[^>]+>", "", heading)).replace(" ", "_")
                                    for heading in re.findall(r"^=+\s*(.*?)\s*=+$", self.pages[page], re.MULTILINE)}
                        self.assertTrue(f'id="{anchor}"' in self.pages[page] or anchor in headings, target)

    def test_title_collisions_missing_entities_and_bad_classification_fail(self):
        changes = [
            lambda c: c["pages"].pop(),
            lambda c: c["pages"][0].update(title=c["pages"][1]["title"]),
            lambda c: c["pages"][0].update(title="File:Injected.png"),
            lambda c: c["pages"][0].update(title="Main Page"),
            lambda c: c["pages"][0].update(title="Some_title"),
            lambda c: c["pages"][0].update(title="Injected#Section"),
            lambda c: c["pages"][0].update(aliases=["Items"]),
            lambda c: c["pages"][0].update(aliases=[c["pages"][1]["title"]]),
            lambda c: c["entry_links"].append({"entry": "not-present", "entities": ["item-0"]}),
            lambda c: c.update(classifications=[{
                "entity": "item-0", "kind": "npc", "confidence": "inferred",
                "evidence": self.data["entities"][0]["evidence"], "note": "Synthetic test.",
            }]),
        ]
        for change in changes:
            catalog = copy.deepcopy(self.catalog)
            change(catalog)
            with self.assertRaises(DataError):
                validate_catalog(catalog, self.data)
        with self.assertRaises(DataError):
            parse_catalog(b'{"schema_version":1,"schema_version":1}', self.data)

    def test_alias_is_redirect_and_never_replaces_an_index(self):
        data = synthetic_data()
        catalog = default_catalog(data)
        catalog["pages"][0]["aliases"] = ["Previous synthetic title"]
        pages = build_pages(ROOT, data, catalog)
        self.assertEqual(pages["Previous synthetic title"], "#REDIRECT [[Entity synthetic-item]]\n")

    def test_explicit_classification_is_cited_without_implying_hostility(self):
        data = research_data()
        catalog = default_catalog(data)
        catalog["classifications"] = [{
            "entity": "synthetic-being", "kind": "npc", "confidence": "inferred",
            "evidence": data["entities"][1]["evidence"], "note": "Synthetic classification only.",
        }]
        pages = build_pages(ROOT, data, catalog)
        self.assertIn("[[Synthetic merchant|", pages["NPCs"])
        self.assertIn("Synthetic classification only.", audit_report(data, catalog))
        self.assertNotIn("Synthetic classification only.", pages["Synthetic merchant"])
        self.assertNotIn("Characters now listed", pages["Bestiary"])
        self.assertNotIn("Synthetic merchant", pages["Bestiary"])

    def test_reviewed_npc_mapping_separates_characters_from_creatures(self):
        npcs = {row["entity"] for row in self.catalog["classifications"] if row["kind"] == "npc"}
        self.assertEqual(npcs, {f"being-{number}" for number in (5, 6, 8, 9, 12, 19, 20, 26, 33, 34, 35, 36)})
        self.assertEqual(len(self.catalog["classifications"]), 46)
        self.assertIn("Dead Unwanted is Viend before his revival", self.pages["Dead Unwanted"])
        bestiary = self.pages["Bestiary"]
        for name in ("Ranger Bhato", "Magus Clay", "Captain Eir", "Wilda", "Grand Mother"):
            self.assertIn(f"[[{name}|", self.pages["NPCs"])
            # Prose names Eir and Clay's boss form.
            self.assertNotIn("{{Creature|" + name + "}}", bestiary)
        for identity in npcs:
            self.assertNotIn(f'id="{titled("creature", self.locations[identity])}"', bestiary)

    def test_survivor_grouping_does_not_invent_hostility_or_encounters(self):
        # 0.8.9.9: Unwanted Guard is now Survivor.
        guard = next(row for row in self.catalog["classifications"] if row["entity"] == "being-35")
        page = self.pages["Survivor"]
        self.assertEqual(guard["kind"], "npc")
        self.assertEqual(guard["confidence"], "inferred")
        self.assertEqual(self.pages["Unwanted Guard"], "#REDIRECT [[Survivor]]\n")
        self.assertIn("Like friendly NPCs, they skip the player", page)
        self.assertIn("retaliate when attacked", page)
        self.assertIn("== Location and access ==", page)
        self.assertIn("Faction and targeting rules", page)
        self.assertIn("<nowiki>85</nowiki>%", page)
        self.assertNotIn("inferred character grouping", self.pages["NPCs"])
        self.assertIn("[[Category:NPCs]]", page)
        self.assertNotIn("[[Category:Bestiary]]", page)
        self.assertIn("[[Survivor|", self.pages["NPCs"])
        self.assertIn("[[Survivor|", self.pages["Category:NPCs"])
        self.assertNotIn("Survivor", self.pages["Category:Unwanted creatures"])
        self.assertNotIn("[[Survivor|", self.pages["Category:Bestiary"])
        self.assertNotIn('id="creature-Survivor"', self.pages["Bestiary"])
        self.assertIn(literal(guard["note"]), self.audit)
        self.assertNotIn(literal(guard["note"]), page)
        catalog = copy.deepcopy(self.catalog)
        next(row for row in catalog["classifications"] if row["entity"] == "being-35")["summary"] = ""
        with self.assertRaises(DataError):
            validate_catalog(catalog, self.data)

    def test_ambiguous_fact_identity_cannot_silently_select_a_page(self):
        data = synthetic_data()
        data["entities"][0]["name"] = "Same"
        second = copy.deepcopy(data["entities"][0])
        second["id"] = "second-item"
        data["entities"].append(second)
        data["facts"][0].update(entity="Same", page="Items")
        with self.assertRaises(DataError):
            fact_owners(data, {entity["id"]: entity["id"] for entity in data["entities"]})

    def test_catalog_and_profiles_order_do_not_change_output(self):
        catalog, details = copy.deepcopy(self.catalog), copy.deepcopy(self.details)
        for key in ("pages", "classifications", "entry_links", "guides", "damage_sources"):
            catalog[key].reverse()
        for key in ("profiles", "properties", "grids"):
            details[key].reverse()
        catalog["taxonomy"]["groups"].reverse()
        catalog["taxonomy"]["tags"].reverse()
        catalog["taxonomy"]["skill_groups"].reverse()
        for row in [*catalog["taxonomy"]["groups"], *catalog["taxonomy"]["tags"]]:
            row["members"].reverse()
            if "parents" in row:
                row["parents"].reverse()
        self.assertEqual(build_xml(self.pages), build_xml(build_pages(ROOT, self.data, catalog, details)))

    def test_player_pages_hide_identifiers_and_evidence_plumbing(self):
        for title, page in self.pages.items():
            if title in {"Source provenance", "Research policy", "Evidence and spoilers"}:
                continue
            visible = re.sub(r"\[\[File:.*?\]\]", "", page)
            visible = re.sub(r"\[\[([^\]|]+)\|([^\]]+)\]\]", r"\2", visible)
            visible = html.unescape(re.sub(r"<[^>]+>", "", visible))
            with self.subTest(title=title):
                self.assertNotRegex(visible, r"gml_\w+|\b\w*DB\[|quest_active_check|chopMod|daysAlive|Ygrid")
                self.assertNotRegex(visible, r"(?i)\b(?:Table|Stage|internal ID|station IDs?)\s*\d+|Evidence status|Source / section / key|Record ID|confidence")
                self.assertNotRegex(page, r"(?m)^.+\{\|")

    def test_bhato_has_compact_wares_and_journal_links_without_copied_prose(self):
        bhato = self.pages["Ranger Bhato"]
        self.assertEqual(bhato.count('{| class="wikitable"') + bhato.count('<table class="wikitable">'), 2)
        self.assertEqual(bhato.count('id="offer-'), 12)
        self.assertEqual(bhato.count("{{:"), 12)
        self.assertNotIn("{{:Currency and trading|view=stock}}", bhato)
        self.assertIn("[[:Category:Merchants#Trading_rules|Shared trading rules]]", bhato)
        self.assertIn("[[Ranger Bhato|", self.pages["Merchants"])
        self.assertIn("[[Ranger Bhato|", self.pages["NPCs"])
        for identity in ("journal-7", "journal-7-location", "journal-8", "journal-9"):
            entry = next(row for row in self.data["entries"] if row["id"] == identity)
            self.assertIn(f"[[Quests and journal#{self.shown[identity]}|", bhato)
            self.assertNotIn(literal(entry["summary"]), bhato)
            self.assertIn(literal(display_entry(entry, self.catalog)["summary"]), self.pages["Quests and journal"])
        self.assertIn("[[Armor workstation]]", bhato)
        armor = next(row for row in self.catalog["stations"] if row["id"] == "armor-workstation")
        self.assertIn(literal(armor["acquisition"]), self.pages["Armor workstation"])
        self.assertNotIn(literal(armor["acquisition"]), bhato)

    def test_workstations_are_output_catalogs_and_recipe_facts_have_one_owner(self):
        locations, owners = self.locations, self.owners
        recipes = [display_entry(row, self.catalog) for row in self.data["entries"] if row["kind"] == "recipe"]
        self.assertEqual(len(recipes), 111)
        self.assertEqual(len(recipe_groups(recipes)), 92)
        self.assertEqual(self.pages["Alchemy workstation"].count('<table class="wikitable">'), 1)
        self.assertEqual(len(transclusions(self.pages["Alchemy workstation"])), 15)
        self.assertIn("Ingredients", self.pages["Alchemy workstation"])
        self.assertIn("Base cost", self.pages["Alchemy workstation"])
        self.assertNotIn("Maybe unused", self.pages["Armor workstation"])
        self.assertNotIn("{|", self.pages["Crafting"])
        self.assertIn("[[Inventory crafting]]", self.pages["Crafting"])
        for station in self.catalog["stations"]:
            self.assertIn(f'[[{station["title"]}]]', self.pages["Crafting"])
            self.assertIn("== What you can craft ==", self.pages[station["title"]])
        for entry in recipes:
            owner = owners[entry["id"]]
            self.assertIn(f'id="{self.shown[entry["id"]]}"', self.pages[owner])
            for station in self.catalog["stations"]:
                if entry["details"]["station"] in station["methods"]:
                    self.assertIn(f'[[{station["title"]}]]', self.pages[owner])
        self.assertNotIn("item-53", locations)
        self.assertNotIn("item-131", locations)
        self.assertNotIn("item-125", locations)
        self.assertNotIn("Obtaining or finding", self.pages["Inventory crafting"])
        self.assertNotIn("Unknown", self.pages["Inventory crafting"])

    def test_matching_recipe_profile_cost_and_yield_share_recipe_cells(self):
        campfire = self.pages["Campfire"]
        self.assertNotIn("Base crafting cost", campfire)
        self.assertNotIn("Base recipe yield", campfire)
        self.assertIn('id="stats-base"', campfire)
        self.assertIn('id="recipe-Campfire"', campfire)
        self.assertIn("|ap=<nowiki>4</nowiki>", campfire)
        self.assertIn("{{Item|Campfire|quantity=1}}", campfire)
        for key, value, label in (
            ("craft-ap-cost", 5, "Base crafting cost"),
            ("craft-yield", 2, "Base recipe yield (items)"),
        ):
            details = copy.deepcopy(self.details)
            profile = next(row for row in details["profiles"] if row["id"] == "item-38-initializer")
            profile["values"][key] = value
            changed = build_pages(ROOT, self.data, self.catalog, details)["Campfire"]
            self.assertIn(literal(label) + "\n| " + known(value), changed)
            self.assertIn("|ap=<nowiki>4</nowiki>", changed)
            self.assertIn("{{Item|Campfire|quantity=1}}", changed)
        profile = next(row for row in self.details["profiles"] if row["id"] == "item-38-initializer")
        recipes = [row for row in self.data["entries"] if row["kind"] == "recipe"]
        for change in (
            lambda p: p.update(context="Different effective runtime values."),
            lambda p: p.update(confidence="observed"),
            lambda p: p["evidence"][0].update(section="Different_source_scope"),
        ):
            modified = copy.deepcopy(profile)
            change(modified)
            self.assertEqual(recipe_profile_values(modified, recipes), {})
        original = next(row for row in recipes if row["id"] == "recipe-personal-crafting-menu-38")
        for change, retained in (
            (lambda e: e["details"]["cost"].update(amount=5), "craft-ap-cost"),
            (lambda e: e["details"]["cost"].update(unit="different unit"), "craft-ap-cost"),
            (lambda e: e["details"].update(cost=None), "craft-ap-cost"),
            (lambda e: e["details"]["outputs"][0].update(quantity=2), "craft-yield"),
        ):
            variant = copy.deepcopy(original)
            change(variant)
            self.assertNotIn(retained, recipe_profile_values(profile, [original, variant]))

    def test_ingredient_links_are_unique_outputs_with_one_readable_recipe_anchor(self):
        used_in = self.pages["Beeswax"].split("== Used in ==\n", 1)[1].split("\n== ", 1)[0].split("mirklurk-nav")[0]
        links = re.findall(r"\[\[([^|]+)\|", used_in)
        self.assertEqual(set(links), {"Lesser Wound Salve#Recipes", "Minor Wound Salve#Recipes", "Wound Salve#Recipes"})
        self.assertEqual(len(links), 3)
        recipes = {self.shown[r["id"]]: r["id"] for r in self.data["entries"] if r["kind"] == "recipe"}
        self.assertEqual(len(recipes), 111)
        for anchor, identity in recipes.items():
            self.assertEqual(self.pages[self.owners[identity]].count(f'id="{anchor}"'), 1)
        self.assertFalse(any('id="entry-' in page for page in self.pages.values()))

    def test_initializer_weight_and_value_are_explicitly_not_final_stats(self):
        for title in ("Campfire", "Wooden Buckler"):
            self.assertIn("Base weight is before crafting adjustments", self.pages[title])
            self.assertIn("in full condition", self.pages[title])

    def test_global_prices_are_item_owned_selective_transclusions(self):
        prices = self.catalog["unit_prices"]
        raw_prices = json.loads((ROOT / "content" / "facts" / "catalog.json").read_text())["unit_prices"]
        resolved = {"item-32", "item-84", "item-138", "item-139", "item-140", "item-248"}
        # 42 prices plus 16 from 0.8.9.9.
        original_prices = [row for row in raw_prices["prices"][:42] if row["entity"] not in resolved]
        self.assertEqual(hashlib.sha256((json.dumps(original_prices, ensure_ascii=False, indent=2) + "\n").encode()).hexdigest(),
                         "cacc81734f11f214e0bf28c0115050d129fe497112d0e415ba70e8aff4e1dc4e")
        self.assertEqual(hashlib.sha256((json.dumps(raw_prices["prices"][42:], ensure_ascii=False, indent=2) + "\n").encode()).hexdigest(),
                         "9ddfcbadbdb691c3613c491439afa0d001cf3fa840b49d291708fde9527c6857")
        self.assertEqual(len(prices["prices"]), 84)
        self.assertEqual(len(prices["covered_offers"]), 90)
        self.assertEqual(prices["unresolved_offers"], [])
        self.assertEqual({row["entity"]: row["value"] for row in prices["prices"] if row["entity"] in resolved},
                         {identity: Decimal(value) for identity, value in {
                             "item-32": "0.6", "item-84": "0.3", "item-138": "1.5",
                             "item-139": "1", "item-140": "0.25", "item-248": "1",
                         }.items()})
        locations = self.locations
        known_prices = {row["entity"]: row for row in prices["prices"]}
        items = {row["details"]["item"] for row in self.data["entries"] if row["kind"] == "merchant"}
        self.assertEqual(len(items), 60)
        expected_default_owners = {locations[identity] for identity in known_prices} | {
            locations[row["entity"]] for row in self.catalog["currency"]["coins"]}
        self.assertEqual({title for title, page in self.pages.items() if "" in available_views(page)}, expected_default_owners)
        for identity in items:
            page = self.pages[locations[identity]]
            self.assertIn(selective_view(price_text(known_prices.get(identity), self.data["illustrations"]), "price", True), page)
            if identity in known_prices:
                # The summary's Value row owns the single price view; Buying only links to it.
                self.assertNotIn("Base value", page)
                self.assertEqual(page.count('|Value]]\n| <span id="price"></span><onlyinclude>'), 1)
                self.assertNotIn("|Value]]: ", page)
        for entry in self.data["entries"]:
            if entry["kind"] != "merchant":
                continue
            page = self.pages[locations[entry["details"]["merchant"]]]
            self.assertIn("{{:" + locations[entry["details"]["item"]] + "}}", page)
            self.assertEqual(available_views(page), {"offers", "location", "availability"})

    def test_unit_price_validation_rejects_wrong_currency_or_coverage(self):
        for change in (
            lambda c: c["unit_prices"].update(unit="unverified currency"),
            lambda c: c["unit_prices"]["prices"][0].update(value=True),
            lambda c: c["unit_prices"]["prices"][0].update(value=-1),
            lambda c: c["unit_prices"]["prices"][0].update(evidence=[]),
            lambda c: c["unit_prices"]["covered_offers"].pop(),
            lambda c: c["unit_prices"]["prices"].append(copy.deepcopy(c["unit_prices"]["prices"][0])),
        ):
            catalog = copy.deepcopy(self.catalog)
            change(catalog)
            with self.assertRaises(DataError):
                validate_catalog(catalog, self.data)

    def test_no_vendor_price_is_repeated_on_the_item_or_technical_page(self):
        data = research_data()
        offer = next(row for row in data["entries"] if row["kind"] == "merchant")
        offer["details"].update(price=19.25, quantity=7, currency="test currency")
        pages = build_pages(ROOT, data)
        self.assertIn(literal(19.25), pages["Synthetic merchant"])
        self.assertNotIn(literal(19.25), pages["Entity synthetic-item"])
        self.assertNotIn(literal(19.25), pages["Source provenance"])

    def test_station_images_and_operator_reports_have_valid_explicit_targets(self):
        stations = {row["id"]: row for row in self.catalog["stations"]}
        self.assertEqual(len(stations), 9)
        station_images = [row for row in self.data["illustrations"] if "station" in row]
        self.assertEqual(len(station_images), 4)
        self.assertEqual({row["station"] for row in station_images},
                         {"alchemy-workstation", "armor-workstation", "ancient-brewery"})
        self.assertNotIn("Maybe unused", self.pages["Armor workstation"])
        for image in station_images:
            page = self.pages[stations[image["station"]]["title"]]
            self.assertIn(f'[[{image["file_title"]}|{image["pixel_art"]["width"]}px|', page)
        raw = {"schema_version": 1, "illustrations": [copy.deepcopy(station_images[0])]}
        base = load_data(ROOT / "content" / "facts" / "game.json")
        raw["illustrations"][0]["variant"] = "unreviewed"
        with self.assertRaises(DataError):
            parse_illustrations(json.dumps(raw).encode(), base, self.catalog)
        self.assertIn("User-reported gameplay", self.audit)

    def test_currency_guide_transcludes_coin_owned_values_and_keeps_pricing_exceptions(self):
        guide = self.pages["Currency and trading"]
        self.assertEqual(guide.count("{{:"), 3)
        for coin in self.catalog["currency"]["coins"]:
            title = next(row["title"] for row in self.catalog["pages"] if row["entity"] == coin["entity"])
            page = self.pages[title]
            self.assertIn("{{:" + title + "}}", guide)
            self.assertEqual(page.count("<onlyinclude>"), 1)
            self.assertIn(known(coin["weight_grams"]) + " g", page)
            self.assertNotIn("Base weight", page)
            self.assertNotIn("Base value", page)
            self.assertNotIn("|Value]]\n", page)
            self.assertNotIn("initial-weight", guide)
            self.assertNotIn("Acquisition is not established", page)
            self.assertIn("[[Currency and trading#currency-coin-consolidation|", page)
        self.assertIn("replaces the durability factor", guide)
        self.assertIn("The two discounts do not multiply", guide)
        self.assertIn("25% floor", guide)
        self.assertIn("10% floor", guide)
        self.assertIn("rounding", guide)
        self.assertIn("Currency and trading", self.pages["Merchants"])
        self.assertEqual(self.data["game"]["build"], "1.0.5.0")
        self.assertIn("user report", self.audit)

    def test_currency_editorial_qualifications_stay_on_technical_page(self):
        guide = self.pages["Currency and trading"]
        self.assertNotRegex(guide, r"Describe descending|so do not promise|Use the coin pages as")
        self.assertIn("returns change in gold first, then silver, then copper", guide)
        self.assertIn("then rounded copper", guide)
        self.assertIn("Fractions smaller than one copper coin", guide)
        for rule in self.catalog["currency"]["rules"]:
            if rule["id"] in {"coin-consolidation", "coin-weight-units", "trade-standard-value"}:
                self.assertIn(literal(rule["qualification"]), self.audit)
                self.assertNotIn(literal(rule["qualification"]), guide)

    def test_coin_profile_and_unit_mismatch_are_rejected(self):
        catalog = copy.deepcopy(self.catalog)
        catalog["currency"]["coins"][0]["weight_grams"] = 26
        with self.assertRaises(DataError):
            build_pages(ROOT, self.data, catalog, self.details)
        catalog = copy.deepcopy(self.catalog)
        catalog["currency"]["coins"][0]["value_in_silver"] = 0.02
        with self.assertRaises(DataError):
            build_pages(ROOT, self.data, catalog, self.details)

    def test_editorial_evidence_and_shared_stock_scope_fail_closed(self):
        for change in (
            lambda c: c["entry_display"][0].pop("confidence"),
            lambda c: c["entry_display"][0].update(evidence=[]),
            lambda c: c["currency"]["standard_merchants"].append("being-34"),
            lambda c: c["currency"]["standard_merchants"].pop(),
            lambda c: c["currency"].pop("standard_merchants"),
        ):
            catalog = copy.deepcopy(self.catalog)
            change(catalog)
            with self.assertRaises(DataError):
                validate_catalog(catalog, self.data)
        data = copy.deepcopy(self.data)
        next(row for row in data["entries"] if row["kind"] == "merchant")["details"]["quantity"] = 1
        with self.assertRaises(DataError):
            validate_catalog(self.catalog, data)

    def test_merchant_profiles_reject_missing_owners_and_competing_conditions(self):
        for change in (
            lambda c: c["merchant_profiles"].pop(),
            lambda c: c["merchant_profiles"][0].update(entity="being-35"),
            lambda c: c["merchant_profiles"][0].update(spoiler="yes"),
            lambda c: c["merchant_profiles"][0].update(compare_with="being-8"),
            lambda c: c["merchant_profiles"][0].update(evidence=[]),
            lambda c: c["entry_display"].append({"entry": "merchant-8-item-140", "conditions": "Conflicting owner."}),
        ):
            catalog = copy.deepcopy(self.catalog)
            change(catalog)
            with self.assertRaises(DataError):
                validate_catalog(catalog, self.data)

    def test_taxonomy_is_complete_and_preserves_primary_and_cross_navigation(self):
        locations = self.locations
        kinds = {row["entity"]: row["kind"] for row in self.catalog["classifications"]}
        seen = set()
        for group in self.catalog["taxonomy"]["groups"]:
            for identity in group["members"]:
                self.assertNotIn(identity, seen)
                seen.add(identity)
                self.assertIn(f'[[Category:{group["title"]}]]', self.pages[locations[identity]])
                section = self.pages[group["index"]].split(f'== {group["title"]} ==\n', 1)[1].split("\n== ", 1)[0]
                self.assertIn("{{Item|" + locations[identity] + "}}" if identity.startswith("item-") and identity != "item-171"
                              else f'[[{locations[identity]}|', section)
                self.assertNotEqual(kinds.get(identity), "npc")
        for title in ("Sceetler", "Scaal"):
            self.assertIn("[[Category:Scaalmyr]]", self.pages[title])
        for title in ("Mirk Runner", "Mirk Mauler"):
            self.assertIn("[[Category:Rodents]]", self.pages[title])
        for title in ("Mudfin", "Razorfin"):
            self.assertIn("[[Category:Aquatic creatures]]", self.pages[title])
        self.assertIn("[[Category:Bugs]]", self.pages["Nightmare"])
        self.assertIn("[[Category:Cutting and chopping tools]]", self.pages["Steel Hand Axe"])
        self.assertIn("[[Category:Weapons]]", self.pages["Steel Hand Axe"])
        for change in (
            lambda c: c["taxonomy"]["groups"][0]["members"].pop(),
            lambda c: c["taxonomy"]["groups"][0]["members"].append("being-12"),
            lambda c: c["taxonomy"]["groups"][0]["members"].append("item-0"),
            lambda c: c["taxonomy"]["groups"][0].update(title="Category:Injected"),
        ):
            catalog = copy.deepcopy(self.catalog)
            change(catalog)
            with self.assertRaises(DataError):
                validate_catalog(catalog, self.data)

    def test_player_facing_skill_rewrites_keep_their_evidence_off_the_page(self):
        locations = self.locations
        skills = [row for row in self.data["entities"] if row["category"] == "skill"]
        self.assertEqual(len(skills), 25)
        for skill in skills:
            page = self.pages[locations[skill["id"]]]
            self.assertIn("== <nowiki>Effects</nowiki> ==", page)
            self.assertNotRegex(page, r"Paraphrase of|not independently verified|localized design|described effects|runtime implementation")
            self.assertIn("[[Category:Skills]]", page)
        self.assertIn("Skill description methodology", self.audit)

    def test_category_graph_links_and_transitive_membership_resolve(self):
        categories = category_definitions(self.data, self.catalog)
        locations = self.locations
        creatures = {row["entity"] for row in self.catalog["classifications"] if row["kind"] == "creature"}
        expected = {identity: set() for identity in locations}

        def ancestors(title):
            return {title}.union(*(ancestors(parent) for parent in categories[title]["parents"]))

        for title, row in categories.items():
            page = self.pages["Category:" + title]
            children = {name for name, child in categories.items() if title in child["parents"]}
            self.assertTrue(row["members"] or children)
            self.assertIn(row["index"], ancestors(title))
            for parent in row["parents"]:
                self.assertIn(f"[[Category:{parent}]]", page)
                self.assertIn(f"[[:Category:{parent}|", page)
                self.assertIn(f"[[:Category:{title}|", self.pages["Category:" + parent])
            for identity in row["members"]:
                expected[identity].update(ancestors(title))
                self.assertIn("{{Creature|" + locations[identity] + "}}" if identity in creatures
                              else "{{Item|" + locations[identity] + "}}" if identity.startswith("item-") and identity != "item-171"
                              else f"[[{locations[identity]}|", page)
        for row in self.catalog["pages"]:
            actual = set(re.findall(r"\[\[Category:([^\]|]+)", self.pages[row["title"]]))
            self.assertEqual(actual, expected[row["entity"]], row["title"])
        for title, page in self.pages.items():
            for target in re.findall(r"\[\[:?(Category:[^\]|]+)", page):
                self.assertIn(target.partition("#")[0], self.pages, (title, target))
        self.assertIn("[[:Category:Equipment by slot|", self.pages["Items"])
        self.assertIn("[[:Category:Skills|", self.pages["Skills"])
        document = build_xml(self.pages)
        from xml.etree import ElementTree
        root = ElementTree.fromstring(document)
        ns = {"w": "http://www.mediawiki.org/xml/export-0.11/"}
        for page in root.findall("w:page", ns):
            title = page.findtext("w:title", namespaces=ns)
            from wiki_display import page_namespace
            self.assertEqual(page.findtext("w:ns", namespaces=ns), str(page_namespace(title)))

    def test_category_graph_rejects_cycles_orphans_empty_leaves_and_collisions(self):
        def change_row(catalog, target, **values):
            next(row for row in catalog["taxonomy"]["tags"] if row["title"] == target).update(values)

        changes = (
            lambda c: change_row(c, "Equipment by slot", parents=["Main-hand equipment"]),
            lambda c: change_row(c, "Equipment by slot", parents=[]),
            lambda c: change_row(c, "Equipment by slot", parents=["Missing parent"]),
            lambda c: change_row(c, "Equipment by slot", parents=["Nature"]),
            lambda c: change_row(c, "Equipment by slot", parents=["Items", "Items"]),
            lambda c: change_row(c, "Equipment by slot", parents=["Category:Items"]),
            lambda c: change_row(c, "Equipment by slot", parents="Items"),
            lambda c: change_row(c, "Equipment by slot", title="Wanderer"),
            lambda c: change_row(c, "Equipment by slot", title="Skills"),
            lambda c: change_row(c, "Equipment by slot", summary=""),
            lambda c: change_row(c, "Helmet-slot equipment", members=[]),
            lambda c: change_row(c, "Helmet-slot equipment", confidence="unknown"),
            lambda c: change_row(c, "Helmet-slot equipment", index=[]),
            lambda c: change_row(c, "Helmet-slot equipment", evidence=[]),
            lambda c: c["taxonomy"]["skill_groups"].pop(),
            lambda c: c["taxonomy"]["skill_groups"][0].update(entity="item-0"),
            lambda c: c["taxonomy"]["skill_groups"][0].update(members=["skill-0-0"]),
            lambda c: c["taxonomy"]["tags"].append({
                "title": "Empty filler", "index": "Items", "members": [],
                "summary": "No articles.", "parents": ["Items"],
            }),
        )
        for change in changes:
            catalog = copy.deepcopy(self.catalog)
            change(catalog)
            with self.assertRaises(DataError):
                validate_catalog(catalog, self.data)
        catalog = copy.deepcopy(self.catalog)
        catalog["taxonomy"]["tags"].extend(
            {"title": f"Filler {number}", "index": "Items", "members": ["item-0"]}
            for number in range(129)
        )
        with self.assertRaisesRegex(DataError, "at most 128"):
            validate_catalog(catalog, self.data)

    def test_equipment_categories_match_native_slot_acceptance_not_dimensions(self):
        slots = {
            "Main-hand equipment": [2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 27, 28, 29, 30, 41, 44, 90, 93, 96, 105, 106, 157, 158, 159, 160, 161, 169, 179, 184, 185, 186, 187, 188, 189, 190, 191, 206, 212, *range(266, 275), 277, 288, 289, 290, 295, 296, 297],
            "Off-hand equipment": [0, 1, 41, 45, 46, 50, 58, 76, 96, 110, 111, 118, 174, 212, 219, 220, 279, 280, 282, 283, 306],
            "Helmet-slot equipment": [54, 116, 117, 119],
            "Hood-slot equipment": [42, 146, 204, 205, 264],
            "Shirt-slot equipment": [22, 23, 24, 293],
            "Outer torso equipment": [43, 55, 147, 194, 196, 197, 198, 281],
            "Belt-slot equipment": [13, 166, 167, 168, 265],
            "Cloak-slot equipment": [137, 145, 207, 208, 209],
            "Backpack-slot equipment": [12, 14, 26, 148],
            "Glove-slot equipment": [59, 164, 165, 199, 200],
            "Pants-slot equipment": [20, 21, 33, 294],
            "Leg-armor-slot equipment": [56, 192, 193, 195],
            "Sock-slot equipment": [16, 17, 18, 291, 292],
            "Footwear-slot equipment": [15, 57, 201, 202, 203],
        }
        categories = category_definitions(self.data, self.catalog)
        actual = {title: row for title, row in categories.items() if "Equipment by slot" in row["parents"]}
        self.assertEqual(set(actual), set(slots))
        for title, numbers in slots.items():
            self.assertEqual(set(actual[title]["members"]), {f"item-{number}" for number in numbers})
            self.assertTrue(actual[title]["evidence"])
        self.assertEqual(sum(len(row["members"]) for row in actual.values()), 133)
        self.assertEqual(len(set().union(*(set(row["members"]) for row in actual.values()))), 130)
        for title in ("Torch", "Improvised Torch", "Improvised Enduring Torch"):
            self.assertIn("[[Category:Main-hand equipment]]", self.pages[title])
            self.assertIn("[[Category:Off-hand equipment]]", self.pages[title])
            self.assertNotIn("[[Category:Weapons]]", self.pages[title])
        for identity in categories["Ammunition"]["members"]:
            page = self.pages[self.locations[identity]]
            self.assertIn("[[Category:Off-hand equipment]]", page)
            self.assertNotIn("[[Category:Weapons]]", page)
            self.assertNotIn("[[Category:Main-hand equipment]]", page)
        self.assertNotIn("[[Category:Equipment by slot]]", self.pages["Unarmed"])
        self.assertNotIn("[[Category:", self.pages["Unarmed"])
        self.assertNotIn("[[Category:Off-hand equipment]]", self.pages["Steel Greatsword"])
        self.assertIn("[[Category:Two-handed weapons]]", self.pages["Steel Greatsword"])
        self.assertIn("[[Category:Outer torso equipment]]", self.pages["Forager's Vest"])
        self.assertIn("[[Category:Clothes]]", self.pages["Forager's Vest"])
        self.assertIn("[[Category:Glove-slot equipment]]", self.pages["Iron Reinforced Gloves"])
        self.assertIn("[[Category:Armor]]", self.pages["Iron Reinforced Gloves"])
        self.assertNotIn("[[Category:Equipment by slot]]", self.pages["Jar of Fireflies"])

    def test_skill_categories_derive_the_five_localized_groups(self):
        categories = category_definitions(self.data, self.catalog)
        names = ("Wanderer", "Survivor", "Hunter", "Warrior", "Forager")
        for number, name in enumerate(names):
            self.assertEqual(set(categories[name]["members"]), {f"skill-{number}-{skill}" for skill in range(5)})
            self.assertEqual(categories[name]["parents"], ["Skills"])
            self.assertIn(f"[[:Category:{name}|", self.pages["Skills"])
            self.assertIn(f'id="skill-group-{name}"', self.pages["Skills"])
        for entity in self.data["entities"]:
            if entity["category"] == "skill":
                page = self.pages[self.locations[entity["id"]]]
                name = names[int(entity["group"].rsplit("-", 1)[1])]
                self.assertIn(f"[[Category:{name}]]", page)
                self.assertIn(f"[[:Category:{name}|", page)
        catalog = copy.deepcopy(self.catalog)
        catalog["taxonomy"]["skill_groups"][0]["summary"] = "</nowiki>[[Category:Injected]]"
        rendered = build_pages(ROOT, self.data, catalog, self.details)["Category:Wanderer"]
        self.assertIn("&lt;/nowiki&gt;", rendered)
        self.assertNotIn("</nowiki>[[Category:Injected]]", rendered)

    def test_consumables_materials_and_weapons_keep_evidenced_overlapping_roles(self):
        categories = category_definitions(self.data, self.catalog)
        expected = {
            "Steel Hand Axe": {"Weapons", "Axes", "Cutting and chopping tools", "Tools"},
            "Heavy Branch (Cypress)": {"Weapons", "Wood and bark", "Crafting materials", "Fire-making supplies"},
            "Honey": {"Food and drink", "Food ingredients", "Consumables", "Crafting materials"},
            "Riftvine Berries": {"Plant foods", "Food ingredients", "Consumables", "Crafting materials"},
            "Lamp Oil": {"Consumables", "Repair and refuelling supplies"},
            "Map Drawing Kit": {"Tools", "Consumables", "Mapping supplies"},
            "Summoning Stone": {"Consumables", "Summoning supplies"},
            "Large Scaalmyr Husk": {"Animal materials", "Crafting materials", "Armor", "Off-hand equipment"},
            "Glow Goo": {"Animal materials", "Crafting materials"},
            "Flask of Fire": {"Weapons", "Consumables", "Thrown flasks"},
        }
        for title, required in expected.items():
            actual = set(re.findall(r"\[\[Category:([^\]|]+)", self.pages[title]))
            self.assertTrue(required <= actual, (title, required - actual))
        for title in ("Lamp Oil", "Wayfarer's Vigor", "Glow Goo", "Mold", "Water Lily"):
            self.assertNotIn("[[Category:Food and drink]]", self.pages[title])
        for title in ("Rock", "Summoning Stone", "Map Drawing Kit", "Iron Arrow"):
            self.assertNotIn("[[Category:Weapons]]", self.pages[title])
        recipes = [entry for entry in self.data["entries"] if entry["kind"] == "recipe"]
        inputs = {row["item"] for entry in recipes for row in entry["details"]["inputs"]}
        food = set(categories["Food and drink"]["members"])
        self.assertEqual(set(categories["Food ingredients"]["members"]), food & inputs)
        for parent in ("Consumables", "Crafting materials"):
            children = [row for row in categories.values() if parent in row["parents"]]
            self.assertTrue(set(categories[parent]["members"]) <= set().union(*(set(row["members"]) for row in children)))
        self.assertIn("Fiber, twine and fabrics", self.pages["Category:Fibers and fabrics"])
        self.assertEqual(len(recipes), 111)
        self.assertEqual(sum(entry["kind"] == "merchant" for entry in self.data["entries"]), 90)
        self.assertEqual(len(self.catalog["unit_prices"]["prices"]), 84)

    def test_prices_use_exact_minimum_coin_count_and_approved_icons(self):
        cases = ((20, "{{Coins|2000}}"), (Decimal("3.57"), "{{Coins|357}}"),
                 (Decimal("12.34"), "{{Coins|1234}}"),
                 (Decimal("0.01"), "{{Coins|1}}"), (0, "{{Coins|0}}"))
        for value, expected in cases:
            self.assertEqual(price_text({"value": value}, []), expected)
        rendered = self.pages["Module:Display assets"]
        for number, name in ((74, "Gold"), (73, "Silver"), (72, "Copper")):
            image = next(row for row in self.data["illustrations"] if row.get("entity") == f"item-{number}")
            self.assertIn(f'[[{image["file_title"]}|{image["pixel_art"]["width"]}px|link=|alt=<nowiki>{name} coin</nowiki>', rendered)
        for value in (Decimal("0.001"), Decimal("1.23000000000000000000000000000000001")):
            with self.assertRaises(DataError):
                price_text({"value": value}, [])
        raw = (ROOT / "content" / "facts" / "catalog.json").read_bytes().replace(
            b'"value": 0.25,', b'"value": 0.25000000000000000000000000000000001,', 1)
        exact = parse_catalog(raw, self.data)
        self.assertTrue(any(row["value"] == Decimal("0.25000000000000000000000000000000001")
                            for row in exact["unit_prices"]["prices"]))
        field_kit = self.pages["Survivor's Field Kit"]
        self.assertIn(selective_view(price_text({"value": 20}, self.data["illustrations"]), "price", True), field_kit)
        self.assertIn("{{:Survivor's Field Kit}}", self.pages["Gurb-Gurb"])
        self.assertIn("[[Alchemy workstation|Alternative crafting method]]", field_kit)
        self.assertIn("requires an active fire", field_kit)
        self.assertIn("[[Survivor's Field Kit|Alternative crafting method]]", self.pages["Alchemy workstation"])

    def test_health_and_attack_grids_preserve_shape_orientation_and_cell_meaning(self):
        grids = self.details["grids"]
        self.assertEqual(len(grids), 154)
        self.assertEqual(sum(g["kind"] == "health" for g in grids), 46)
        nightmare = next(g for g in grids if g["id"] == "being-28-health")
        self.assertEqual((len(nightmare["rows"]), len(nightmare["rows"][0])), (7, 3))
        self.assertEqual({(y, x) for y, row in enumerate(nightmare["rows"]) for x, cell in enumerate(row) if cell is None},
                         {(y, 2 if y % 2 == 0 else 0) for y in range(7)})
        self.assertEqual(sum(c["health"] for r in nightmare["rows"] for c in r if c), 14)
        page = self.pages["Nightmare"]
        self.assertIn("{{Health grid|1,1,0;0,1,1;1,1,0;0,1,1;1,1,0;0,1,1;1,1,0}}", page)
        thorns = next(g for g in grids if g["id"] == "item-206-melee")
        self.assertEqual(thorns["rows"], [[{"min": 1, "max": 4}, {"min": 1, "max": 4}]] * 4)
        attack = self.pages["Thorns of Wackah"]
        self.assertIn("{{Attack grid|1-4,1-4;1-4,1-4;1-4,1-4;1-4,1-4|label=Attack pattern}}", attack)
        self.assertIn("not maximum actual damage", self.pages["Module:Display"])
        self.assertNotIn("Potential melee damage", attack)
        self.assertNotIn("== Melee", self.pages["Shortbow (Willow)"])
        self.assertIn("{{Attack grid|0-1", self.pages["Unarmed"])
        self.assertIn("{{Health grid|0,1,0;1,4,1;0,1,0}}", self.pages["Sceetler"])
        self.assertNotIn("<nowiki>Armor</nowiki> ||", self.pages["Sceetler"])
        for title in ("Giant Slug", "Swamp Troll", "Mirk Mauler", "Scaal", "Wilda", "Survivor"):
            self.assertNotIn("<nowiki>Armor</nowiki> ||", self.pages[title])
        self.assertIn('id="base-armor"', self.pages["Giant Slug"])
        for g in grids:
            self.assertIn(f'id="{fragment("grid", g["id"])}"', self.pages[self.locations[g["entity"]]])
            if g["kind"] == "health":
                self.assertTrue(all(c is None or c["health"] == 1 for r in g["rows"] for c in r))

    def test_grid_schema_rejects_invented_health_holes_ranges_and_totals(self):
        for change in (
            lambda g: g["rows"].append([]),
            lambda g: g["rows"][0][0].update(health=2),
            lambda g: g["rows"][0][0].update(armor=4),
            lambda g: g["rows"][0][0].update(health=0),
            lambda g: g.update(rows=[]),
            lambda g: g.update(rows=[[None]]),
            lambda g: g.update(evidence=[]),
        ):
            details = copy.deepcopy(self.details)
            change(details["grids"][0])
            with self.assertRaises(DataError):
                validate_details(details, self.data)
        for cell in ({"min": 4, "max": 1}, {"min": 0, "max": 0}, {"min": False, "max": 1}, {"min": 1, "max": 999}):
            details = copy.deepcopy(self.details)
            next(g for g in details["grids"] if g["id"] == "item-206-melee")["rows"][0][0] = cell
            with self.assertRaises(DataError):
                validate_details(details, self.data)

    def test_semantic_units_are_explicit_without_changing_raw_values(self):
        for key, value, expected in (
            ("insulation", 0.5, "<nowiki>50</nowiki>%"),
            ("waterproof", 0.95, "<nowiki>95</nowiki>%"),
            ("tinder-bonus", -0.2, "<nowiki>-20</nowiki>%"),
            ("satiation-gain", 0.03, "<nowiki>3</nowiki>%"),
            ("initial-weight", 0.025, "<nowiki>25</nowiki> g"),
            ("initial-weight", 1.5, "<nowiki>1.5</nowiki> kg"),
            ("melee-ap-cost", 6, "<nowiki>6</nowiki> [[Action points|AP]]"),
            ("durability-max", 50, "<nowiki>50</nowiki>"),
            ("item-armor", 3.5, "<nowiki>3.5</nowiki>"),
        ):
            self.assertEqual(profile_value(key, value, {}, {}), expected)
        for title, page in self.pages.items():
            if title.startswith("Category:") or title in {"Source provenance", "Research policy", "Evidence and spoilers"}:
                continue
            self.assertNotRegex(page, r"\((?:internal [^)]*|0-1 fraction|fraction|unitless|durability units)\)")
        self.assertIn("final weight may differ", self.pages["Twine"])

    def test_character_state_and_damage_reverse_links_have_canonical_owners(self):
        self.assertIn("[[Dead Unwanted#State_history|", self.pages["Viend"])
        for title in ("Dead Unwanted", "Viend", "Magus Clay", "Clay's Strange Potion"):
            self.assertIn(f"[[Quests and journal#{self.shown['journal-11']}|", self.pages[title])
            self.assertNotIn("Return to the abandoned campsite with the potion", self.pages[title])
        self.assertIn("Return to the abandoned campsite with Clay's Strange Potion", self.pages["Quests and journal"])
        for title in ("Thorns of Wackah", "Serpent Fang", "Nightmare", "Viper"):
            self.assertIn("{{" + ("Creature" if title in {"Nightmare", "Viper"} else "Item") + "|" + title + "}}", self.pages["Poison"])
        self.assertIn("[[Poison|", self.pages["Thorns of Wackah"])
        self.assertIn('id="damage-type-Poison"', self.pages["Damage types"])

    def test_combat_guides_distinguish_initial_hits_spread_and_remedies(self):
        poison = self.pages["Poison"]
        self.assertIn("Spreading poison can reach beneath armor", poison)
        self.assertIn("removes one armor layer instead of poisoning", poison)
        self.assertIn("without restoring lost hit points", poison)
        sharp = self.pages["Sharp"]
        self.assertIn("without causing bleeding on that cell", sharp)
        self.assertIn("At rank 10, Blade Master", sharp)
        fire = self.pages["Fire"]
        self.assertIn("Wound salves and ordinary resting cannot restore burned cells", fire)
        self.assertIn("Fire Bond from rank 5 and Staff of The Fire Eater can treat them", fire)
        self.assertIn("turns a burn into an ordinary wound", fire)
        self.assertIn("does not restore HP immediately", fire)
        self.assertIn("Multi-point hits can make several checks", self.pages["Piercing"])
        self.assertIn("Each positive-damage attack cell", self.pages["Force"])
        for title, guide in (("Bandage", "Sharp"), ("Minor Antidote", "Poison"), ("Simple Burn Remedy", "Fire")):
            self.assertIn(f"[[{guide}]]", self.pages[title])
        self.assertIn("normally has 8 AP per turn", self.pages["Action points"])
        self.assertIn("minus any cost carried over", self.pages["Action points"])
        self.assertIn("0.4 AP per square", self.pages["Action points"])
        self.assertIn("<nowiki>Equip cost</nowiki>\n| <nowiki>3.2</nowiki> [[Action points|AP]]", self.pages["Thorns of Wackah"])
        self.assertIn("<nowiki>7.2</nowiki> [[Action points|AP]]", self.pages["Thorns of Wackah"])
        locations = self.locations
        self.assertEqual(len(self.catalog["damage_sources"]), 7)
        for source in self.catalog["damage_sources"]:
            item, damage = locations[source["entity"]], locations[source["damage_type"]]
            self.assertIn("{{Item|" + item + "}}", self.pages[damage])
            self.assertIn(f"[[{damage}|", self.pages[item])
            self.assertIn(literal(source["summary"]), self.pages[item])
            self.assertNotIn(literal(source["summary"]), self.pages[damage])
            self.assertIn(source["delivery"].capitalize(), self.pages[damage])
        for title in ("Gurb's Flask of Vileness", "Flask of Fire"):
            self.assertIn("bypasses armor", self.pages[title])
        for value, expected in ((0, "0"), (0.1, "0-1"), (1.2, "1-2"), (2.3, "2-3")):
            text = profile_value("extra-damage", value, {}, {})
            self.assertEqual(re.sub(r"</?nowiki>", "", text), expected)
        self.assertIn("Roll its bonus range separately for each occupied attack cell", self.pages["Health and armor"])
        for change in (
            lambda c: c["guides"][0].update(title="Unreviewed guide"),
            lambda c: c["guides"][0].update(paragraphs=[]),
            lambda c: c["guides"][0].update(evidence=[]),
            lambda c: c["guides"][0].update(related_entities=["missing"]),
            lambda c: c["damage_sources"][0].update(damage_type="item-45"),
            lambda c: c["damage_sources"][0].update(delivery="melee"),
            lambda c: c["damage_sources"][0].update(evidence=[]),
        ):
            catalog = copy.deepcopy(self.catalog)
            change(catalog)
            with self.assertRaises(DataError):
                validate_catalog(catalog, self.data)


def synthetic_details():
    data = synthetic_data()
    return {
        "schema_version": 1,
        "properties": [{"id": "synthetic-value", "label": "Synthetic value", "unit": None,
                        "description": "Synthetic test quantity, not game data."}],
        "profiles": [{
            "id": "synthetic-profile", "entity": "synthetic-item", "context": "Synthetic literal initializer.",
            "confidence": "inferred", "evidence": data["entities"][0]["evidence"],
            "values": {"synthetic-value": 0},
        }],
    }


class ProfileTests(unittest.TestCase):
    def test_transclusion_smoke_waits_for_jobs_but_never_masks_leaks_or_timeout(self):
        outputs = iter(("old price", "new price"))
        calls = []
        def run(*args, **kwargs):
            calls.append((args, kwargs))
            return b"0"
        api = lambda args: {"parse": {"text": {"*": next(outputs)}}}
        with patch("smoke_deploy.time.sleep"):
            self.assertEqual(refreshed_transclusion(run, api, "Merchant", "new price", "owner-anchor"), "new price")
        self.assertEqual(len(calls), 4)
        self.assertEqual(sum("runJobs" in args for args, _ in calls), 2)
        self.assertTrue(all(0 < kwargs["timeout"] <= 90 for _, kwargs in calls))
        for response in ("old price", "new price owner-anchor"):
            calls.clear()
            api = lambda args: {"parse": {"text": {"*": response}}}
            with patch("smoke_deploy.time.sleep"), self.assertRaises(RuntimeError):
                refreshed_transclusion(run, api, "Merchant", "new price", "owner-anchor")
            self.assertEqual(sum("runJobs" in args for args, _ in calls), 1 if "owner-anchor" in response else 10)

    def test_damage_class_ids_link_to_the_canonical_damage_page(self):
        data = synthetic_data()
        entity = copy.deepcopy(data["entities"][0])
        entity.update(id="damage-class-14", name="Synthetic damage class", category="damage_class")
        data["entities"].append(entity)
        details = synthetic_details()
        details["properties"][0]["id"] = "damage-class-id"
        details["profiles"][0]["values"] = {"damage-class-id": 14}
        page = build_pages(ROOT, data, details=details)["Entity synthetic-item"]
        self.assertIn("[[Synthetic damage class|", page)

    def test_numeric_boolean_and_unknown_values_are_distinct(self):
        for value in (0, -1, 2.5, True, False, None):
            details = synthetic_details()
            details["profiles"][0]["values"]["synthetic-value"] = value
            pages = build_pages(ROOT, synthetic_data(), details=details)
            self.assertIn(known(value), pages["Entity synthetic-item"])
            self.assertNotIn("Stats: Unknown.", pages["Entity synthetic-item"])

    def test_profile_schema_rejects_unbounded_strings_missing_sources_and_duplicates(self):
        changes = [
            lambda d: d["profiles"][0]["values"].update(**{"synthetic-value": "copied source text"}),
            lambda d: d["profiles"][0]["values"].update(**{"synthetic-value": float("inf")}),
            lambda d: d["profiles"][0]["values"].update(**{"synthetic-value": float("nan")}),
            lambda d: d["profiles"][0]["values"].update(**{"synthetic-value": 10**16}),
            lambda d: d["profiles"][0]["values"].update(unknown=4),
            lambda d: d["profiles"][0].update(evidence=[]),
            lambda d: d["profiles"][0].update(entity="not-present"),
            lambda d: d["profiles"].append(copy.deepcopy(d["profiles"][0])),
            lambda d: d["properties"].append(copy.deepcopy(d["properties"][0])),
        ]
        for change in changes:
            details = synthetic_details()
            change(details)
            with self.assertRaises(DataError):
                validate_details(details, synthetic_data())
        raw = json.dumps(empty_details()).encode()
        self.assertEqual(parse_details(raw + b" " * (MAX_DETAILS_BYTES - len(raw)), synthetic_data()), empty_details())
        with self.assertRaises(DataError):
            parse_details(raw + b" " * (MAX_DETAILS_BYTES + 1 - len(raw)), synthetic_data())

    def test_profile_text_is_literal(self):
        details = synthetic_details()
        details["profiles"][0]["context"] = "</nowiki>[[Injected]]<script>"
        pages = build_pages(ROOT, synthetic_data(), details=details)
        self.assertIn("&lt;/nowiki&gt;", audit_report(synthetic_data(), details=details))
        self.assertNotIn("<script>", pages["Source provenance"])

    def test_external_image_metadata_supports_nature_and_skills_without_bytes(self):
        for category in ("item", "being", "nature", "skill"):
            data = illustration_data(approved=True)
            image = data.pop("illustrations")[0]
            data["entities"][0]["category"] = category
            if category == "skill":
                group = copy.deepcopy(data["entities"][0])
                group.update(id="synthetic-group", category="skill_group")
                data["entities"][0]["group"] = group["id"]
                data["entities"].append(group)
            images = parse_illustrations(json.dumps({"schema_version": 1, "illustrations": [image]}).encode(), data)
            data["illustrations"] = images
            page = build_pages(ROOT, data)["Entity synthetic-item"]
            self.assertEqual(page.count("[[File:Synthetic.png|"), 1)
            self.assertIn("Synthetic test creator", audit_report(data))
        # Release pin, game build blanked.
        self.assertEqual(
            hashlib.sha256((ROOT / "content" / "facts" / "game.json").read_bytes().replace(
                b'"build": "1.0.5.0"', b'"build": null', 1,
            )).hexdigest(),
            "35ae393b91de863caa57a2463550246017d9aa6748c51a8375fe412bd2cd5e8a",
        )


    def test_patch_0953_consumption_fire_rest_and_light_boundaries(self):
        data, catalog, details = load_publication_inputs(ROOT)
        pages = build_pages(ROOT, data, catalog, details)
        effects = {row["entity"]: row for row in catalog["item_effects"]}
        self.assertIn("3 percentage points of focus", pages["Wakebug"])
        self.assertIn("capped at full focus", pages["Wakebug"])
        self.assertNotIn("item-244", effects)
        self.assertEqual(effects["item-243"]["paragraphs"],
                         ["Eating Bursthopper restores 15 percentage points of stamina."])
        for title in ("Foods", "Focus"):
            self.assertIn("Wakebug", pages[title])
            self.assertIn("Grilled Wakebug", pages[title])
        self.assertIn("either both spark components or a positive contribution", pages["Fire"])
        self.assertIn("requires tinder", pages["Fire"])
        self.assertIn("chance, which must remain positive", pages["Fire"])
        self.assertIn("24 world pixels", pages["Fire"])
        self.assertIn("both the action and rest delays", pages["Resting"])
        self.assertIn("without overshooting", pages["Focus"])
        self.assertIn("2 percentage points of focus", pages["Resting"])
        self.assertIn("2.5 focus and 32 stamina", pages["Resting"])
        self.assertIn("both spark components", pages["Version 0.9.5.3"])
        self.assertIn("Normal equip AP checks", pages["Controls"])
        for title in ("Torch", "Improvised Torch", "Improvised Enduring Torch"):
            self.assertIn("Ordinary turns still burn fuel", pages[title])
            self.assertIn("placed lights still catch up", pages[title])
        self.assertNotIn("Huge Spider", pages)
        self.assertEqual(len(data["entities"]), 396)
        self.assertEqual(len(data["illustrations"]), 435)
        sources = {row["id"]: row for row in data["sources"]}
        self.assertEqual(sources["game-data-0953"]["sha256"],
                         "33291c42ac7ebc8dff9f328538fb5b436f04c5918585342b94acc9d7b7f26681")
        for prefix in ("items-en", "beings-en", "ui-en", "nature-en"):
            self.assertNotIn(prefix + "-0953", sources)
        self.assertEqual(sources["game-data-0950"]["build"], "0.9.5.0")
        self.assertIn("6 November 2026", pages["Version 0.9.5.3"])
        self.assertIn("See [[Versions]] for the current release", pages["Version 0.9.5.3"])
        self.assertIn("See [[Versions]] for the current release", pages["Version 0.9.5.0"])

    def test_patch_0956_localization_provenance_does_not_overclaim(self):
        data, catalog, details = load_publication_inputs(ROOT)
        pages = build_pages(ROOT, data, catalog, details)
        page = pages["Version 0.9.5.6"]
        for text in ("announcement does not name 0.9.5.6", "not proof of the binary's exact release time",
                     "packaged translations", "no Chinese Nature file", "not proof that four live Steam achievements",
                     "retained unchanged rather than regenerated"):
            self.assertIn(text, page)
        sources = {row["id"]: row for row in data["sources"]}
        chinese = [row for row in sources.values()
                   if row["path"].startswith("Languages\\Chinese\\") and row["build"] == "0.9.5.6"]
        self.assertEqual({row["path"].rsplit("\\", 1)[1] for row in chinese},
                         {"Items.ini", "Bestiary.ini", "Keys.ini", "UI.ini"})
        for prefix in ("items-en", "beings-en", "keys-en", "ui-en", "nature-en"):
            self.assertNotIn(prefix + "-0956", sources)
        self.assertIn("unchanged between 0.9.5.5 and 0.9.5.6", pages["World generation"])

    def test_patch_0965_spider_access_poison_and_recipe_boundaries(self):
        data, catalog, details = load_publication_inputs(ROOT)
        pages = build_pages(ROOT, data, catalog, details)
        names = {row["id"]: row["name"] for row in data["entities"]}
        self.assertEqual(names["being-45"], "Mirk Lurker")
        for title in ("Mirk Lurker", "Deathlob", "Spider Meat", "Spider Silk"):
            self.assertNotIn("access is unconfirmed", pages[title])
        self.assertIn("normal access", pages["Version 0.9.6.5"])
        self.assertIn("not per strike", pages["Mirk Lurker"])
        self.assertIn("not per strike", pages["Deathlob"])
        self.assertIn("A burning Campfire now offers this recipe", pages["Grilled Spider Meat"])
        self.assertIn("0.18 kg", pages["Grilled Spider Meat"])
        self.assertNotIn("{{Recipe row|Grilled Spider Meat", pages["Campfire"])
        for title in ("Spider Meat", "Grilled Spider Meat", "Spider Silk"):
            self.assertIn('<span id="price">', pages[title])
            self.assertNotIn("=== Buying ===", pages[title])
            self.assertNotIn("Merchants sell it", pages[title])
        self.assertIn("check's body is empty", pages["Version 0.9.6.5"])
        self.assertIn("including the player", pages["Version 0.9.6.5"])
        self.assertNotIn("normal world access is unconfirmed", pages["Webbed treasure"])
        self.assertIn("7 to 44 silver", pages["Random treasure"])
        images = {row.get("entity"): row for row in data["illustrations"] if "role" not in row}
        for identity in ("item-224", "item-195", "item-58", "item-260"):
            self.assertIn("(0.9.6.5, cropped)", images[identity]["file_title"])
            self.assertIn("(0.9.6.5)", images[identity]["cropped_from"]["file_title"])
        self.assertEqual(images["being-45"]["file_title"], "File:Mirk Lurker sprite (cropped).png")
        pools = {row["id"]: set(row["eligible_item_ids"]) for row in catalog["acquisition"]["pools"]}
        self.assertTrue({"item-285", "item-286"} <= pools["unwanted-remains"])
        self.assertIn("item-286", pools["survivor-remains"])
        for identity, members in pools.items():
            self.assertNotIn("item-284", members, identity)
            if identity not in {"unwanted-remains", "survivor-remains"}:
                self.assertFalse({"item-285", "item-286"} & members, identity)

    def test_patch_0965_combat_grid_changes_are_exact(self):
        _, _, details = load_publication_inputs(ROOT)
        profiles = {row["id"]: row["values"] for row in details["profiles"]}
        grids = {row["id"]: row["rows"] for row in details["grids"]}
        geomancer = profiles["being-16-initializer"]
        self.assertEqual([geomancer[key] for key in
                          ("base-xp", "being-armor", "awareness-distance", "ranged-distance")],
                         [200, 20, 10, 10])
        self.assertEqual(grids["being-16-ranged"][1][1], {"min": 1, "max": 2})
        for identity, health, armor in (("being-16", 20, 20), ("being-45", 12, 0), ("being-46", 25, 6)):
            cells = [cell for row in grids[identity + "-health"] for cell in row if cell]
            self.assertEqual((sum(cell["health"] for cell in cells), sum(cell["armor"] for cell in cells)),
                             (health, armor))
        self.assertEqual(profiles["being-45-attack-pattern-totals"],
                         {"melee-pattern-min": 2, "melee-pattern-max": 6})
        self.assertEqual(profiles["being-46-attack-pattern-totals"],
                         {"melee-pattern-min": 6, "melee-pattern-max": 6})

    def test_patch_0965_language_lifecycle_and_cumulative_attribution(self):
        data, catalog, details = load_publication_inputs(ROOT)
        pages = build_pages(ROOT, data, catalog, details)
        current = pages["Version 0.9.6.5"]
        self.assertIn("Changes observed by 0.9.6.5", current)
        self.assertIn("English startup now regenerates all five", current)
        self.assertIn("English Nature's contents remain unchanged", current)
        self.assertIn("only inserts a missing Borderless", current)
        self.assertIn("not proof of the binary's exact release time", pages["Version 0.9.5.6"])
        sources = [row for row in data["sources"]
                   if row["path"].startswith("Languages\\Chinese\\")]
        self.assertIn("Nature.ini", {row["path"].rsplit("\\", 1)[1] for row in sources})
        self.assertIn("2560", pages["Controls"])
        self.assertIn("Borderless", pages["Controls"])
        self.assertIn("24 world pixels", pages["Fire"])
        self.assertIn("walking", pages["Resting"])

    def test_announced_096_releases_have_separate_histories_without_guessed_introductions(self):
        pages = build_pages(ROOT, *load_publication_inputs(ROOT))
        expected = {
            "0": ("16 November 2026", "Spanish", "Scaalmyr Geomancer", "1849458702688760"),
            "1": ("17 November 2026", "Item Used", "mouse wheel", "1849458702692481"),
            "2": ("18 November 2026", "Portuguese (Brazil)", "Return to Game", "1849827110422859"),
            "5": ("19 November 2026", "Borderless", "2560 x 1440", "1849827110427476"),
        }
        for suffix, fragments in expected.items():
            title = "Version 0.9.6." + suffix
            with self.subTest(title=title):
                for fragment in fragments:
                    self.assertIn(fragment, pages[title])
                self.assertIn("[[Versions]] | [[Game mechanics]] | [[Main Page]]", pages[title])
                self.assertIn("[[" + title + "|" + title.removeprefix("Version ") + "]]", pages["Versions"])
        self.assertIn("no separate 0.9.6.1 binary comparison", pages["Version 0.9.6.1"])
        self.assertIn("names 0.9.6.2 in its body", pages["Version 0.9.6.2"])
        self.assertIn("No intermediate binary was individually compared", pages["Version 0.9.6.5"])
        self.assertNotIn("Portuguese (Brazil)", pages["Version 0.9.6.0"])
        self.assertNotIn("Return to Game", pages["Version 0.9.6.5"])
        history = next(line for line in pages["Scaalmyr Geomancer"].splitlines()
                       if line.startswith("Version history: "))
        self.assertIn("[[Version 0.9.6.0|", history)
        self.assertNotIn("[[Version 0.9.6.5|", history)
        for title in ("Mirk Lurker", "Deathlob", "Spider Meat", "Spider Silk",
                      "Grilled Spider Meat", "Steel Shield", "Grilled Bat Meat"):
            self.assertNotIn("New in [[Version 0.9.6.", pages[title])
            history = next((line for line in pages[title].splitlines()
                            if line.startswith("Version history: ")), "")
            self.assertNotIn("[[Version 0.9.6.", history)
        self.assertIn("check's body is empty", pages["Version 0.9.6.5"])
        self.assertIn("Crafting access is unconfirmed", pages["Version 0.9.6.5"])

    def test_patch_0955_combat_crawl_and_fire_guards_reach_readers(self):
        data, catalog, details = load_publication_inputs(ROOT)
        pages = build_pages(ROOT, data, catalog, details)
        for title in ("Sharp", "Poison"):
            self.assertIn("every row of rectangular combat grids", pages[title])
            self.assertIn("armor and immunity rules still apply", pages[title])
        self.assertIn("attacking creature's own attack pattern", pages["Combat basics"])
        self.assertIn("existing chance and position checks remain", pages["Combat basics"])
        death = pages["Death"]
        for text in ("no HP left after", "distinct burnt cells", "separately rolls",
                     "not itself an HP grant", "do not run if you still have HP"):
            self.assertIn(text, death)
        self.assertNotIn("but not burnt cells", death)
        self.assertIn("unless both spark components are present", pages["Fire"])
        self.assertIn("when both spark components are present", pages["Fire Bond"])
        self.assertIn("positive contribution from an existing flame", pages["Fire"])

    def test_patch_0955_generation_placement_and_wetness_boundaries(self):
        data, catalog, details = load_publication_inputs(ROOT)
        pages = build_pages(ROOT, data, catalog, details)
        placement = pages["Placing objects"]
        for text in ("56 world pixels instead of 40", "one 16-pixel tile",
                     "Seed placement keeps its separate range", "anchor still cannot overlap"):
            self.assertIn(text, placement)
        world = pages["World generation"]
        for text in ("first and second depths", "third depth is not part",
                     "not automatically repaired", "164", "90% exclusion roll"):
            self.assertIn(text, world)
        self.assertNotIn("algorithms remain unchanged through", world)
        planting = pages["Planting"]
        self.assertIn("player placement skips this particular exclusion", planting)
        self.assertIn("Other planting restrictions remain", planting)
        self.assertNotIn("about six tiles", planting)
        weather = pages["Weather"]
        for text in ("in both directions", "one minus half", "0.6 multiplier, not rain immunity",
                     "before the usual clothing filters", "does not halve every source"):
            self.assertIn(text, weather)
        self.assertIn("does not guarantee that you become drier", pages["Resting"])
        self.assertIn("three gives you one and leaves two", pages["Controls"])
        self.assertIn("single item is still picked up whole", pages["Controls"])

    def test_patch_0950_entities_grids_loot_and_art_are_exact(self):
        self.data, self.catalog, self.details = load_publication_inputs(ROOT)
        self.pages = build_pages(ROOT, self.data, self.catalog, self.details)
        entities = {row["id"]: row for row in self.data["entities"]}
        profiles = {}
        for row in self.details["profiles"]:
            profiles.setdefault(row["entity"], {}).update(row["values"])
        self.assertEqual({identity: entities[identity]["name"] for identity in
                          ("item-278", "item-279", "being-42", "being-43")}, {
            "item-278": "Snail Shell Shard", "item-279": "Intact Snail Shell",
            "being-42": "Toadkin Shaman", "being-43": "Giant Snail"})
        self.assertTrue({f"item-{number}" for number in range(280, 284)} <= entities.keys())
        self.assertEqual(profiles["item-278"], {
            "initial-weight": 0.12, "initial-price": 0.07,
            "stack-limit": 5, "durability-max": 1})
        self.assertEqual(profiles["item-279"], {
            "initial-weight": 0.5, "initial-price": 1.5,
            "stack-limit": 1, "durability-max": 16, "item-armor": 1.6,
            "block-chance": 0.09, "equip-ap-cost": 1.6})
        self.assertEqual(profiles["being-21"]["block-chance"], 0.1)
        for identity, cells, armor, damage in (
                ("being-42", 13, {0: 8, 2: 5}, (4, 8)),
                ("being-43", 5, {0: 1, 1: 4}, (0, 1))):
            grids = {row["kind"]: row for row in self.details["grids"] if row["entity"] == identity}
            occupied = [cell for row in grids["health"]["rows"] for cell in row if cell]
            self.assertEqual(len(occupied), cells)
            self.assertEqual({level: sum(cell["armor"] == level for cell in occupied) for level in armor}, armor)
            self.assertEqual((profiles[identity]["melee-pattern-min"], profiles[identity]["melee-pattern-max"]), damage)
        snail = next(row for row in self.details["grids"] if row["entity"] == "being-43" and row["kind"] == "health")
        self.assertIsNone(snail["rows"][0][0])
        self.assertEqual(snail["rows"][1][0], {"health": 1, "armor": 0})
        pools = {row["id"]: row for row in self.catalog["acquisition"]["pools"]}
        self.assertEqual(set(pools["shaman-remains"]["eligible_item_ids"]),
                         {"item-32", "item-72", "item-73", "item-84", "item-140", "item-141"})
        self.assertEqual(pools["shaman-remains"]["owner_source"], "random-treasure")
        sources = {row["id"]: row for row in self.catalog["acquisition"]["sources"]}
        self.assertEqual(sources["shaman-remains"]["pool_refs"][0]["pool"], "shaman-remains")
        locations = page_locations(self.data, self.catalog)
        for identity in pools["shaman-remains"]["eligible_item_ids"]:
            page = self.pages[locations[identity]]
            self.assertIn("{{:Toadkin Shaman loot|view=pool-source|pool=shaman-remains}}", page)
            self.assertIn("{{:Random treasure|view=pool|pool=shaman-remains|item="
                          + locations[identity] + "}}", page)
        self.assertEqual({identity for identity, row in pools.items() if "item-279" in row["eligible_item_ids"]},
                         {"skeleton-outdoors", "skeleton-indoors", "chest-common", "chest-middle", "survivor-remains"})
        self.assertFalse(any("item-278" in row["eligible_item_ids"] for row in pools.values()))
        entries = {row["id"]: row for row in self.data["entries"]}
        self.assertEqual(entries["corpse-43-278"]["details"]["quantity"], {"min": 1, "max": 3})
        self.assertEqual(entries["corpse-43-279"]["details"]["probability"], 0.15)
        images = {row.get("entity"): row for row in self.data["illustrations"]}
        for identity in ("item-278", "item-279"):
            image = images[identity]
            self.assertEqual(image["pixel_art"]["source_scale"], 8)
            self.assertIn("sprite/pic", image["evidence"][0]["key"])
        self.assertEqual(images["item-278"]["sha256"],
                         "1fe30cca915784e6ea6d087a29163cf5e4b5df38df1377781b2dda14ff2c6749")
        self.assertEqual(images["item-279"]["sha256"],
                         "c5d3fa6a7b15f1efabe81e1580f31d5d1e9c97be5eba53bed146c02917a388a0")
        self.assertEqual(self.pages["Wood Buckler"], "#REDIRECT [[Wooden Buckler]]\n")
        self.assertEqual(images["item-0"]["file_title"], "File:Wooden Buckler icon (cropped).png")
        self.assertIn("0.3 durability", self.pages["Intact Snail Shell"])
        self.assertIn("15%", self.pages["Giant Snail"])
        self.assertIn("20%", self.pages["Toadkin Shaman"])

    def test_patch_0950_death_ap_crafting_and_skill_milestones(self):
        self.data, self.catalog, self.details = load_publication_inputs(ROOT)
        self.pages = build_pages(ROOT, self.data, self.catalog, self.details)
        for text in ("Load Latest is the default", "Older saves", "40 to 120", "not a percentage",
                     "before the ensuing end-turn", "when the death menu appears"):
            self.assertIn(text.lower(), self.pages["Death"].lower())
        self.assertIn("Pathfinding still sums both", self.pages["Action points"])
        self.assertIn("not their sum", self.pages["Terrain"])
        self.assertIn("7.2 AP", self.pages["Slopes"])
        self.assertIn("1.2", self.pages["Sand"])
        self.assertIn("1.4", self.pages["Mud"])
        self.assertNotIn("0.8; thick grass 1.0", self.pages["Terrain"])
        self.assertIn("24 world pixels", self.pages["Crafting"])
        self.assertIn("Corpses", self.pages["Crafting"])
        self.assertIn("58 kg", self.pages["Pack Mule"])
        self.assertIn("8%", self.pages["Firm Grip"])
        self.assertIn("no defined crafting use", self.pages["Category:Animal materials"])
        self.assertIn("missing shipment", self.pages["Captain Eir"])
        self.assertIn("Drowned Fens", self.pages["Magus Clay"])
        self.assertIn("distant aiming", self.pages["Ranger Bhato"])

    def test_patch_0920_blocks_torches_and_creature_dodge(self):
        self.data, self.catalog, self.details = load_publication_inputs(ROOT)
        self.pages = build_pages(ROOT, self.data, self.catalog, self.details)
        self.locations = page_locations(self.data, self.catalog)
        profiles = {row["entity"]: row for row in self.details["profiles"]
                    if row["id"].endswith("-initializer")}
        shields = {0: 0.08, 1: 0.08, 50: 0.12, 58: 0.12, 118: 0.1}
        beings = {31: 0.05, 15: 0.1, 16: 0.075, 18: 0.1, 5: 0.1, 6: 0.15, 12: 0.1, 35: 0.2}
        for kind, chances in (("item", shields), ("being", beings)):
            for number, chance in chances.items():
                identity = f"{kind}-{number}"
                with self.subTest(entity=identity):
                    profile = profiles[identity]
                    self.assertEqual(profile["values"]["block-chance"], chance)
                    self.assertTrue(any(row["source"] == "game-data-0920" and "blockChance" in row["key"]
                                        for row in profile["evidence"]))
                    page = self.pages[self.locations[identity]]
                    self.assertIn(profile_value("block-chance", chance, {}, {}), page)
                    if kind == "being":
                        self.assertIn("'''Blocking:'''", page)
                    else:
                        self.assertIn("2.5 percentage points per rank", page)
                        self.assertIn("1 durability 75% of the time or 2 durability 25%", page)
        self.assertEqual(profiles["being-15"]["values"]["dodge-chance"], 0.1)
        self.assertIn("'''Dodging:''' <nowiki>10</nowiki>%", self.pages["Scaalmyr Warrior"])
        for number in (41, 96, 212):
            profile = profiles[f"item-{number}"]
            self.assertEqual(profile["values"]["stack-limit"], 3)
            self.assertEqual(profile["values"]["damage-class-id"], 18)
            page = self.pages[self.locations[f"item-{number}"]]
            self.assertIn("both their remaining burn time and durability must match exactly", page)
            self.assertIn("Deals [[Fire|<nowiki>Fire</nowiki>]] damage while lit and [[Blunt]] damage while unlit.", page)
            self.assertNotIn("Deals [[Fire|<nowiki>Fire</nowiki>]] damage.", page)
            self.assertIn("[[Version 0.9.2.0", page)
        skill = self.pages["Shield Savant"]
        self.assertIn("2.5 percentage points", skill)
        self.assertIn("75% chance", skill)
        self.assertIn("without a recognized shield", skill)
        self.assertIn("10.5% at rank 1", self.pages["Combat basics"])
        self.assertIn("1.0.0.0", self.pages["Main Page"])
        self.assertIn("29 October 2026", self.pages["Version 0.9.2.0"])
        sources = {row["id"]: row for row in self.data["sources"]}
        self.assertEqual(sources["game-data-0920"]["sha256"],
                         "d2d5736313c1d51f1c81b259ba96e7366e4465a7aa1ff5530a5ab128503da26d")
        for source in ("game-data-0920", "items-en-0920", "ui-en-0920"):
            self.assertEqual(sources[source]["build"], "0.9.2.0")
        self.assertNotIn("beings-en-0920", sources)
        self.assertNotIn("nature-en-0920", sources)


if __name__ == "__main__":
    unittest.main()
