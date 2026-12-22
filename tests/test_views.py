import copy
import hashlib
import html
import re
import sys
import unittest
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from wiki_anchors import entry_fragments, titled
from wiki_catalog import entry_owners, entry_relations, page_locations, validate_catalog
from wiki_data import DataError, MECHANIC_GUIDE_TITLES
from wiki_details import load_publication_inputs
from wiki_render import audit_report, image_caption, build_pages, display_entry, linked_prose, literal, merchant_table, recipe_groups
from wiki_views import available_views, selective_view, transclusions, validate_transclusions
from smoke_deploy import check_pool_projection, dom


def expand_selective_view(text, parameters):
    """Evaluate bounded selectors, not MediaWiki; Item links stand in for real displays."""
    text = "".join(re.findall(r"<onlyinclude>(.*?)</onlyinclude>", text, re.S))
    text = re.sub(r"<noinclude>.*?</noinclude>", "", text, flags=re.S)
    text = text.replace("<includeonly>", "").replace("</includeonly>", "")
    text = re.sub(r"\{\{Item\|([^{}|]+)\}\}", r"[[\1|\1]]", text)
    protected = []

    def protect(match):
        protected.append(match.group())
        return f"@LITERAL{len(protected) - 1}@"

    text = re.sub(r"\{\{Ware row\n.*?\n\}\}|<nowiki>.*?</nowiki>|\[\[.*?\]\]", protect, text, flags=re.S)

    def selector(match):
        parts = match[2].split("|")
        if match[1] == "if":
            if len(parts) != 3:
                raise AssertionError("Unexpected test selector shape")
            return parts[1] if parts[0].strip() else parts[2]
        selected, matched, default = parts[0], False, ""
        for part in parts[1:]:
            key, separator, value = part.partition("=")
            if not separator:
                matched |= selected == key
            elif key == "#default":
                default = value
            elif matched or selected == key:
                return value
            else:
                matched = False
        return default

    for _ in range(40):
        before = text
        text = re.sub(r"\{\{\{([^{}|]+)\|([^{}]*)\}\}\}",
                      lambda match: parameters.get(match[1], match[2]), text)
        text = re.sub(r"\{\{#(if|switch):([^{}]*)\}\}", selector, text)
        if "{{" not in text:
            break
        if text == before:
            raise AssertionError("Unsupported or unbalanced test selector")
    else:
        raise AssertionError("Test selector expansion exceeded its bound")
    text = re.sub(r"@LITERAL(\d+)@", lambda match: protected[int(match[1])], text)
    text = re.sub(r"<nowiki>(.*?)</nowiki>", r"\1", text, flags=re.S)

    def link(match):
        target, _, label = match[1].partition("|")
        target = target.lstrip(":")
        title, separator, fragment = target.partition("#")
        href = "/index.php?title=" + quote(title.replace(" ", "_"))
        if separator:
            href += "#" + quote(fragment)
        return '<a href="' + html.escape(href, quote=True) + '">' + (label or html.escape(target)) + "</a>"

    text = re.sub(r"\[\[(.*?)\]\]", link, text, flags=re.S)
    return re.sub(r"'''(.*?)'''", r"<b>\1</b>", text, flags=re.S)


class SelectiveViewTests(unittest.TestCase):
    def test_http_projection_parses_old_and_short_links_without_double_decoding(self):
        for href, expected in (
            ("/w/User:Example/Subpage", "User:Example/Subpage"),
            ("/w/O%27Brien_%26_friends%3F#Anchor", "O'Brien & friends?#Anchor"),
            ("/w/Plus+percent%2520", "Plus+percent%20"),
            ("/index.php?title=Plus%2Bpercent%2520", "Plus+percent%20"),
            ("/w/Ignored?title=Actual_title", "Actual title"),
        ):
            with self.subTest(href=href):
                result = dom('<a href="' + html.escape(href, quote=True) + '">Example</a>', "Reader")
                self.assertEqual(result.links, [{"target": expected, "text": "Example"}])
                self.assertFalse(result.non_wiki_links)
        for href in ("/resources/test.svg", "https://example.invalid/w/Page", "//example.invalid/w/Page"):
            result = dom('<a href="' + href + '">External</a>', "Reader")
            self.assertFalse(result.wiki_links)

    @classmethod
    def setUpClass(cls):
        cls.data, cls.catalog, cls.details = load_publication_inputs(ROOT)
        cls.pages = build_pages(ROOT, cls.data, cls.catalog, cls.details)
        cls.audit = audit_report(cls.data, cls.catalog, cls.details)
        cls.locations = page_locations(cls.data, cls.catalog)

    def test_default_contracts_and_named_views_are_distinct(self):
        price = selective_view("2 silver", "price", default=True)
        recipe = selective_view("<tr><td>3 ingredients</td></tr>", "recipes")
        self.assertEqual(available_views(price + recipe), {"", "price", "recipes"})
        self.assertEqual(available_views("<onlyinclude>coin table</onlyinclude>"), {""})
        self.assertEqual(available_views(price + "<onlyinclude>unconditional leak</onlyinclude>"), set())
        self.assertEqual(available_views(price + "<onlyinclude>"), set())
        self.assertEqual(available_views("full article"), set())
        self.assertEqual(transclusions("{{:Item}} {{:Item|view=recipes|station=campfire}}"), [
            ("Item", ()), ("Item", (("station", "campfire"), ("view", "recipes"))),
        ])
        for markup in ("{{:Item|recipes}}", "{{:Item|view=recipes|view=price}}"):
            with self.assertRaises(DataError):
                transclusions(markup)
        for pages in ({"Reader": "{{:Missing}}"}, {"Reader": "{{:Owner|view=loot}}", "Owner": price}):
            with self.assertRaises(DataError):
                validate_transclusions(pages)

    def test_every_station_selects_all_and_only_its_recipe_owners(self):
        locations = self.locations
        owners = entry_owners(self.data, locations, entry_relations(self.data, self.catalog), self.catalog)
        recipes = [display_entry(entry, self.catalog) for entry in self.data["entries"] if entry["kind"] == "recipe"]
        shown = entry_fragments(recipes, owners, locations, self.catalog["construction_recipes"])
        for station in self.catalog["stations"]:
            refs = {
                owner for owner, arguments in transclusions(self.pages[station["title"]])
                if dict(arguments) == {"view": "recipes", "station": station["id"]}
            }
            expected = {owners[entry["id"]] for entry in recipes if entry["details"]["station"] in station["methods"]}
            expected.update(locations[recipe["owner_item"]] for recipe in self.catalog.get("construction_recipes", [])
                            if recipe["station_id"] == station["id"])
            self.assertEqual(refs, expected)
            for owner in expected:
                self.assertIn("recipes", available_views(self.pages[owner]))
        for group in recipe_groups(recipes):
            owner = owners[group[0]["id"]]
            for entry in group:
                self.assertEqual(self.pages[owner].count(f'id="{shown[entry["id"]]}"'), 1)
        self.assertIn('class="wikitable"', self.pages["Alchemy workstation"])
        self.assertIn("Ingredients", self.pages["Alchemy workstation"])
        self.assertIn("Base cost", self.pages["Alchemy workstation"])

    def test_offer_views_never_nest_item_price_inclusions(self):
        locations = self.locations
        for entry in self.data["entries"]:
            if entry["kind"] != "merchant":
                continue
            item = entry["details"]["item"]
            merchant = locations[entry["details"]["merchant"]]
            self.assertIn(
                (merchant, (("item", locations[item]), ("view", "offers"))),
                transclusions(self.pages[locations[item]]),
            )
            self.assertIn("offers", available_views(self.pages[merchant]))
            self.assertIn("|price=<noinclude>{{:" + locations[item] + "}}</noinclude>", self.pages[merchant])
            page = self.pages[locations[item]]
            self.assertEqual(page.count('id="price"'), 1)
            self.assertIn("== How to acquire ==", page)
            self.assertNotIn("|Value]]: ", page.split("== How to acquire ==", 1)[0])

    def test_verified_loot_sources_are_selected_by_exact_outcome(self):
        locations = self.locations
        owners = entry_owners(self.data, locations, entry_relations(self.data, self.catalog), self.catalog)
        shown = entry_fragments(self.data["entries"], owners, locations)
        for entry in self.data["entries"]:
            if entry["kind"] != "loot" or entry["details"]["outcome"] is None:
                continue
            item = entry["details"]["outcome"]
            owner = owners[entry["id"]]
            self.assertIn("loot", available_views(self.pages[owner]))
            if owner != locations[item]:
                self.assertIn((owner, (("item", locations[item]), ("view", "loot"))), transclusions(self.pages[locations[item]]))
            self.assertEqual(self.pages[owner].count('id="' + shown[entry["id"]] + '"'), 1)

    def test_compact_pools_keep_every_candidate_and_exact_filtered_reference(self):
        locations = self.locations
        names = {row["id"]: row["name"] for row in self.data["entities"]}
        owner = self.pages["Random treasure"]
        self.assertEqual(owner.count('id="pool-item-'), 782)
        for placeholder in ("Budget-dependent", "Unknown", "Eligible, not guaranteed."):
            self.assertNotIn(placeholder, owner)
        for pool in self.catalog["acquisition"]["pools"]:
            source = next(row for row in self.catalog["acquisition"]["sources"] if row["id"] == pool["owner_source"])
            pool_owner = self.pages[source["title"]]
            params = {"view": "pool", "pool": pool["id"]}
            listing = expand_selective_view(pool_owner, params)
            parsed = check_pool_projection(listing, pool, source["title"], locations, self.catalog)
            expected = sorted(pool["eligible_item_ids"], key=lambda identity: (names[identity], identity))
            self.assertEqual([row["ids"] for row in parsed.rows],
                             [[titled("pool-item-" + pool["id"], locations[item])] for item in expected])
            for item in [*expected, "item-48"]:
                with self.subTest(pool=pool["id"], item=item):
                    rendered = expand_selective_view(pool_owner, {**params, "item": locations[item]})
                    check_pool_projection(rendered, pool, source["title"], locations, self.catalog, item)
                    self.assertNotIn("<table", rendered)
        self.assertEqual(expand_selective_view(owner, {"view": "pool", "pool": "missing", "item": "Amethyst"}), "")
        self.assertEqual(expand_selective_view(owner, {"view": "price"}), "")
        self.assertIn("== How random selection works ==", owner)
        self.assertIn("500 counted candidates", owner)
        self.assertIn("Exact per-item rates are unknown", owner)
        self.assertNotIn("non-coin", owner.lower())
        self.assertIn("Coins and valuables bypass the minimum", owner)
        self.assertIn("treasure budget is 1 silver", self.pages["Loot mechanics"])
        self.assertIn("Food and materials can appear", self.pages["Loot mechanics"])

    def test_compact_pool_projection_rejects_missing_members_and_invented_odds(self):
        # 0.8.9.9 dropped the Summoning Stone condition from common chests; middle chests keep it.
        pool = next(row for row in self.catalog["acquisition"]["pools"] if row["id"] == "chest-middle")
        locations = self.locations
        item = "item-127"
        rendered = expand_selective_view(self.pages["Random treasure"], {"view": "pool", "pool": pool["id"], "item": item})
        for changed in (
            rendered.replace("pool-item-chest-middle-item-127", "missing"),
            rendered.replace("(eligible)", "(100% drop)"),
            rendered.replace(pool["item_conditions"][item], ""),
            rendered + "<table></table>",
            rendered + rendered,
            rendered + '<a href="https://example.invalid/">Extra</a>',
        ):
            with self.subTest(changed=changed), self.assertRaises(RuntimeError):
                check_pool_projection(changed, pool, "Random treasure", locations, self.catalog, item)
        listing = expand_selective_view(self.pages["Random treasure"], {"view": "pool", "pool": pool["id"]})
        for changed in (listing.replace("<th scope=\"col\">Category</th>", "<th>Chance</th>"),
                        listing.replace("</td></tr>", "<td>Unknown</td></tr>", 1)):
            with self.assertRaises(RuntimeError):
                check_pool_projection(changed, pool, "Random treasure", locations, self.catalog)

    def test_named_source_scopes_survive_without_repeating_candidate_tables(self):
        for source in self.catalog["acquisition"]["sources"]:
            for reference in source.get("pool_refs", []):
                rendered = expand_selective_view(self.pages[source["title"]],
                                                {"view": "pool-source", "pool": reference["pool"]})
                parsed = dom(rendered, "Test source")
                self.assertEqual(parsed.text, source["title"] + ": " + reference["condition"])
                self.assertFalse(parsed.rows)
                self.assertNotIn("<table", rendered)
        for item, source in (("Calmia Root", "Plant harvesting"), ("Summoning Stone", "Story rewards and finds"),
                             ("Shoddy Dagger", "Starting equipment")):
            page = self.pages[item]
            self.assertLess(page.index("{{:" + source + "|view=loot|"), page.index("=== Random treasure sources ==="))
            self.assertIn('class="treasure-source"', page)
        self.assertIn("Raving and Mutated Unwanted loot|view=pool-source", self.pages["Calmia Root"])
        self.assertIn("Treasure chests|view=pool-source", self.pages["Summoning Stone"])

    def test_shared_stock_rule_has_one_owner_and_one_browse_level_display(self):
        locations = self.locations
        rule = next(row for row in self.catalog["currency"]["rules"] if row["id"] == "trade-stock-and-funds")
        self.assertIn(selective_view("<nowiki>" + rule["text"] + "</nowiki>", "stock"),
                      self.pages["Currency and trading"])
        self.assertEqual(available_views(self.pages["Currency and trading"]), {"stock"})
        self.assertEqual(rule["text"], "Listed wares do not run out, and merchants have unlimited buying funds.")
        self.assertEqual(expand_selective_view(self.pages["Currency and trading"], {"view": "stock"}), rule["text"])
        self.assertIn('id="currency-trade-stock-and-funds"', self.pages["Currency and trading"])
        readers = {title for title, page in self.pages.items()
                   if ("Currency and trading", (("view", "stock"),)) in transclusions(page)}
        self.assertEqual(readers, {"Category:Merchants"})
        self.assertIn("[[:Category:Merchants#Trading_rules|shared trading rules]]", self.pages["Merchants"])
        self.assertNotIn("{{:Currency and trading|view=stock}}", self.pages["Merchants"])
        merchants = set(self.catalog["currency"]["standard_merchants"])
        self.assertEqual(merchants, {"being-8", "being-12", "being-19", "being-20", "being-26", "being-33", "being-34", "being-36"})
        for identity in merchants:
            page = self.pages[locations[identity]]
            self.assertNotIn(rule["text"], page)
            self.assertNotIn("Quantity is not established", page)
            self.assertNotIn(("Currency and trading", (("view", "stock"),)), transclusions(page))
            self.assertEqual(page.count("<noinclude>[[:Category:Merchants#Trading_rules|Shared trading rules]]</noinclude>"), 1)
            self.assertIn("[[Category:Merchants]]", page)
            self.assertIn("[[" + locations[identity] + "|", self.pages["Category:Merchants"])
            self.assertIn("<onlyinclude>{{#switch:", page)
            self.assertEqual(available_views(page), {"offers", "location", "availability"})
            for offer in self.data["entries"]:
                if offer["kind"] == "merchant" and offer["details"]["merchant"] == identity:
                    rendered = expand_selective_view(page, {"view": "offers", "item": offer["details"]["item"]})
                    parsed = dom(rendered, "Filtered seller")
                    self.assertNotIn(rule["text"], parsed.text)
                    self.assertNotIn("Shared trading rules", parsed.text)
                    self.assertNotIn("Shared stock and merchant-funds rules", parsed.text)
                    self.assertNotIn("Quantity is not established", parsed.text)
                    self.assertFalse(any(link["target"].startswith("Category:Merchants") for link in parsed.links))
        self.assertIn("[[Category:NPCs]]", self.pages["Category:Merchants"])
        # Wilda trades since 0.8.9.9; Survivors are the non-trading camp NPCs.
        self.assertNotIn("[[Category:Merchants]]", self.pages["Survivor"])
        self.assertNotIn("[[Survivor|", self.pages["Category:Merchants"])
        self.assertIn("Quest items cannot be sold", self.pages["Currency and trading"])
        self.assertIn("Rift Weave becomes saleable after Clay's initial sample investigation",
                      self.pages["Currency and trading"])
        self.assertIn("Merchants charge the same fixed price for each item", self.pages["Currency and trading"])
        self.assertNotIn("Wares", self.pages["Survivor"])

    def test_merchant_story_availability_is_owned_inside_offer_views(self):
        locations = self.locations
        profiles = {row["entity"]: row for row in self.catalog["merchant_profiles"]}
        self.assertEqual(set(profiles), set(self.catalog["currency"]["standard_merchants"]))
        for identity, profile in profiles.items():
            page = self.pages[locations[identity]]
            self.assertEqual(page.count(profile["conditions"]), 1)
            availability = next(block for block in re.findall(r"<onlyinclude>(.*?)</onlyinclude>", page, re.S)
                                if "|page|availability=" in block)
            self.assertIn(profile["conditions"], availability)
            self.assertNotIn("\n", availability)
            if profile["spoiler"]:
                self.assertIn('class="mw-collapsible mw-collapsed"', availability)
                self.assertIn("Story availability (spoilers)", availability)
            for original in self.data["entries"]:
                if original["kind"] == "merchant" and original["details"]["merchant"] == identity:
                    self.assertEqual(display_entry(original, self.catalog)["conditions"], profile["conditions"])
                    self.assertNotIn(profile["conditions"], self.pages[locations[original["details"]["item"]]])
        self.assertIn("with Clay after his escort", profiles["being-19"]["conditions"])
        self.assertIn("only after Clay leaves", profiles["being-19"]["conditions"])
        self.assertIn("Eir announces", profiles["being-19"]["conditions"])
        self.assertTrue(any("MAINQUESTSTAGE>=27" in row["key"] for row in profiles["being-19"]["evidence"]))
        self.assertIn("He survives outside", profiles["being-8"]["conditions"])
        self.assertIn("He dies in the explosion", profiles["being-20"]["conditions"])
        self.assertIn("Summoned characters cannot trade", self.pages["Currency and trading"])
        self.assertIn("Crafting here does not unlock Viend", self.pages["Alchemy workstation"])
        self.assertFalse(any("Other story restrictions are not established" in page for page in self.pages.values()))

    def test_viend_clay_stock_comparison_links_exact_original_offers(self):
        offers = {merchant: {row["details"]["item"]: row["id"] for row in self.data["entries"]
                            if row["kind"] == "merchant" and row["details"]["merchant"] == merchant}
                  for merchant in ("being-8", "being-19", "being-20")}
        clay, viend = offers["being-8"], offers["being-19"]
        self.assertEqual((len(clay), len(viend), len(clay.keys() & viend.keys())), (17, 17, 13))
        self.assertEqual(viend.keys() - clay.keys(), {"item-28", "item-138", "item-139", "item-252"})
        self.assertEqual(clay.keys() - viend.keys(), {"item-14", "item-27", "item-44", "item-57"})
        self.assertEqual(set(offers["being-20"]), {"item-252"})
        comparison = self.pages["Viend"].split("== Comparing stock ==", 1)[1].split("\n== ", 1)[0]
        locations = self.locations
        for merchant, rows, other in (("Magus Clay", clay, viend), ("Viend", viend, clay)):
            for item in rows.keys() - other.keys():
                self.assertIn("[[" + merchant + "#" + titled("offer", locations[item]) + "|", comparison)
        self.assertNotIn("<table", comparison)
        self.assertNotIn("{{:", comparison)

    def test_explicit_vendor_prices_stay_visible_without_price_recursion(self):
        offers = copy.deepcopy([entry for entry in self.data["entries"] if entry["kind"] == "merchant"][:2])
        offers[0]["details"].update(price=19, currency="silver")
        entities = {row["id"]: row for row in self.data["entities"]}
        locations = self.locations
        rendered = merchant_table(offers, [], entities, locations, True)
        vendor, standard = (locations[offer["details"]["item"]] for offer in offers)
        self.assertIn("|page|offer-price={{#switch:{{{item|}}}||" + vendor + "={{Coins|1900}}|", rendered)
        self.assertNotIn("<noinclude>{{Coins|1900}}", rendered)
        # The standard row shows the item's own price on the page and only links to it from item views.
        self.assertIn("|price=<noinclude>{{:" + standard + "}}</noinclude><onlyinclude>{{#switch:{{{view|<noinclude>page"
                      "</noinclude>}}}|offer-price={{#switch:{{{item|}}}||" + standard + "=[[" + standard
                      + "#price|Standard item price]]|", rendered)
        self.assertNotIn("<includeonly>", rendered)

    def test_new_guides_require_evidence_and_finite_existing_targets(self):
        catalog = copy.deepcopy(self.catalog)
        evidence = catalog["guides"][0]["evidence"]
        new = sorted(MECHANIC_GUIDE_TITLES - {row["title"] for row in catalog["guides"]})
        for title in new:
            catalog["guides"].append({
                "title": title, "paragraphs": ["Synthetic reviewed guide."],
                "related_entities": [], "confidence": "observed", "evidence": evidence,
                "related_pages": ["Action points"],
            })
        pages = build_pages(ROOT, self.data, catalog, self.details)
        for title in new:
            self.assertIn("Synthetic reviewed guide.", pages[title])
            self.assertIn("[[Action points]]", pages[title])
            self.assertIn("[[" + title + "]]", pages["Game mechanics"])
        for change in (
            lambda c: c["guides"][-1].update(title="Unreviewed guide"),
            lambda c: c["guides"][-1].update(evidence=[]),
            lambda c: c["guides"][-1].update(related_pages=["Unknown"]),
            lambda c: c["guides"][-1].update(related_pages=["Action points", "Action points"]),
        ):
            modified = copy.deepcopy(catalog)
            change(modified)
            with self.assertRaises(DataError):
                validate_catalog(modified, self.data)

    def test_guide_images_reuse_approved_records_with_context(self):
        catalog = copy.deepcopy(self.catalog)
        guide = next(row for row in catalog["guides"] if row["title"] == "Action points")
        guide.update(image_entity="item-68", image_caption="A bedroll used as a contextual illustration.")
        pages = build_pages(ROOT, self.data, catalog, self.details)
        self.assertIn("alt=<nowiki>A bedroll used as a contextual illustration.", pages["Action points"])
        for change in (
            lambda g: g.update(image_entity="unknown"),
            lambda g: g.update(image_entity="item-31"),
            lambda g: g.pop("image_caption"),
            lambda g: g.pop("image_entity"),
        ):
            modified = copy.deepcopy(catalog)
            change(next(row for row in modified["guides"] if row["title"] == "Action points"))
            with self.assertRaises(DataError):
                build_pages(ROOT, self.data, modified, self.details)

    def test_survival_guides_keep_exact_thresholds_and_distinct_meter_indices(self):
        guides = {row["title"]: row for row in self.catalog["guides"]}
        for index, title in enumerate(("Satiation", "Stamina", "Focus", "Temperature")):
            self.assertIn(title, self.pages)
            self.assertEqual(guides[title]["confidence"], "observed")
            self.assertTrue(any(f"player_get_stat_changes[{index}]" in ref["key"] for ref in guides[title]["evidence"]))
            self.assertIn("[[Wellbeing", self.pages[title])
            self.assertIn("Contribution to wellbeing", self.pages[title])
        for title, text in (
            ("Satiation", "0.715 percentage points"), ("Satiation", "above 90%"),
            ("Stamina", "4 percentage points"), ("Focus", "0.56 percentage points"),
            ("Temperature", "40-60%"), ("Temperature", "not degrees"),
            ("Temperature", "penalty grows to 3 percentage points"), ("Wellbeing", "0.1 percentage-point"),
            ("Wellbeing", "by 0.67"), ("Wellbeing", "by 1.2"),
            ("Resting", "At 50% wellbeing or more"), ("Resting", "5% per resting turn"),
            ("Resting", "do not double-count stamina recovery"), ("Resting", "Below 45% wellbeing"),
            ("Resting", "above 95% focus"), ("Resting", "35 turns"),
            ("Weather", "Easy and Medium"), ("Weather", "fewer than two days"),
        ):
            self.assertIn(text, self.pages[title])
        for title in ("Stamina", "Focus"):
            self.assertIn("not every turn" if title == "Stamina" else "action must have an accident check", self.pages[title])
        self.assertIn("separate from body temperature", self.pages["Weather"])
        self.assertIn("[[:Category:Food and drink", self.pages["Foods"])
        self.assertIn('id="Combat_and_action_guide_evidence"', self.audit)

    def test_food_effect_amounts_have_one_item_owner_not_copied_guide_values(self):
        locations = self.locations
        groups = {row["title"]: row["members"] for row in self.catalog["taxonomy"]["groups"]}
        consumables, seeds, quests = groups["Consumables"], groups["Seeds"], groups["Quest items"]
        headings = {"Consumption effects": 0, "Effects": 0, "Where to plant": 0, "How it's used": 0}
        for effect in self.catalog["item_effects"]:
            page = self.pages[locations[effect["entity"]]]
            heading = ("Consumption effects" if effect["entity"] in consumables
                       else "Where to plant" if effect["entity"] in seeds
                       else "How it's used" if effect["entity"] in quests else "Effects")
            headings[heading] += 1
            self.assertIn(f"== {heading} ==\n" + literal(effect["paragraphs"][0]), page)
            for other in set(headings) - {heading}:
                self.assertNotIn(f"== {other} ==", page)
            self.assertIn("\n\n".join(literal(paragraph) for paragraph in effect["paragraphs"]), page)
            for paragraph in effect["paragraphs"]:
                self.assertFalse(any(paragraph in self.pages[guide["title"]] for guide in self.catalog["guides"]))
        self.assertEqual(headings, {"Consumption effects": 23, "Effects": 49, "Where to plant": 8, "How it's used": 7})
        bursthopper = next(row for row in self.catalog["item_effects"] if row["entity"] == "item-243")
        self.assertIn("15 percentage points of stamina", bursthopper["paragraphs"][0])
        self.assertNotIn("focus", bursthopper["paragraphs"][0].lower())
        self.assertNotIn("4% per rank", self.pages["Satiation"])
        self.assertNotIn("3% per rank", self.pages["Focus"])
        self.assertNotIn("8% per rank", self.pages["Foods"])
        for change in (
            lambda c: c["item_effects"][0].update(entity="being-0"),
            lambda c: c["item_effects"][0].update(evidence=[]),
            lambda c: c["item_effects"][0].update(paragraphs=[]),
            lambda c: c["item_effects"].append(copy.deepcopy(c["item_effects"][0])),
            lambda c: c["guides"][-1].update(section_titles=["Mismatch"]),
        ):
            catalog = copy.deepcopy(self.catalog)
            change(catalog)
            with self.assertRaises(DataError):
                validate_catalog(catalog, self.data)

    def test_guide_inline_links_are_explicit_and_literal_safe(self):
        text = linked_prose("See Focus, not Focused. {{untrusted|markup}}", {"Focus": "Focus"})
        self.assertIn("[[Focus|<nowiki>Focus</nowiki>]]", text)
        self.assertIn("<nowiki>, not Focused. {{untrusted|markup}}</nowiki>", text)
        self.assertNotIn("[[Focused", text)

    def test_all_original_titles_survive_the_additive_guides(self):
        new_guides = MECHANIC_GUIDE_TITLES - {"Action points", "Health and armor", "Weather"}
        source_titles = {source["title"] for source in self.catalog.get("acquisition", {}).get("sources", [])}
        historical_categories = {
            "Ammunition", "Aquatic creatures", "Armor", "Bestiary", "Bugs",
            "Camping and construction", "Carrying equipment", "Clothes", "Coins and valuables",
            "Consumables", "Crabs", "Crafting materials", "Cutting and chopping tools",
            "Damage types", "Fire-making supplies", "Food and drink", "Forager",
            "Gatherable food plants", "Ground cover and water plants", "Hunter", "Items",
            "Light sources", "Miscellaneous items", "Mollusks", "NPCs", "Nature",
            "Non-growing nature", "Quest items", "Remedies", "Rift growth", "Rodents",
            "Scaalmyr", "Seeds", "Skills", "Snakes", "Survivor", "Toadkin", "Tools",
            "Trees", "Trolls", "Unwanted creatures", "Wanderer", "Warrior", "Weapons",
        }
        self.assertTrue({"Category:" + title for title in historical_categories} <= set(self.pages))
        from wiki_display import DISPLAY_TITLES
        # 0.8.9.9 added pages and renamed two titles (old ones redirect).
        # 0.9.0.0 moved its release notes; "Version 0.8.9.9" redirects.
        locations = self.locations
        added = {locations[row["id"]] for row in self.data["entities"][336:]} | {
            "Version 0.8.9.9", *(f"Version 0.9.0.{n}" for n in range(3)), "Version 0.9.1.0", "Version 0.9.1.2", "Version 0.9.2.0", "Version 0.9.5.0", "Version 0.9.5.3", "Version 0.9.5.5", "Version 0.9.5.6", "Version 0.9.6.5", "Wooden Buckler", "Versions",
            "Version history", "Patch notes", "Survivor", "Fire Bond", "Webbed treasure",
            "Version 0.9.6.0", "Version 0.9.6.1", "Version 0.9.6.2", "Version 0.9.9.7",
            "Version 1.0.0.0", "Version 1.0.1.0", "Version 1.0.1.5", "Version 1.0.1.8", "Version 1.0.2.0", "Version 1.0.2.5", "Version 1.0.2.6", "Version 1.0.2.7", "Version 1.0.2.8", "Version 1.0.5.0", "Version 1.0.5.1", "Ancient Brewery", "Achievements"}
        from wiki_tester import load_tester
        added |= {row["name"] for row in load_tester(ROOT, self.data)["data"]["entities"]}
        self.assertEqual(len(added), 96)
        families = {title for title, text in self.pages.items() if f"\n'''{title}''' groups " in text}
        old_titles = sorted(title for title in set(self.pages) - new_guides - source_titles - DISPLAY_TITLES - {"World generation"} - added - families
                            if not title.startswith("Category:") or title.removeprefix("Category:") in historical_categories)
        self.assertEqual(len(old_titles), 402)
        self.assertEqual(self.pages["Unwanted Guard"], "#REDIRECT [[Survivor]]\n")
        self.assertEqual(self.pages["Fire Striker"], "#REDIRECT [[Fire Bond]]\n")
        self.assertEqual(self.pages["Clays' Magus Hood"], "#REDIRECT [[Clay's Magus Hood]]\n")
        self.assertEqual(self.pages["Wood Buckler"], "#REDIRECT [[Wooden Buckler]]\n")
        self.assertEqual(hashlib.sha256(("\n".join(old_titles) + "\n").encode()).hexdigest(),
                         "b017c9d79b46f42e18ff43418a9ca40878cd9c1d90e3165c87bad15257e6ca8e")

    def test_four_tree_references_use_distinct_reviewed_mature_compositions(self):
        locations = self.locations
        hashes = {
            "nature-4": "f73b3ed66aacdf320cdd9e892ce251e767024639c7a0114c0d169554564b17ad",
            "nature-7": "088b42c512242db358a0c34cb9da78208d7522470161e8db3283a5519d866176",
            "nature-17": "f8b178269b50ff3da8bb828a4cee6f5805880036a11c656f451f5eba3557939e",
            "nature-20": "5404f6444c81488e1535dc57bdd5b17c7cf992d52939dd0a8d8c486172ce65e0",
        }
        self.assertEqual(len(self.data["illustrations"]), 435)
        self.assertEqual(sum("role" not in row for row in self.data["illustrations"]), 407)
        for identity, digest in hashes.items():
            images = [image for image in self.data["illustrations"] if image.get("entity") == identity]
            self.assertEqual(len(images), 1)
            image, name = images[0], locations[identity]
            self.assertEqual(image["cropped_from"]["sha256"], digest)
            self.assertEqual(image["cropped_from"]["file_title"], f"File:{name} sprite (mature).png")
            self.assertEqual(image["file_title"], f"File:{name} sprite (mature, cropped).png")
            page = self.pages[locations[identity]]
            self.assertIn("[[" + image["file_title"] + "|" + str(image["pixel_art"]["width"]) + "px|", page)
            self.assertNotIn("[[File:" + identity.capitalize() + ".png", page)
            self.assertNotIn(f"[[File:{name} sprite (mature).png", page)
            self.assertIn("shape varies", page)
            self.assertIn(locations[identity], image["caption"])
            self.assertEqual({row["section"] for row in image["evidence"]}, {
                "gml_Object_databank_Alarm_2", "gml_GlobalScript_scr_nature",
                "gml_Object_obj_tree_Step_0", "gml_Object_obj_tree_Draw_0",
            })


if __name__ == "__main__":
    unittest.main()
