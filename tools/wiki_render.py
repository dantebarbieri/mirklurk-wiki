"""Reader-facing wiki pages with one editable owner for each documented detail."""

import html
import json
import re
from collections import defaultdict
from decimal import ROUND_HALF_UP, Decimal, localcontext
from fractions import Fraction

from wiki_catalog import (
    TRADE_DURABILITY_EXAMPLE, VALUE_LINK, VALUE_NOTE,
    CURRENCY_RULE_TITLES, INGREDIENT_METHODS, armor_groups, category_definitions, default_catalog, entry_owners, entry_relations,
    fact_owners, faction_groups, ingredient_acquisition, page_locations, primary_groups, skill_category_title, validate_catalog,
)
from wiki_anchors import acquisition_fragments, entity_fragment, entry_fragments, fragment, illustration_fragment, span, titled, validate_anchors, validate_readable_identifiers
from wiki_data import CATEGORY_PAGES, DataError, HEALTH_ARMOR_ICONS, MECHANIC_GUIDE_TITLES, PAGE_FILES, RESEARCH_PAGE_FILES, RESEARCH_PAGE_REDIRECTS, TESTER_PAGE_FILES, entry_page, prose_link_parts, read_authored, validate_data
from wiki_details import empty_details, validate_capacity_profiles, validate_coin_profiles, validate_details
from wiki_portal import browse_order, compose_portals, section_order
from wiki_families import CAPACITY_KINDS, SECTIONS, armor_order, capacity_kind, clothing_subgroups, story_order, weapon_ranks
from wiki_display import MAX_COPPER, display_pages, grid_argument, validate_display_dependencies
from wiki_views import filtered_row, html_row, html_table, scroll_open, selective_view, validate_transclusions


RETIRED_PAGES = {
    "Evidence and spoilers": "Main Page",
    "Research policy": "Main Page",
    "Source provenance": "Game mechanics",
}
READER_META = re.compile(
    r"\b(?:missing|source|technical|reviewed|supporting) evidence\b|"
    r"\bevidence (?:ledger|register|status|notes|and spoilers)\b|\bprovenance\b|"
    r"\bresearch (?:policy|status|notes|records|ledger|methodology)\b|\bmethodology\b|\binitializer\b|"
    r"\breviewed\b|\binspected\b|\bverified\b|\bvalidation\b|\bconfidence\b|"
    r"\bsource[- ](?:scoped|derived|inspected)\b|\bdeath.handler\b|\bnot established\b|"
    r"\bprior correction of the ordinary population updater\b|"
    r"\bneither new settings row has a matching save case\b|"
    r"\bgml_(?:Object|Script|GlobalScript)_|\bSHA-?256\b",
    re.I,
)


def validate_reader_text(title, text):
    """Check visible text and tooltip labels; anchor IDs are not prose."""
    labels = ["".join(match) for match in re.findall(
        r"""\b(?:title|alt|aria-label)\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s"'=<>`]+))""", text, re.I,
    )]
    visible = html.unescape(re.sub(r"<[^>]*>", "", text) + " " + " ".join(labels))
    if READER_META.search(visible):
        raise DataError(f"{title}: reader text contains research or publication commentary")


def validate_reader_pages(pages):
    for title, text in pages.items():
        if title in RETIRED_PAGES:
            if text != f"#REDIRECT [[{RETIRED_PAGES[title]}]]\n":
                raise DataError(f"{title}: retired page must be a reader-safe redirect")
            continue
        if title.startswith("Module:"):
            continue
        if any(re.search(r"\[\[:?" + re.escape(retired) + r"(?:[#|\]])", text) for retired in RETIRED_PAGES):
            raise DataError(f"{title}: links to a retired research page")
        validate_reader_text(title, text)


ITEM_GROUP_NOUNS = {
    "Clothes": "a piece of clothing", "Armor": "a piece of armor", "Weapons": "a weapon", "Tools": "a tool",
    "Consumables": "a consumable", "Crafting materials": "a crafting material",
    "Belts and backpacks": "a belt or backpack", None: "the attack used with no weapon", "Camping and construction": "camping and construction gear",
    "Ammunition": "ammunition", "Seeds": "a seed", "Coins and valuables": "a coin or valuable",
    "Quest items": "a quest item",
}


def literal(value):
    return "<nowiki>" + html.escape(str(value), quote=False) + "</nowiki>"


def prose_list(parts, joiner):
    return parts[0] if len(parts) == 1 else ", ".join(parts[:-1]) + f" {joiner} " + parts[-1]


def linked_prose(text, links):
    if not links:
        return literal(text)
    return "".join(
        f"[[{links[part]}|{literal(part)}]]" if part in links else literal(part)
        for part in prose_link_parts(text, links) if part
    )


def anchor(kind, identity):
    return span(fragment(kind, identity))


def location_guide(location, guides):
    """The first related guide that a reviewed seller location names, if any."""
    parts = prose_link_parts(location, set(guides)) if location and guides else []
    return parts[1] if len(parts) > 1 else None


def table(headers, rows):
    lines = ['{| class="wikitable"', "! " + " !! ".join(headers)]
    for row in rows:
        lines.extend(["|-", "| " + " || ".join(row)])
    return scroll_open() + "\n".join([*lines, "|}"]) + "\n</div>\n"


def known(value):
    if value is None:
        return "Unknown"
    if type(value) is bool:
        return "Yes" if value else "No"
    if type(value) in {int, float, Decimal}:
        return literal(decimal_text(Decimal(str(value))))
    return literal(value)


def count_range(value):
    if value is None:
        return "Unknown"
    if value["min"] == value["max"]:
        return known(value["min"])
    return known(value["min"]) + " to " + known(value["max"])


def entity_link(identity, entities, locations):
    return f'[[{locations[identity]}|{literal(entities[identity]["name"])}]]'


QUEST_STEPS_AFTER_JOURNAL_30 = {"journal-30-hidden-realm": 1, "Camp": 2, "journal-30-magus-realm": 3}


def quest_order(entry):
    quest_id = entry["details"]["quest_id"]
    if quest_id == "First":
        return (0, 0, 0, entry["id"])
    if quest_id == "Camp":
        return (1, 30, QUEST_STEPS_AFTER_JOURNAL_30["Camp"], entry["id"])
    if quest_id.isdecimal():
        return (1, int(quest_id), QUEST_STEPS_AFTER_JOURNAL_30.get(entry["id"], 0), entry["id"])
    return (2, 0, 0, quest_id, entry["id"])


def display_entry(entry, catalog):
    override = next((row for row in catalog.get("entry_display", []) if row["entry"] == entry["id"]), {})
    shown = {**entry, **{key: value for key, value in override.items() if key != "entry"}}
    if "steps" in override:
        shown["details"] = dict(entry["details"], steps=override["steps"])
    if entry["kind"] == "merchant":
        profile = next((row for row in catalog.get("merchant_profiles", []) if row["entity"] == entry["details"]["merchant"]), None)
        if profile is not None:
            shown["conditions"] = profile["conditions"]
    return shown


def image_for(identity, images):
    return next((image for image in images if image.get("entity") == identity
                 and "role" not in image and image["rights_status"] == "approved"), None)


def pixel_geometry(image, width=224, height=288):
    pixels = image["pixel_art"]
    native_width = pixels["width"] // pixels["source_scale"]
    native_height = pixels["height"] // pixels["source_scale"]
    scale = max(1, min(width // native_width, height // native_height))
    return native_width * scale, native_height * scale, scale


def pixel_image(image, width=224, height=288, link=None, alt=None, css_class="pixel-art", page_image=False):
    pixels = image["pixel_art"]
    _, _, scale = pixel_geometry(image, width, height)
    label = literal(image_caption(image) if alt is None else alt)
    target = "" if link is None else "|link=" + link
    # Inline icons must never be a PageImages thumbnail.
    exclusion = "" if page_image else "|class=notpageimage"
    # Use the original, never a resized thumbnail.
    return (
        f'<span class="{css_class}" style="display:inline-block;line-height:0;image-rendering:pixelated;'
        f'zoom:calc({scale} / {pixels["source_scale"]});">'
        f'[[{image["file_title"]}|{pixels["width"]}px{target}|alt={label}{exclusion}|{label}]]</span>'
    )


def crop_text(row):
    source = row.get("cropped_from")
    if not source:
        return ""
    scale = source["pixel_art"]["source_scale"]
    return (f'; transparent margins cropped from {literal(source["file_title"])} (SHA-256 {source["sha256"]}, '
            f'{source["pixel_art"]["width"]} x {source["pixel_art"]["height"]}) at native offset '
            f'{source["left"] // scale}, {source["top"] // scale}')


def image_caption(image):
    caption = image["caption"]
    caption = caption.replace(" in-game sprite, shown in a representative frame.", ".")
    caption = caption.replace(" representative nature tile, without environment-specific tinting.", " (without terrain tint).")
    caption = caption.replace("; a representative shape assembled from the game's tree sprites.", "; shape varies.")
    return {
        "nature-6-illustration": "Brambles ground tile, not a complete mature specimen.",
        "nature-13-illustration": "Rift Vine branch detail.",
    }.get(image["id"], caption)


def illustration_markup(image, width=224, caption=None, marker=True, page_image=True):
    text = span(illustration_fragment(image)) if marker else ""
    if image["rights_status"] == "approved":
        label = image_caption(image) if caption is None else caption
        return (text + "\n" + scroll_open(label, "pixel-art-figure")
                + pixel_image(image, width=width, alt=label, page_image=page_image) + "</div>\n"
                + '<div class="pixel-art-caption">' + literal(label) + "</div>\n")
    return text + "\n"


def icon(identity, images, entities, locations):
    image = image_for(identity, images)
    if image is None:
        return ""
    return pixel_image(image, 32, 32, locations[identity], entities[identity]["name"])


def item_reference(identity, locations, quantity=None):
    return "{{Item|" + locations[identity] + ("" if quantity is None else "|quantity=" + str(quantity)) + "}}"


def quantities(items, images, entities, locations):
    return "<br />".join(
        item_reference(row["item"], locations, row["quantity"])
        for row in sorted(items, key=lambda row: row["item"])
    ) or "No item inputs"


def profile_value(key, value, entities, locations):
    if key in {"damage-class-id", "ranged-damage-class-id"} and type(value) is int:
        identity = f"damage-class-{value}"
        if identity in entities and entities[identity]["category"] == "damage_class":
            return entity_link(identity, entities, locations)
        return "Damage type not identified"
    if value is None or type(value) is bool:
        return known(value)
    if key in PERCENT_PROPERTIES:
        return literal(decimal_text(Decimal(str(value)) * 100)) + "%"
    if key in AP_PROPERTIES:
        return known(value) + " [[Action points|AP]]"
    if key == "initial-weight":
        amount = Decimal(str(value))
        if 0 < abs(amount) < 1:
            return literal(decimal_text(amount * 1000)) + " g"
        return literal(decimal_text(amount)) + " kg"
    if key in {"initial-price", "value"}:
        return base_value_text(value)
    if key == "inventory-slots-added":
        return "+" + known(value) + " inventory slots"
    if key == "tile-range":
        return known(value) + " tiles"
    if key == "extra-damage":
        amount = Decimal(str(value))
        low = int(amount)
        high = int(((amount - low) * 10).to_integral_value())
        if low < 0 or high < low:
            raise DataError("ammunition bonus must encode an ordered nonnegative range")
        return known(low) if low == high else known(low) + "-" + known(high)
    return known(value)


def decimal_text(value):
    return format(value, "f").rstrip("0").rstrip(".") if "." in format(value, "f") else format(value, "f")


PERCENT_FACTS = {"rain-min-power", "rain-max-power", "temperature-smoothing"}


def fact_value(fact):
    if fact["id"] in PERCENT_FACTS:
        return known(Decimal(str(fact["value"])) * 100) + "%"
    if fact["property"].endswith("(%)"):
        return known(fact["value"]) + "%"
    return known(fact["value"])


PERCENT_PROPERTIES = {
    "awareness-chance", "block-chance", "break-chance", "dodge-chance", "idle-move-chance",
    "opportunity-chance", "satiation-gain", "sickness-risk", "spark-chance",
    "stone-spark-chance", "tinder-bonus", "waterproof", "insulation",
}
AP_PROPERTIES = {"craft-ap-cost", "item-ap-cost", "maximum-ap", "melee-ap-cost", "ranged-ap-cost", "equip-ap-cost"}

PROPERTY_LABELS = {
    "damage-class-id": "Damage type", "ranged-damage-class-id": "Ranged damage type",
    "initial-price": "Value", "value": "Value", "initial-weight": "Base weight",
    "awareness-chance": "Targeting chance", "awareness-distance": "Targeting distance",
    "durability-max": "Durability", "being-armor": "Armor", "item-armor": "Armor",
    "insulation": "Insulation", "waterproof": "Waterproofing", "satiation-gain": "Satiation gain",
    "extra-damage": "Bonus damage per attack cell",
}
LEGACY_PROPERTIES = {
    "weight": "initial-weight", "stacklimit": "stack-limit", "durabilitymax": "durability-max",
    "apcost": "item-ap-cost", "armor": "being-armor", "apmax": "maximum-ap", "attackcost": "melee-ap-cost",
}
PAIRED_PROPERTIES = (
    ("hp-grid-width", "hp-grid-height", "HP grid", " x "),
    ("melee-pattern-min", "melee-pattern-max", "Potential melee damage", " to "),
    ("ranged-pattern-min", "ranged-pattern-max", "Potential ranged damage", " to "),
    ("terrain-height-min", "terrain-height-max", "Growth height range", " to "),
    ("storage-grid-width", "storage-grid-height", "Separate storage grid (columns x rows)", " x "),
)


def price_text(price, images=None):
    if price is None:
        return "Unknown"
    amount = Decimal(str(price["value"]))
    if not amount.is_finite() or amount < 0:
        raise DataError("price must be a finite nonnegative amount")
    with localcontext() as context:
        context.prec = max(28, len(amount.as_tuple().digits) + 3)
        copper = amount * 100
    if copper != copper.to_integral_value():
        raise DataError("price has sub-copper precision; an explicit display policy is required")
    if copper > MAX_COPPER:
        raise DataError(f"price exceeds the Coins limit of {MAX_COPPER} copper")
    return "{{Coins|" + str(int(copper)) + "}}"


def base_value_text(value):
    """Show a base value in coins; a fraction of a copper is shown as decimal copper, not as a bulk price."""
    amount = Decimal(str(value))
    if not amount.is_finite() or amount < 0:
        raise DataError("base value must be a finite nonnegative amount")
    if (Fraction(amount) * 100).denominator == 1:
        return price_text({"value": amount})
    return literal(decimal_text(amount * 100)) + " copper"


def recipe_profile_values(profile, recipes, constructions=()):
    if not profile["context"].startswith("Literal initializer values."):
        return {}
    matches = [{
        "confidence": entry["confidence"], "evidence": entry["evidence"],
        "cost": entry["details"]["cost"], "quantity": output["quantity"], "construction": False,
    } for entry in recipes for output in entry["details"]["outputs"] if output["item"] == profile["entity"]]
    matches.extend({
        "confidence": recipe["confidence"], "evidence": recipe["evidence"],
        "cost": {"amount": recipe["base_ap_cost"], "unit": "base AP"},
        "quantity": recipe["result"]["quantity"], "construction": True,
    } for recipe in constructions if recipe["owner_item"] == profile["entity"])
    if not matches:
        return {}

    def traces(references, field):
        return {
            (reference["source"], reference["section"])
            for reference in references if field in reference["key"].replace(".", "/").split("/")
        }

    folded = {}
    for key, field in (("craft-ap-cost", "craftCost"), ("craft-yield", "craftReturn")):
        value = profile["values"].get(key)
        if type(value) not in (int, float):
            continue
        if any(
            (entry["confidence"] != profile["confidence"] and not (
                entry["construction"] and entry["confidence"] == "observed" and profile["confidence"] == "inferred"))
            or not traces(profile["evidence"], field) & traces(entry["evidence"], field)
            for entry in matches
        ):
            continue
        if key == "craft-ap-cost":
            costs = [entry["cost"] for entry in matches]
            if all(cost is not None and cost["unit"] == "base AP" and cost["amount"] == value for cost in costs):
                folded[key] = costs[0]["amount"]
        else:
            quantities = [entry["quantity"] for entry in matches]
            if all(quantity == value for quantity in quantities):
                folded[key] = quantities[0]
    return folded


def stat_table(facts, profiles, properties, entities, locations, price_item=None, price=None, coin=None, recipes=(), images=(), grids=(), constructions=(), armor_guide=False, chop_guide=False):
    if not facts and not profiles:
        return ""
    rows = []
    coalesced = set()
    markers = "".join(anchor("profile", profile["id"]) for profile in profiles)
    show_base_value = False
    has_final_value = any("value" in profile["values"] for profile in profiles)
    grid_properties = set()
    for grid in grids:
        if grid["kind"] == "health":
            grid_properties.update({"hp-grid-width", "hp-grid-height", "being-armor"})
        else:
            grid_properties.update({f'{grid["kind"]}-pattern-min', f'{grid["kind"]}-pattern-max'})
    for profile in profiles:
        values = profile["values"]
        folded = recipe_profile_values(profile, recipes, constructions)
        scope = "Potential" if any(key.endswith("-pattern-min") for key in values) else "Base"
        paired = set(grid_properties)
        for low, high, label, separator in PAIRED_PROPERTIES:
            if low in values and high in values and low not in grid_properties:
                paired.update([low, high])
                rows.append([literal(label), known(values[low]) + separator + known(values[high]), scope])
        for key, value in sorted(values.items()):
            if key == "being-armor" and key in grid_properties:
                for fact in facts:
                    if fact["id"] == profile["entity"] + "-base-armor" and fact["value"] == value:
                        markers += anchor("fact", fact["id"])
                        coalesced.add(fact["id"])
            if key in paired or key in folded:
                continue
            if coin is not None and key in {"initial-price", "initial-weight", "stack-limit"}:
                continue
            if key == "initial-price" and (has_final_value or price is not None):
                continue
            if key in {"initial-price", "value"}:
                show_base_value = True
            extra = ""
            for fact in facts:
                field = fact["id"].removeprefix(profile["entity"] + "-base-")
                if (
                    fact["id"].startswith(profile["entity"] + "-base-")
                    and LEGACY_PROPERTIES.get(field) == key and fact["value"] == value
                    and type(fact["value"]) in {int, float} and type(value) in {int, float}
                    and fact["confidence"] == "inferred"
                ):
                    extra += anchor("fact", fact["id"])
                    coalesced.add(fact["id"])
            label = PROPERTY_LABELS.get(key, properties[key]["label"])
            if key == "damage-class-id" and entities[profile["entity"]]["category"] == "being":
                label = "Melee damage type"
            unit = properties[key]["unit"]
            if unit in {"XP", "items", "cells", "normalized height"}:
                label += f" ({unit})"
            rows.append([extra + literal(label), profile_value(key, value, entities, locations),
                         "While equipped" if key == "inventory-slots-added" else scope])
    for fact in sorted(facts, key=lambda row: row["id"]):
        if fact["id"] == "area-seed-ceiling":
            markers += anchor("fact", fact["id"])
            continue
        if fact["id"] not in coalesced:
            is_skill = any(e["category"] == "skill" and e["name"] == fact["entity"] for e in entities.values())
            note = ("Per rank." if "per rank" in fact["property"].lower() else "Base or milestone effect.") if is_skill else fact["description"]
            label = "Temperature adjustment per turn" if fact["id"] == "temperature-smoothing" else fact["property"]
            if fact["id"] == "rain-min-power":
                note = "Lower bound of active rain intensity."
            rows.append([
                anchor("fact", fact["id"]) + literal(label),
                fact_value(fact), literal(note),
            ])
    notes = []
    keys = {key for profile in profiles for key in profile["values"]}
    if coin is None and "initial-weight" in keys:
        notes.append("Base weight is before crafting adjustments; final weight may differ.")
    if show_base_value:
        notes.append(VALUE_NOTE)
    if "hp-grid-width" in keys and "hp-grid-width" not in grid_properties:
        notes.append("Grid dimensions are not a stated maximum HP total.")
    if "awareness-chance" in keys:
        notes.append("[[Bestiary#Aggression_rules|Faction and targeting rules]] also affect aggression.")
    if any(key.endswith("-pattern-min") for key in keys - grid_properties):
        notes.append("Potential damage is before target overlap, armor, and modifiers; it is not guaranteed damage per hit.")
    if "extra-damage" in keys:
        notes.append("[[Health and armor|How ammunition bonus rolls modify an attack pattern]].")
    if "item-armor" in keys and armor_guide:
        notes.append("[[Armor points|How equipment armor becomes armor layers in combat]].")
    if "chopping-capability" in keys and chop_guide:
        notes.append("[[Tree health and chopping|How chopping strength changes the AP cost of chopping]].")
    if "inventory-slots-added" in keys:
        notes.append(CAPACITY_NOTE + " [[Items#Capacity-granting_equipment|Compare capacity-granting equipment]].")
    return "\n== Stats ==\n" + markers + "\n" + table(["Detail", "Value", "Applies to / notes"], rows) + " ".join(notes) + "\n"


def health_armor_icon(armor, images):
    image = next((row for row in images if row.get("health_armor") == armor), None)
    if image is None or image["rights_status"] != "approved":
        raise DataError(f"health armor {armor}: an approved shield illustration is required")
    name = HEALTH_ARMOR_ICONS[armor][1].lower()
    label = f'1 HP, {armor} armor {"layer" if armor == 1 else "layers"} ({name} shield)'
    return pixel_image(image, 32, 32, alt=label, css_class="health-armor-icon")


def health_armor_legend(images):
    return "\n== Shield legend ==\n" + table(["Shield", "Armor on one HP cell"], [
        [health_armor_icon(armor, images),
         f'{name} shield: {armor} armor {"layer" if armor == 1 else "layers"}']
        for armor, (_, name) in HEALTH_ARMOR_ICONS.items()
    ])


def cell_grid(grid, entity_category, images=()):
    health = grid["kind"] == "health"
    label = "Base health" if health else ("Ranged attack" if grid["kind"] == "ranged" else (
        "Melee attack" if entity_category == "being" else "Attack pattern"))
    text = "\n" + anchor("grid", grid["id"]) + f"\n== {label} ==\n"
    template = "Health grid" if health else "Attack grid"
    return text + "{{" + template + "|" + grid_argument(grid) + ("" if health else "|label=" + label) + "}}\n"


def recipe_groups(entries):
    grouped = {}
    for entry in entries:
        details = entry["details"]
        key = json.dumps({
            "inputs": sorted(details["inputs"], key=lambda row: row["item"]),
            "outputs": sorted(details["outputs"], key=lambda row: row["item"]),
            "cost": details["cost"], "conditions": entry["conditions"], "summary": entry["summary"],
        }, sort_keys=True, separators=(",", ":"))
        grouped.setdefault(key, []).append(entry)
    return list(grouped.values())


def shared_field(entries, getter):
    values = [getter(entry) for entry in entries]
    return all(value == values[0] for value in values), values[0]


def row_template(name, arguments):
    return "{{" + name + "\n" + "\n".join("|" + key + "=" + value for key, value in arguments.items()) + "\n}}\n"


def vendor_price(details):
    value, currency = details["price"], details["currency"]
    if value is None:
        return "Unknown"
    if currency in {"copper", "silver", "gold"}:
        return price_text({"value": Decimal(str(value)) * {"copper": Decimal("0.01"), "silver": 1, "gold": 10}[currency]})
    return known(value) + " " + known(currency)


def offer_view(view, item, content, page=True):
    return selective_view(filtered_row(content, "item", [item]), view, page=page)


def merchant_table(entries, images, entities, locations, standard_prices=False, standard_stock=False, story_spoiler=False, location_page=None, location_guides=()):
    """Header and notes are page-only. Item pages build one seller table from the offers (seller link),
    location and availability views, plus offer-quantity and offer-price where the merchant records them.
    A reviewed location naming one of its related guides links that guide instead of the NPC's section."""
    headers = ["Seller", "Item"]
    columns = []
    notes = ["<noinclude>[[:Category:Merchants#Trading_rules|Shared trading rules]]</noinclude>"] if standard_stock else []
    unknown = []
    has_vendor_prices = any(entry["details"]["price"] is not None for entry in entries)
    for field, label in (("quantity", "Quantity"), ("price", "Unit price"), ("currency", "Currency")):
        if field == "currency" and standard_prices:
            continue
        if field == "price" and standard_prices or any(entry["details"][field] is not None for entry in entries):
            headers.append(label)
            columns.append(field)
        elif field != "currency" and not (field == "quantity" and standard_stock):
            unknown.append(label.lower())
    if unknown:
        notes.append(" and ".join(unknown).capitalize() + ": Unknown.")
    same_location, location = shared_field(entries, lambda entry: entry["details"]["location"])
    if location_page is not None or same_location:
        guides = {guide: guide for guide in location_guides}
        if location_page is None:
            place = known(location)
        elif location_guide(location, location_guides):
            place = linked_prose(location, guides)
        else:
            place = f"[[{location_page}#Location_and_access|{literal(location) if location else 'Location and access'}]]"
        notes.append("Location: " + selective_view(place, "location") + ".")
    else:
        headers.append("Location")
        columns.append("location")
    same_conditions, conditions = shared_field(entries, lambda entry: entry["conditions"])
    if same_conditions:
        note = literal(conditions) if conditions else ""
        if note and story_spoiler:
            note = ('<div class="mw-collapsible mw-collapsed">' "'''[[Quests and journal|Story availability (spoilers)]].'''"
                    '<div class="mw-collapsible-content">' + note + "</div></div>")
        notes.append(selective_view(note, "availability"))
    else:
        headers.append("Conditions")
        columns.append("conditions")
    rows = []
    for entry in entries:
        details = entry["details"]
        merchant, item = details["merchant"], locations[details["item"]]
        anchor = entry.get("anchor") or titled("offer", item)
        arguments = {
            "anchors": "<noinclude>" + span(anchor) + "</noinclude>",
            "seller": offer_view("offers", item, f'[[{locations[merchant]}#{anchor}|{literal(entities[merchant]["name"])}]]'),
            "item": item,
        }
        for field in columns:
            if field == "price" and standard_prices and details["price"] is None:
                arguments["price"] = "<noinclude>{{:" + item + "}}</noinclude>" + (
                    offer_view("offer-price", item, f"[[{item}#price|Standard item price]]", page=False) if has_vendor_prices else "")
            elif field == "price":
                arguments["price"] = offer_view("offer-price", item, vendor_price(details) if standard_prices else known(details["price"]))
            elif field == "quantity":
                arguments["quantity"] = offer_view("offer-quantity", item, known(details["quantity"]))
            elif field == "currency":
                arguments["currency"] = known(details["currency"])
            else:
                value = details["location"] if field == "location" else entry["conditions"]
                arguments[field] = offer_view("location" if field == "location" else "availability", item, known(value))
        rows.append(row_template("Ware row", arguments))
    return "\n== Wares ==\n" + "\n\n".join(notes) + "\n\n" + html_table(headers, rows) + "\n"


def seller_table(offers, stock, title):
    """One Buying table for an item page: a row per seller, every cell transcluded from that merchant's views."""
    quantity = any(entry["details"]["quantity"] is not None for entry in offers)
    vendor = any(entry["details"]["price"] is not None for entry in offers)
    headers = ["Seller", *(["Quantity"] if quantity else []), *(["Unit price"] if vendor else []), "Location", "Availability"]
    rows = []
    for owner in sorted(stock):
        def view(name):
            return "{{:" + owner + "|view=" + name + "|item=" + title + "}}"
        has = {field: any(entry["details"][field] is not None for entry in stock[owner]) for field in ("quantity", "price")}
        rows.append(html_row([
            view("offers"), *([view("offer-quantity") if has["quantity"] else "Unknown"] if quantity else []),
            *([view("offer-price") if has["price"] else f"[[{title}#price|Standard item price]]"] if vendor else []),
            view("location"), view("availability"),
        ]))
    return html_table(headers, rows)


def recipe_table(entries, stations, images, entities, locations):
    groups = recipe_groups(entries)
    headers = ["Ingredients", "Output", "Crafting method", "Base cost", "Conditions"]
    rows = []
    for group in groups:
        first = group[0]
        details = first["details"]
        links = set()
        for entry in group:
            method = entry["details"]["station"]
            station = stations.get(method)
            links.add(f'[[{station["title"]}]]' if station else literal(method))
        arguments = {
            "anchors": "".join(span(entry["anchor"]) for entry in group),
            "ingredients": quantities(details["inputs"], images, entities, locations),
            "output": quantities(details["outputs"], images, entities, locations),
            "methods": " &middot; ".join(sorted(links)),
        }
        cost = details["cost"]
        if cost is not None:
            arguments["ap" if cost["unit"] == "base AP" else "cost"] = (
                known(cost["amount"]) + ("" if cost["unit"] == "base AP" else " " + literal(cost["unit"])))
        arguments["conditions"] = known(first["conditions"])
        station_ids = [stations[entry["details"]["station"]]["id"] for entry in group if entry["details"]["station"] in stations]
        rows.append(selective_view(filtered_row(row_template("Recipe row", arguments), "station", station_ids), "recipes"))
    return "\n=== Recipes ===\nSkills and stations can reduce AP or ingredient costs.\n\n" + html_table(headers, rows)


def construction_table(recipe, images, entities, locations, anchor_id):
    arguments = {
        "anchors": span(anchor_id),
        "ingredients": quantities(recipe["inputs"], images, entities, locations),
        "output": known(recipe["result"]["quantity"]) + " in-place completion<br />" + literal(recipe["result"]["description"]),
        "methods": f'[[{recipe["station_title"]}]]',
        "ap": known(recipe["base_ap_cost"]),
        "conditions": literal(recipe["condition"]),
    }
    row = selective_view(filtered_row(row_template("Recipe row", arguments), "station", [recipe["station_id"]]), "recipes")
    return "\n=== Recipes ===\n" + html_table(["Ingredients", "Output", "Crafting method", "Base cost", "Conditions"], [row])


# Loot and acquisition rows share fixed columns; each row is a "loot" view, so item pages write one header.
LOOT_HEADERS = ["Source", "Item", "Quantity", "Conditional probability", "Conditions and notes"]
LOOT_ITEM_HEADERS = [heading for heading in LOOT_HEADERS if heading != "Item"]
LOOT_QUANTITY_NOTE = "Quantities within a range are not necessarily equally likely."


def loot_row(anchor, owner, item, quantity, probability, notes, selector, item_cell=True):
    # Item cells are owner-only; item pages name their own item.
    cells = [f'<noinclude>{span(anchor)}</noinclude>[[{owner}#{anchor}|{literal(owner)}]]',
             *([item] if item_cell else []), quantity, probability, notes]
    return selective_view(filtered_row(html_row(cells, (1,) if item_cell else ()), "item", [selector]), "loot")


def loot_rows(entries, locations, owner, item_cell=True):
    rows = []
    for entry in entries:
        details = entry["details"]
        chance = "Unknown" if details["probability"] is None else known(Decimal(str(details["probability"])) * 100) + "%"
        if details["weight"] is not None:
            chance += "<br />Selection weight " + known(details["weight"]) + " (not a percentage)"
        if details["rolls"] is not None:
            chance += "<br />Rolls: " + count_range(details["rolls"])
        outcome = details["outcome"]
        rows.append(loot_row(
            entry["anchor"], owner, item_reference(outcome, locations) if outcome else "No items",
            count_range(details["quantity"]), chance,
            "<br />".join(literal(text) for text in (entry["summary"], entry["conditions"]) if text),
            locations[outcome] if outcome else "empty", item_cell))
    return rows


def loot_table(entries, images, entities, locations, owner):
    return "\n== Loot ==\n" + LOOT_QUANTITY_NOTE + "\n\n" + html_table(LOOT_HEADERS, loot_rows(entries, locations, owner)) + "\n"


def acquisition_probability(row):
    probability = row["probability"]
    if probability is None:
        return "Unknown. " + literal(row["odds_note"])
    chance = Fraction(probability["numerator"], probability["denominator"])
    denominator = chance.denominator
    for prime in (2, 5):
        while denominator % prime == 0:
            denominator //= prime
    if denominator == 1:
        with localcontext() as context:
            context.prec = 80
            value = known(Decimal(chance.numerator) * 100 / Decimal(chance.denominator)) + "%"
    else:
        value = known(chance.numerator) + "/" + known(chance.denominator)
    return value + "<br />" + literal(probability["scope"]) + (
        "<br />" + literal(row["odds_note"]) if row.get("odds_note") else "")


def acquisition_table(source, images, entities, locations):
    anchors = acquisition_fragments(source, locations)
    rows = [loot_row(anchors[row["id"]], source["title"], item_reference(row["item"], locations),
                     count_range(row["quantity"]), acquisition_probability(row), literal(row["condition"]),
                     locations[row["item"]]) for row in source["rows"]]
    return "\n== Contents and acquisition ==\n" + html_table(LOOT_HEADERS, rows) + "\n"


def acquisition_pool_table(pool, owner, entities, locations, categories):
    def item_view(single, listing=""):
        return "{{#if:{{{item|}}}|" + single + "|" + listing + "}}"

    rows = []
    reference = f'[[{owner}#pool-{pool["id"]}|{literal(pool["title"])}]] (eligible)'
    for identity in sorted(pool["eligible_item_ids"], key=lambda identity: (entities[identity]["name"], identity)):
        item = entity_link(identity, entities, locations)
        if identity in pool["item_conditions"]:
            item += f' [[{owner}#{titled("treasure-condition", locations[identity])}|Story condition]].'
        category = categories.get(identity)
        listing = item + "</td><td>" + (f'[[:Category:{category}|{category}]]' if category else "Item")
        row = item_view('<span class="treasure-pool-reference">', "<tr><td>")
        row += span(titled("pool-item-" + pool["id"], locations[identity])) + item_view(reference, listing)
        row += item_view("</span>", "</td></tr>") + "\n"
        rows.append(filtered_row(row, "item", [locations[identity]]))
    heading = f'<includeonly>[[{owner}#pool-{pool["id"]}|{literal(pool["title"])}]] &mdash; rules and value budget.</includeonly>\n'
    heading += scroll_open() + '<table class="wikitable">\n<tr><th scope="col">Item</th><th scope="col">Category</th></tr>\n'
    content = item_view("", heading) + "".join(rows) + item_view("", "</table>\n</div>\n")
    return selective_view(filtered_row(filtered_row(content, "item", [locations[identity] for identity in pool["eligible_item_ids"]]),
                                       "pool", [pool["id"]]), "pool")


CAPACITY_NOTE = (
    "Equipped items add storage cells, not weight allowance. Each has a rectangular storage grid. "
    "Replacing an item replaces its capacity bonus; the bonuses do not stack in the same slot."
)


def capacity_table(members, details, catalog, entities, locations, markers=None):
    profiles = {row["entity"]: row["values"] for row in details["profiles"] if "inventory-slots-added" in row["values"]}
    slots = {identity: row["title"] for row in catalog.get("taxonomy", {}).get("tags", [])
             if "Equipment by slot" in row.get("parents", []) for identity in row["members"]}
    rows = sorted(set(members) & profiles.keys(), key=lambda i: (float(profiles[i]["inventory-slots-added"]), entities[i]["name"]))
    ks = [k for k in [*CAPACITY_KINDS.values(), "Clothing"] if any(capacity_kind(slots[i]) == k for i in rows)]
    return "".join(("" if len(ks) < 2 else f"\n'''{k}'''\n") + table(
        ["Equipment", "Equipped slot", "Inventory slots added", "Storage grid (columns x rows)"], [[
            ("".join(map(span, sorted(markers.get(locations[i], [])))) if markers else "")
            + item_reference(i, locations),
            f'[[:Category:{slots[i]}|{slots[i]}]]',
            profile_value("inventory-slots-added", profiles[i]["inventory-slots-added"], entities, locations),
            known(profiles[i]["storage-grid-width"]) + " x " + known(profiles[i]["storage-grid-height"]),
        ] for i in rows if capacity_kind(slots[i]) == k]) for k in ks)


def armor_table(details, catalog, entities, locations):
    profiles = {row["entity"]: row["values"] for row in details["profiles"] if "item-armor" in row["values"]}
    slots = {identity: row["title"] for row in catalog.get("taxonomy", {}).get("tags", [])
             if "Equipment by slot" in row.get("parents", []) for identity in row["members"]}
    equipped = sorted((identity for identity in profiles if identity in slots and identity in locations),
                      key=lambda identity: (-Decimal(str(profiles[identity]["item-armor"])), entities[identity]["name"]))
    if not equipped:
        return ""
    return "\n== Armor by item ==\nArmor added by each undamaged item. Damaged items add proportionally less.\n" + table(
        ["Equipment", "Equipped slot", "Armor", "Max durability"], [
            [
                item_reference(identity, locations),
                f'[[:Category:{slots[identity]}|{slots[identity]}]]',
                profile_value("item-armor", profiles[identity]["item-armor"], entities, locations),
                profile_value("durability-max", profiles[identity].get("durability-max"), entities, locations),
            ]
            for identity in equipped
        ])


CHOP_COST_CAPS = (("Willow", Decimal("32")), ("Cypress", Decimal("38.4")), ("Trollgnarl", Decimal("64")))
MAX_CHOP_AP = Decimal("8")


def chop_cost(cap, strength):
    steps = (cap / strength * 5).quantize(Decimal("1"), rounding=ROUND_HALF_UP)
    return max(steps / 5, Decimal("0.2"))


def chopping_table(details, entities, locations):
    profiles = {row["entity"]: row["values"]["chopping-capability"] for row in details["profiles"]
                if "chopping-capability" in row["values"]}
    tools = sorted((identity for identity in profiles if identity in locations),
                   key=lambda identity: (-Decimal(str(profiles[identity])), entities[identity]["name"]))
    if not tools:
        return ""

    def cost(cap, identity):
        value = chop_cost(cap, Decimal(str(profiles[identity])))
        text = literal(decimal_text(value) + " AP")
        return text if value <= MAX_CHOP_AP else text + " (too high)"

    return (
        "\n== Tools by chopping strength ==\n"
        "Every chopping tool, strongest first. The cost columns show the most a single fresh part can cost "
        "after the 32 AP cap and the species multiplier, divided by the tool and rounded to the nearest 0.2 AP. "
        "A cost above the 8 AP maximum is refused; pick a smaller or drier part instead, as those cost less. "
        "For what chopping yields, see [[Tree and shrub harvesting]].\n"
        + table(["Tool", "Chopping strength", *(f"Hardest {name} cut" for name, _ in CHOP_COST_CAPS)], [
            [
                item_reference(identity, locations),
                profile_value("chopping-capability", profiles[identity], entities, locations),
                *(cost(cap, identity) for _, cap in CHOP_COST_CAPS),
            ]
            for identity in tools
        ])
    )


def ingredient_table(method, ingredients, entities, locations):
    return html_table(["Ingredient", "Documented sources"], [
        html_row([item_reference(identity, locations), " &middot; ".join(
            f"[[{target}|{literal(label)}]]" for target, label in sorted(ingredients[identity][method])
        )])
        for identity in sorted(ingredients, key=lambda identity: (entities[identity]["name"], identity))
        if method in ingredients[identity]
    ])


def evidence_text(references):
    return "<br />".join(
        f'[[Source provenance#{row["source"]}|{row["source"]}]] / {literal(row["section"])} / {literal(row["key"])}'
        for row in sorted(references, key=lambda row: (row["source"], row["section"], row["key"]))
    )


def audit_report(data, catalog=None, details=None):
    """Render provenance for local review, outside the publishable page mapping."""
    catalog = default_catalog(data) if catalog is None else catalog
    locations = page_locations(data, catalog)
    return source_page(data, catalog, empty_details() if details is None else details, locations,
                       fact_owners(data, locations),
                       entry_owners(data, locations, entry_relations(data, catalog), catalog))


def source_page(data, catalog, details, locations, facts, entries):
    """Internal audit report; never include this ledger in the publication."""
    lines = [
        "Technical evidence, identifiers, and methodology are kept here rather than repeated on gameplay pages.",
        "The linked gameplay page is the editable owner of its values or prose; this register does not duplicate them.",
        "Source files and game assets are not distributed with the repository.",
        "", "[[Research policy]] | [[Evidence and spoilers]] | [[Main Page]]",
        "", "== Build identification ==",
        "[[Game mechanics#Version|The installed build]] is confirmed by the wiki operator and corroborated by the menu-label trace below. Its release status is a user report from the operator, not an independent check of all published releases."
        if data["game"]["build"] is not None else "The installed build is not identified in this dataset.",
        "", "== Source files ==",
        table(["Source", "Installation-relative path", "SHA-256", "Build"], [
            [f'<span id="{row["id"]}"></span>' + literal(row["id"]), literal(row["path"].replace("\\", "/")),
             literal(row["sha256"]), known(row["build"])]
            for row in sorted(data["sources"], key=lambda row: row["id"])
        ]),
        "", "Confidence labels describe the evidence, not a guarantee of current gameplay: observed means seen in the cited source; inferred means an interpretation needing confirmation; localization-described means described rather than runtime-tested.",
    ]
    shown = entry_fragments([display_entry(row, catalog) for row in data.get("entries", [])], entries, locations,
                            catalog.get("construction_recipes", []))
    groups = [
        ("Entity identities", data["entities"], lambda row: locations[row["id"]]),
        ("Numeric facts", data["facts"], lambda row: facts[row["id"]] + "#" + fragment("fact", row["id"])),
        ("Research records", data.get("entries", []), lambda row: entries[row["id"]] + "#" + shown[row["id"]]),
        ("Profiles", details["profiles"], lambda row: locations[row["entity"]] + "#" + fragment("profile", row["id"])),
    ]
    for heading, records, target in groups:
        lines.extend(["", f"== {heading} ==", table(["Record", "Editable owner", "Confidence", "Evidence"], [
            [literal(row["id"]), f'[[{target(row)}|{literal(target(row).split("#")[0])}]]',
             literal(row["confidence"]), evidence_text(row["evidence"])]
            for row in sorted(records, key=lambda row: row["id"])
        ])])
    supplements = [row for row in catalog.get("entry_display", []) if "evidence" in row]
    if supplements:
        lines.extend(["", "== Editorial entry evidence ==",
                      "These reviewed additions support the current reader wording without replacing the historical research references.",
                      table(["Record", "Editable owner", "Confidence", "Evidence"], [
                          [literal(row["entry"]), f'[[{entries[row["entry"]]}#{shown[row["entry"]]}|{literal(entries[row["entry"]])}]]',
                           literal(row["confidence"]), evidence_text(row["evidence"])]
                          for row in sorted(supplements, key=lambda row: row["entry"])
                      ])])
    if catalog.get("merchant_profiles"):
        lines.extend(["", "== Merchant availability evidence ==", table(["Editable owner", "Confidence", "Evidence"], [
            [f'[[{locations[row["entity"]]}#Wares|{literal(locations[row["entity"]])}]]',
             literal(row["confidence"]), evidence_text(row["evidence"])]
            for row in sorted(catalog["merchant_profiles"], key=lambda row: row["entity"])
        ])])
    npc_locations = [row for row in catalog["classifications"] if "location" in row]
    if npc_locations:
        lines.extend(["", "== NPC location evidence ==", table(["Editable owner", "Confidence", "Evidence"], [
            [f'[[{locations[row["entity"]]}#Location_and_access|{literal(locations[row["entity"]])}]]',
             literal(row["location"]["confidence"]), evidence_text(row["location"]["evidence"])]
            for row in sorted(npc_locations, key=lambda row: row["entity"])
        ])])
    dialogue = [(row["entity"], topic) for row in catalog["classifications"] for topic in row.get("dialogue", [])]
    if dialogue:
        lines.extend(["", "== NPC dialogue evidence ==", table(["Editable owner", "Topic", "Confidence", "Evidence"], [
            [f'[[{locations[identity]}#dialogue-{topic["id"]}|{literal(locations[identity])}]]',
             literal(topic["title"]), literal(topic["confidence"]), evidence_text(topic["evidence"])]
            for identity, topic in dialogue
        ])])
    abilities = [row for row in catalog["classifications"] if "ability" in row]
    if abilities:
        lines.extend(["", "== Being ability evidence ==", table(["Editable owner", "Confidence", "Evidence"], [
            [f'[[{locations[row["entity"]]}#{row["ability"]["title"].replace(" ", "_")}|{literal(locations[row["entity"]])}]]',
             literal(row["ability"]["confidence"]), evidence_text(row["ability"]["evidence"])]
            for row in sorted(abilities, key=lambda row: row["entity"])
        ])])
    lines.extend(["", "== Property definitions ==", table(["Property", "Label", "Unit", "Interpretation"], [
        [literal(row["id"]), literal(row["label"]), known(row["unit"]), literal(row["description"])]
        for row in sorted(details["properties"], key=lambda row: row["id"])
    ])])
    lines.extend(["", "== Profile methodology ==", table(["Profile", "Scope"], [
        [literal(row["id"]), literal(row["context"])] for row in sorted(details["profiles"], key=lambda row: row["id"])
    ])])
    if details.get("grids"):
        lines.extend(["", "== Grid evidence ==", table(["Grid owner", "Confidence", "Evidence", "Scope"], [
            [f'[[{locations[grid["entity"]]}#{fragment("grid", grid["id"])}|{literal(locations[grid["entity"]])}]]',
             literal(grid["confidence"]), evidence_text(grid["evidence"]), literal(grid["context"])]
            for grid in sorted(details["grids"], key=lambda row: row["id"])
        ])])
    lines.extend(["", "== Classification evidence ==", table(["Character", "Grouping", "Confidence", "Evidence", "Interpretation"], [
        [f'[[{locations[row["entity"]]}]]', literal(row["kind"]), literal(row["confidence"]), evidence_text(row["evidence"]), literal(row["note"])]
        for row in sorted(catalog["classifications"], key=lambda row: row["entity"])
    ])])
    if "aggression" in catalog:
        lines.extend(["", "== Aggression faction evidence ==",
                      "Mechanical team membership and target-acquisition rules are source-traced, not runtime-playtested. Faction names are editorial labels.",
                      table(["Faction / editable owner", "Team", "Confidence", "Evidence"], [
                          [f'[[:Category:{row["title"]}|{row["title"]}]]', known(row["id"]),
                           literal(row["confidence"]), evidence_text(row["evidence"])]
                          for row in sorted(catalog["aggression"]["factions"], key=lambda row: row["id"])
                      ]),
                      "[[Bestiary#Aggression_rules|Shared aggression rules]]: " + evidence_text(catalog["aggression"]["evidence"])])
    if "taxonomy" in catalog:
        lines.extend(["", "== Browsing categories ==",
                      "Categories are editorial navigation based on reviewed names, profiles, recipes and operator identifications, not an in-game biological classification. Cross-tags link to the same editable article; they do not create another copy of its facts.",
                      "Former creature appearance groups remain secondary navigation, not aggression factions. Scaalmyr includes Sceetler and Scaal; Aquatic creatures labels Mudfin and Razorfin, not a fish classification. Nightmare's Bugs cross-tag describes appearance, not targeting behavior. NPC separation is unchanged.",
                      "Rodents groups Mirk Runner and Mirk Mauler using their rat sprite associations: " + evidence_text([
                          {"source": "game-data", "section": "gml_Object_databank_Alarm_3", "key": "beingDB[11].sprite/beingDB[29].sprite"}
                      ])])
        lines.append(table(["Category", "Confidence", "Evidence"], [
            [f'[[:Category:{title}|{literal(title)}]]', literal(row["confidence"]), evidence_text(row["evidence"])]
            for title, row in sorted(category_definitions(data, catalog).items()) if row.get("evidence")
        ]))
    if catalog.get("guides"):
        lines.extend(["", '<span id="Combat_and_action_guide_evidence"></span>', "== Guide evidence ==", table(["Editable owner", "Confidence", "Evidence"], [
            [f'[[{guide["title"]}]]', literal(guide["confidence"]), evidence_text(guide["evidence"])]
            for guide in sorted(catalog["guides"], key=lambda row: row["title"])
        ])])
    if catalog.get("item_effects"):
        lines.extend(["", "== Consumption effect evidence ==", table(["Editable owner", "Confidence", "Evidence"], [
            [f'[[{locations[row["entity"]]}#Consumption_effects|{literal(locations[row["entity"]])}]]',
             literal(row["confidence"]), evidence_text(row["evidence"])]
            for row in sorted(catalog["item_effects"], key=lambda row: row["entity"])
        ])])
    acquisition_sources = catalog.get("acquisition", {}).get("sources", [])
    if acquisition_sources:
        rows = []
        for source in acquisition_sources:
            rows.append([literal(source["id"]), f'[[{source["title"]}]]', literal(source["confidence"]), evidence_text(source["evidence"])])
            anchors = acquisition_fragments(source, locations)
            rows.extend([
                [literal(row["id"]), f'[[{source["title"]}#{anchors[row["id"]]}|{literal(source["title"])}]]',
                 literal(row.get("confidence", source["confidence"])) + "; " + literal(row["coverage"]), evidence_text(row["evidence"])]
                for row in source["rows"]
            ])
            rows.extend([
                [literal(source["id"] + "-" + identity), f'[[{locations[identity]}]]',
                 literal(source["confidence"]), evidence_text(source["evidence"])]
                for identity in sorted(source.get("entity_context", {}))
            ])
        lines.extend(["", "== Acquisition source evidence ==", table(["Record", "Editable owner", "Scope", "Evidence"], rows)])
        if catalog["acquisition"].get("item_notes"):
            lines.extend(["", "== Special acquisition evidence ==", table(["Editable owner", "Scope", "Evidence"], [
                [f'[[{locations[note["item"]]}#How_to_acquire|{literal(locations[note["item"]])}]]',
                 literal(note["kind"]), evidence_text(note["evidence"])]
                for note in sorted(catalog["acquisition"]["item_notes"], key=lambda row: row["item"])
            ])])
        source_titles = {source["id"]: source["title"] for source in acquisition_sources}
        if catalog["acquisition"].get("pools"):
            lines.extend(["", "== Treasure pool evidence ==", table(["Pool", "Editable owner", "Confidence", "Evidence"], [
                [literal(pool["id"]),
                 f'[[{source_titles[pool["owner_source"]]}#pool-{pool["id"]}|{literal(pool["title"])}]]',
                 literal(pool["confidence"]), evidence_text(pool["evidence"])]
                for pool in sorted(catalog["acquisition"]["pools"], key=lambda row: row["id"])
            ])])
    if catalog.get("construction_recipes"):
        lines.extend(["", "== In-place construction evidence ==", table(["Record", "Editable owner", "Confidence", "Evidence"], [
            [literal(recipe["id"]), f'[[{locations[recipe["owner_item"]]}#{shown[recipe["id"]]}|{literal(locations[recipe["owner_item"]])}]]',
             literal(recipe["confidence"]), evidence_text(recipe["evidence"])]
            for recipe in catalog["construction_recipes"]
        ])])
    if catalog.get("damage_sources"):
        lines.extend(["", "== Ammunition and thrown damage evidence ==", table(["Editable owner", "Delivery", "Confidence", "Evidence"], [
            [f'[[{locations[row["entity"]]}#Damage_behavior|{literal(locations[row["entity"]])}]]',
             literal(row["delivery"]), literal(row["confidence"]), evidence_text(row["evidence"])]
            for row in sorted(catalog["damage_sources"], key=lambda row: (row["entity"], row["damage_type"]))
        ])])
    skill_records = [row for row in data.get("entries", []) if row["id"].startswith("skill-") and row["id"].endswith("-mechanics")]
    if skill_records:
        lines.extend(["", "== Skill description methodology ==",
                      "Skill effects are original paraphrases of the cited English descriptions. These source descriptions are not independent gameplay measurements; implementation, rounding and other modifiers may affect results. Per-rank benefits and milestone effects are distinguished on the owning skill pages."])
    for history in catalog.get("state_history", []):
        lines.extend(["", "== Character state confirmation ==",
                      f'[[{locations[history["before"]]}#State_history|Character state history]]: '
                      + literal(history["attribution"]) + ", " + literal(history["recorded_on"])
                      + ". The journal remains the owner of the quest instructions."])
        if history.get("evidence"):
            lines.append(evidence_text(history["evidence"]))
    lines.extend(["", "== Artwork review ==", table(["File", "Creator", "Reviewed image SHA-256", "Uploaded pixels / source scale", "Rights review", "Evidence"], [
        [literal(row["file_title"]), known(row["creator"]), known(row["sha256"]),
         (f'{row["pixel_art"]["width"]} x {row["pixel_art"]["height"]}; {row["pixel_art"]["source_scale"]}x native'
          + crop_text(row) if "pixel_art" in row else "Not reviewed"),
         literal(row["rights_status"]) + "; " + known(row["rights_basis"]) + "; " + known(row["rights_note"]),
         evidence_text(row["evidence"])]
        for row in sorted(data.get("illustrations", []), key=lambda row: row["id"])
    ])])
    lines.extend(["", "== Workstation evidence ==", table(["Station", "Confidence", "Evidence"], [
        [f'[[{row["title"]}]]', literal(row["confidence"]), evidence_text(row["evidence"])]
        for row in sorted(catalog.get("stations", []), key=lambda row: row["id"])
    ])])
    reports = [
        [literal(report["id"]), f'[[{station["title"]}#report-{report["id"]}|{literal(station["title"])}]]',
         "User-reported gameplay", literal(report["attribution"]), literal(report["recorded_on"])]
        for station in sorted(catalog.get("stations", []), key=lambda row: row["id"])
        for report in sorted(station.get("reports", []), key=lambda row: row["id"])
    ]
    if reports:
        lines.extend([
            "", "== Operator reports ==",
            "These reports are attributed to the wiki operator, not independently established by a source-file hash.",
            table(["Report", "Editable owner", "Evidence type", "Attribution", "Recorded on"], reports),
        ])
    if "unit_prices" in catalog:
        prices = catalog["unit_prices"]
        lines.extend([
            "", "== Standard unit prices ==", literal(prices["context"]),
            "The price itself is maintained only on the linked item page. Merchant pages selectively transclude it.",
            table(["Item / editable price", "Confidence", "Evidence"], [
                [f'[[{locations[row["entity"]]}#price|{literal(entities_name(data, row["entity"]))}]]',
                 literal(row["confidence"]), evidence_text(row["evidence"])]
                for row in sorted(prices["prices"], key=lambda row: row["entity"])
            ]),
        ])
    if "currency" in catalog:
        currency = catalog["currency"]
        lines.extend([
            "", "== Currency evidence ==",
            literal(currency["documented_build"]["confirmation"]),
            evidence_text(currency["documented_build"]["evidence"]),
            table(["Rule", "Editable owner", "Confidence", "Evidence"], [
                [literal(rule["id"]), f'[[Currency and trading#currency-{rule["id"]}|{CURRENCY_RULE_TITLES[rule["id"]]}]]',
                 literal(currency["confidence"]), evidence_text(rule["evidence"])]
                for rule in currency["rules"]
            ]),
            table(["Coin owner", "Confidence", "Evidence"], [
                [f'[[{locations[coin["entity"]]}]]', literal(currency["confidence"]), evidence_text(coin["evidence"])]
                for coin in currency["coins"]
            ]),
            table(["Rule", "Methodological qualification"], [
                [literal(rule["id"]), literal(rule["qualification"])]
                for rule in currency["rules"]
                if rule.get("qualification") and rule["id"] in {*CURRENCY_QUALIFICATIONS, "coin-weight-units"}
            ]),
        ])
    lines.extend([
        "", "== Menu-label trace ==",
        "[[Game mechanics]] owns the observed menu label. Trace: "
        + evidence_text([
            {"source": "game-data", "section": "gml_Object_obj_menu_Create_0", "key": "versionString"},
            {"source": "game-data", "section": "gml_Object_obj_menu_Step_0", "key": "versionCheck"},
        ]) if any(row["id"] == "game-data" for row in data["sources"]) else "",
    ])
    return "\n".join(lines) + "\n"


def entities_name(data, identity):
    return next(row["name"] for row in data["entities"] if row["id"] == identity)


COIN_HEADERS = ["Coin", "Value", "Weight", "Maximum stack"]


def coin_summary(coin, entities, locations):
    # Only the row is transcluded, so Currency and trading lists every coin in one table.
    from wiki_items import coin_value
    row = html_row([
        span(titled("coin", locations[coin["entity"]])) + entity_link(coin["entity"], entities, locations),
        coin_value(price_text({"value": coin["value_in_silver"]})), known(coin["weight_grams"]) + " g", known(coin["stack_limit"]),
    ])
    return ("\n== Coin value and weight ==\n" + html_table(COIN_HEADERS, ["<onlyinclude>" + row + "</onlyinclude>\n"])
            + "\n[[Currency and trading|Barter, change, and coin consolidation]]\n")


CURRENCY_QUALIFICATIONS = {
    "coin-consolidation": "",
    "trade-standard-value": "",
    "trade-stock-and-funds": "Shop access depends on dialogue and story progress. Summoned characters cannot trade.",
    "trade-durability": "Items without durability, coins and gems sell at full value.",
    "trade-fuel": "",
    "trade-rounding": "Fractions smaller than one copper coin can be lost or gained through rounding.",
}


def currency_page(currency, entities, locations):
    coins = currency["coins"]
    text = ("[[Merchants]] | [[Items]] | [[Main Page]]\n\nTrade items or coins with merchants. An item's value is the price "
            "merchants charge for it and the price they pay for one in full condition. "
            "Prices are shown in gold, silver and copper coins.\n")
    for rule in currency["rules"]:
        text += "\n" + anchor("currency", rule["id"]) + f'\n== {CURRENCY_RULE_TITLES[rule["id"]]} ==\n'
        if rule["id"] == "coin-denominations":
            text += "Compare each coin's value:\n\n"
            text += html_table(COIN_HEADERS, ["{{:" + locations[coin["entity"]] + "}}\n" for coin in coins])
        elif rule["id"] == "coin-weight-units":
            text += "A coin stack's weight is its per-coin weight multiplied by the quantity. Consolidating equal value into higher denominations reduces carried weight.\n"
        elif rule["id"] == "trade-stock-and-funds":
            text += selective_view(literal(rule["text"]), "stock") + "\n"
        else:
            text += literal(rule["text"]) + "\n"
        if rule["id"] == "trade-durability":
            text += TRADE_DURABILITY_EXAMPLE
        qualification = CURRENCY_QUALIFICATIONS.get(rule["id"], rule.get("qualification"))
        if qualification and rule["id"] != "coin-weight-units":
            text += "\n" + literal(qualification) + "\n"
    return text


def build_pages(root, data, catalog=None, details=None):
    full_catalog = catalog is not None
    if not isinstance(data, dict):
        raise DataError("root: expected an object")
    base = {key: value for key, value in data.items() if key != "illustrations"}
    validate_data(base)
    catalog = validate_catalog(default_catalog(base) if catalog is None else catalog, base)
    validate_data(data, stations={row["id"]: row for row in catalog.get("stations", [])})
    details = validate_details(empty_details() if details is None else details, data)
    validate_coin_profiles(catalog, details)
    validate_capacity_profiles(catalog, details)
    entities = {row["id"]: row for row in data["entities"]}
    properties = {row["id"]: row for row in details["properties"]}
    locations = page_locations(data, catalog)
    facts = fact_owners(data, locations)
    relations = entry_relations(data, catalog)
    owners = entry_owners(data, locations, relations, catalog)
    entries = sorted((display_entry(row, catalog) for row in data.get("entries", [])), key=lambda row: row["id"])
    shown = entry_fragments(entries, owners, locations, catalog.get("construction_recipes", []))
    entries = [{**row, "anchor": shown[row["id"]]} for row in entries]
    images = sorted(data.get("illustrations", []), key=lambda row: row["id"])
    if data["game"]["build"] in ("1.0.0.0", "1.0.1.0", "1.0.1.5", "1.0.1.8", "1.0.2.0", "1.0.2.5", "1.0.2.6", "1.0.2.7", "1.0.2.8", "1.0.5.0", "1.0.5.1"):
        images = [{**image, "caption": image["caption"].replace(" (0.9.9.7 tester)", "")}
                  for image in images]
    prices = {row["entity"]: row for row in catalog.get("unit_prices", {}).get("prices", [])}
    merchant_profiles = {row["entity"]: row for row in catalog.get("merchant_profiles", [])}
    price_items = ({entry["details"]["item"] for entry in entries if entry["kind"] == "merchant"} | prices.keys()) if "unit_prices" in catalog else set()
    coins = {row["entity"]: row for row in catalog.get("currency", {}).get("coins", [])}
    acquisition_sources = catalog.get("acquisition", {}).get("sources", [])
    acquisition_by_id = {source["id"]: source for source in acquisition_sources}
    acquisition_by_title = {source["title"]: source for source in acquisition_sources}
    acquisition_pools = {pool["id"]: pool for pool in catalog.get("acquisition", {}).get("pools", [])}
    acquisition_notes = {note["item"]: note for note in catalog.get("acquisition", {}).get("item_notes", [])}
    item_categories = {identity: group["title"] for group in catalog.get("taxonomy", {}).get("groups", [])
                       if group["index"] == "Items" for identity in group["members"]}
    ingredients = ingredient_acquisition(data, catalog)
    researched = {row["page"] for row in data["facts"]} | {entry_page(row) for row in entries} | set(facts.values()) | set(owners.values())
    active = {title: filename for title, filename in RESEARCH_PAGE_FILES.items() if title in researched}
    history = TESTER_PAGE_FILES if full_catalog or data["game"]["build"] in ("1.0.0.0", "1.0.1.0", "1.0.1.5", "1.0.1.8", "1.0.2.0", "1.0.2.5", "1.0.2.6", "1.0.2.7", "1.0.2.8", "1.0.5.0", "1.0.5.1") else {}
    authored = {**PAGE_FILES, "NPCs": "NPCs.wiki", **active, **history}
    pages = {title: read_authored(root, title, filename) for title, filename in authored.items()}
    for alias, target in RESEARCH_PAGE_REDIRECTS.items():
        if target in active:
            pages[alias] = f"#REDIRECT [[{target}]]\n"
    if any("health_armor" in image for image in images) or any(
        grid["kind"] == "health" and any(cell and cell["armor"] for row in grid["rows"] for cell in row)
        for grid in details.get("grids", [])
    ):
        pages["Health and armor"] += health_armor_legend(images)
    portal_extra = set(active)
    classified = {row["entity"]: row["kind"] for row in catalog["classifications"]}
    creatures = {identity for identity, kind in classified.items() if kind == "creature"}
    construction_actions = {recipe["owner_item"] for recipe in catalog.get("construction_recipes", [])}
    items = {identity for identity, entity in entities.items() if entity["category"] == "item"} - construction_actions

    def listed_entity(identity):
        if identity in creatures:
            return "{{Creature|" + locations[identity] + "}}"
        if identity in items:
            return item_reference(identity, locations)
        if (identity in construction_actions or entities[identity]["category"] == "skill") and image_for(identity, images):
            return icon(identity, images, entities, locations) + " " + entity_link(identity, entities, locations)
        return entity_link(identity, entities, locations)

    classification_summaries = {row["entity"]: row["summary"] for row in catalog["classifications"] if "summary" in row}
    npc_locations = {row["entity"]: row["location"] for row in catalog["classifications"] if "location" in row}
    npc_dialogue = {row["entity"]: row["dialogue"] for row in catalog["classifications"] if "dialogue" in row}
    abilities = {row["entity"]: row["ability"] for row in catalog["classifications"] if "ability" in row}
    factions = {identity: row for row in faction_groups(catalog) for identity in row["members"]}
    if "aggression" in catalog:
        pages["Bestiary"] += "\n== Aggression rules ==\n" + "\n\n".join(
            linked_prose(paragraph, {entities[identity]["name"]: locations[identity] for identity in factions})
            for paragraph in catalog["aggression"]["paragraphs"]) + "\n"
    if any(image.get("role") == "location" and image["entity"] not in npc_locations for image in images):
        raise DataError("location illustration: requires a reviewed NPC location owner")
    if any(image.get("role") == "ability" and image["entity"] not in abilities for image in images):
        raise DataError("ability illustration: requires a reviewed being ability owner")
    if any(image.get("role") == "mechanics" and owners.get(image["entity"] + "-mechanics") != locations[image["entity"]]
           for image in images):
        raise DataError("mechanics illustration: requires the skill's own Effects section")
    stations = {method: row for row in catalog.get("stations", []) for method in row["methods"]}
    if "Loot mechanics" in owners.values():
        pages["Loot mechanics"] = "[[Loot tables]] | [[Main Page]]\n\nHow quantities, treasure budgets, and corpse contents are selected.\n"
        pages["Loot tables"] += "\n[[Loot mechanics|General loot-selection rules]]\n"
    if "Crafting" in pages and not stations:
        pages["Crafting"] = pages["Crafting"].replace("[[Inventory crafting]]", "inventory crafting")
    for station in catalog.get("stations", []):
        if station["entity"] is None:
            pages[station["title"]] = "[[Crafting]] | [[Main Page]]\n"
    for row in catalog["pages"]:
        entity = entities[row["entity"]]
        index = "NPCs" if classified.get(entity["id"]) == "npc" else CATEGORY_PAGES[entity["category"]]
        text = f'[[Main Page]] | [[{index}]]\n\n' + f"'''{literal(entity['name'])}'''\n"
        if entity["id"] in classification_summaries:
            text += "\n" + literal(classification_summaries[entity["id"]]) + "\n"
        if entity["id"] in factions:
            faction = factions[entity["id"]]
            text += f'\nAggression faction: [[:Category:{faction["title"]}|{faction["title"]}]]. '
            text += "[[Bestiary#Aggression_rules|Target selection and retaliation exceptions]].\n"
            text += literal(faction["summary"]) + "\n"
        if entity["category"] == "skill":
            group = skill_category_title(entities[entity["group"]])
            text += f"\nGroup: [[:Category:{group}|{literal(entities[entity['group']]['name'])}]] | "
            text += entity_link(entity["group"], entities, locations) + " in the Skills index\n"
        matching = [image for image in images if image.get("entity") == entity["id"] and "role" not in image]
        for image in matching:
            text += illustration_markup(image)
        for image in images:
            if image.get("entity") == entity["id"] and image.get("role") == "sprite":
                if image_for(entity["id"], images) is None:
                    raise DataError("sprite illustration: requires an approved primary portrait")
                text += illustration_markup(image, page_image=False)
        if entity["id"] in npc_locations:
            location = npc_locations[entity["id"]]
            text += "\n== Location and access ==\n"
            for image in images:
                if image.get("entity") == entity["id"] and image.get("role") == "location":
                    text += illustration_markup(image)
            links = {entities[identity]["name"]: locations[identity] for identity in location["related_entities"]}
            links.update({title: title for title in location.get("related_pages", [])})
            text += "\n\n".join(linked_prose(paragraph, links) for paragraph in location["paragraphs"]) + "\n"
        if entity["id"] in abilities:
            ability = abilities[entity["id"]]
            text += "\n== " + literal(ability["title"]) + " ==\n"
            for image in images:
                if image.get("entity") == entity["id"] and image.get("role") == "ability":
                    text += illustration_markup(image, width=64, page_image=False)
            links = {entities[identity]["name"]: locations[identity] for identity in ability["related_entities"]}
            links.update({title: title for title in ability["related_pages"]})
            text += "\n\n".join(linked_prose(paragraph, links) for paragraph in ability["paragraphs"]) + "\n"
        if entity["id"] in npc_dialogue:
            text += "\n== Dialogue and guidance ==\n"
            for topic in npc_dialogue[entity["id"]]:
                text += "\n" + anchor("dialogue", topic["id"]) + f'\n=== {literal(topic["title"])} ===\n'
                if topic["spoiler"]:
                    text += '<div class="mw-collapsible mw-collapsed">\nStory spoilers\n<div class="mw-collapsible-content">\n'
                links = {link["label"]: link["target"] for link in topic["links"]}
                text += "\n\n".join(linked_prose(paragraph, links) for paragraph in topic["paragraphs"]) + "\n"
                if topic["spoiler"]:
                    text += "</div></div>\n"
        pages[row["title"]] = text
        for alias in row["aliases"]:
            pages[alias] = f'#REDIRECT [[{row["title"]}]]\n'
    if acquisition_sources and "Loot tables" not in pages:
        pages["Loot tables"] = read_authored(root, "Loot tables", RESEARCH_PAGE_FILES["Loot tables"])
    for source in sorted(acquisition_sources, key=lambda row: row["id"]):
        links = {title: title for title in source["related_pages"]}
        links[source["title"]] = source["title"]
        links.update({entities[identity]["name"]: locations[identity] for identity in source["related_entities"]})
        links.update({entities[row["item"]]["name"]: locations[row["item"]] for row in source["rows"]})
        text = "[[Loot tables]] | [[Main Page]]\n\n" + anchor("source", source["id"])
        if "image_entity" in source:
            image = image_for(source["image_entity"], images)
            if image is None:
                raise DataError("acquisition source: contextual picture has no approved image")
            text += illustration_markup(image, caption=source["image_caption"], marker=False)
        text += "\n" + linked_prose(source["summary"], links) + "\n"
        if source.get("pool_ids"):
            text += "\n== How random selection works ==\n"
        text += "\n\n".join(linked_prose(condition, links) for condition in source["conditions"]) + "\n"
        if source.get("loot_context"):
            text += "\n" + selective_view(linked_prose(source["loot_context"], links), "loot-note") + "\n"
        if source["rows"]:
            text += acquisition_table(source, images, entities, locations)
        owned_pools = [acquisition_pools[identity] for identity in source.get("pool_ids", [])]
        conditions = {identity: condition for pool in owned_pools for identity, condition in pool["item_conditions"].items()}
        if conditions:
            text += "\n== Item-specific treasure conditions ==\n"
            for identity, condition in sorted(conditions.items()):
                gate = "<noinclude>" + span(titled("treasure-condition", locations[identity])) + "</noinclude>"
                gate += entity_link(identity, entities, locations) + ": " + literal(condition) + "<br />"
                pool_ids = [pool["id"] for pool in owned_pools if identity in pool["item_conditions"]]
                text += selective_view(filtered_row(filtered_row(gate, "item", [locations[identity]]), "pool", pool_ids), "pool") + "\n"
        if owned_pools:
            text += "\n== Eligibility and odds ==\n"
            text += "\n\n".join(literal(note) for note in sorted({pool["odds_note"] for pool in owned_pools})) + "\n"
        for pool in sorted(owned_pools, key=lambda row: row["id"]):
            text += "\n" + anchor("pool", pool["id"]) + "\n=== " + literal(pool["title"]) + " ===\n"
            text += literal(pool["summary"]) + "\n"
            pool_sources = [other["title"] for other in acquisition_sources
                            if any(reference["pool"] == pool["id"] for reference in other.get("pool_refs", []))]
            if pool_sources:
                text += "\nSource: " + " | ".join(f"[[{title}]]" for title in sorted(pool_sources)) + "\n"
            text += "\nCan contain (" + str(len(pool["eligible_item_ids"])) + " eligible items):\n"
            text += acquisition_pool_table(pool, source["title"], entities, locations, item_categories) + "\n"
        for reference in source.get("pool_refs", []):
            pool = acquisition_pools[reference["pool"]]
            label = anchor("pool-source", source["id"] + "-" + pool["id"])
            label += f"'''[[{source['title']}]]''': " + literal(reference["condition"])
            text += "\n" + selective_view(filtered_row(label, "pool", [pool["id"]]), "pool-source") + "\n"
            text += "<noinclude>{{:" + acquisition_by_id[pool["owner_source"]]["title"] + "|view=pool|pool=" + pool["id"] + "}}</noinclude>\n"
        if links:
            text += "\nRelated pages: " + " | ".join(f"[[{target}]]" for target in sorted(set(links.values()) - {source["title"]})) + "\n"
        pages[source["title"]] = text
        pages["Loot tables"] += f'\n* [[{source["title"]}]]\n'
        if source["kind"] in {"starting", "fixed-location"}:
            portal_extra.add(source["title"])
        for identity in source["related_entities"]:
            context = source.get("entity_context", {}).get(identity)
            pages[locations[identity]] += (
                "\n" + literal(context) + f' [[{source["title"]}]]\n' if context
                else f'\n[[{source["title"]}|Related acquisition guide]]\n'
            )
    indexed = defaultdict(list)
    for guide in catalog.get("guides", []):
        if "index_page" in guide:
            indexed[guide["index_page"]].append(guide["title"])
    approved = {image["id"]: image for image in images if image["rights_status"] == "approved"}
    tile_images = {image["guide"]: image for image in approved.values() if image.get("role") == "tile"}
    tile_titles = set(indexed.get("Terrain", [])) | tile_images.keys()

    def guide_cell(cell):
        if isinstance(cell, str):
            return literal(cell)
        if isinstance(cell, list):
            return ", ".join(map(guide_cell, cell))
        (kind, target), = cell.items()
        if kind == "tile":
            if target not in tile_titles:
                raise DataError(f"guide table: {target} is not a terrain page")
            return "{{Tile|" + target + "}}"
        if kind == "page":
            return f"[[{target}]]"
        if target in creatures or target in items:
            return listed_entity(target)
        picture = icon(target, images, entities, locations)
        return (picture + " " if picture else "") + entity_link(target, entities, locations)

    def guide_blocks(guide, index):
        text = ""
        for placed in guide.get("images", []):
            if placed["after"] == index:
                image = approved.get(placed["illustration"])
                shared = image and image.get("role") == "tile" and guide.get("index_page") == "Areas"
                if image is None or image.get("guide") not in (None, guide["title"]) and not shared:
                    raise DataError(f'guide {guide["title"]}: placed picture has no approved image metadata for this page')
                text += illustration_markup(image, marker=False, page_image=False)
        for block in guide.get("tables", []):
            if block["after"] == index:
                if "caption" in block:
                    text += "\n" + literal(block["caption"]) + "\n"
                text += table([literal(heading) for heading in block["columns"]],
                              [[guide_cell(cell) for cell in row] for row in block["rows"]])
        return text

    for guide in sorted(catalog.get("guides", []), key=lambda row: row["title"]):
        if guide["title"] not in pages and "index_page" in guide:
            pages[guide["title"]] = f'[[{guide["index_page"]}]] | [[Main Page]]\n'
        elif guide["title"] not in pages:
            pages[guide["title"]] = "[[Game mechanics]] | [[Main Page]]\n"
            portal_extra.add(guide["title"])
        if "image_entity" in guide:
            image = image_for(guide["image_entity"], images)
            if image is None:
                raise DataError("guide: contextual picture has no approved image metadata")
            pages[guide["title"]] += illustration_markup(image, caption=guide["image_caption"], marker=False)
        elif guide["title"] in tile_images:
            pages[guide["title"]] += illustration_markup(tile_images[guide["title"]], marker=False)
        pages[guide["title"]] += "\n== How it works ==\n"
        links = {target: target for target in guide.get("related_pages", [])}
        if "section_titles" in guide:
            links.update({entities[identity]["name"]: locations[identity] for identity in guide["related_entities"]})
        for index, (heading, paragraph) in enumerate(zip(guide.get("section_titles", [None] * len(guide["paragraphs"])), guide["paragraphs"])):
            if heading:
                pages[guide["title"]] += "\n=== " + literal(heading) + " ===\n"
            pages[guide["title"]] += "\n" + linked_prose(paragraph, links) + "\n" + guide_blocks(guide, index)
        if guide["title"] == "Armor points":
            pages[guide["title"]] += armor_table(details, catalog, entities, locations)
        if guide["title"] == "Tree health and chopping":
            pages[guide["title"]] += chopping_table(details, entities, locations)
        if indexed.get(guide["title"]):
            pages[guide["title"]] += "\n== Individual pages ==\n" + "".join(
                "\n* " + ("{{Tile|" + child + "}}" if child in tile_titles else f"[[{child}]]")
                for child in sorted(indexed[guide["title"]])) + "\n"
        if guide.get("related_pages"):
            pages[guide["title"]] += "\nRelated guides: " + " | ".join(
                f"[[{target}]]" for target in guide["related_pages"]) + "\n"
        if guide["related_entities"]:
            pages[guide["title"]] += "\nRelated entries: " + " | ".join(
                listed_entity(identity) for identity in guide["related_entities"]) + "\n"
            for identity in guide["related_entities"]:
                pages[locations[identity]] += f'\n[[{guide["title"]}]]\n'
        if guide["title"] not in MECHANIC_GUIDE_TITLES:
            pages[guide["title"]] += "\n[[Health and armor|Health shapes and armor layers]] | [[Action points]]\n"
        if guide["title"] == "Foods" and any(group["title"] == "Food and drink" for field in ("groups", "tags")
                                           for group in catalog.get("taxonomy", {}).get(field, [])):
            pages[guide["title"]] += "\n[[:Category:Food and drink|Browse foods and drinks]] | [[Crafting|Find a preparation recipe]]\n"

    navigation = defaultdict(lambda: defaultdict(set))
    for entity in data["entities"]:
        npc = classified.get(entity["id"]) == "npc"
        index = "NPCs" if npc else CATEGORY_PAGES[entity["category"]]
        target = locations[entity["id"]]
        if entity["category"] != "skill_group":
            navigation[index][target].add(target.partition("#")[2] or entity_fragment(entity, target, npc))
    for entry in entries:
        if entry["kind"] == "merchant" and owners[entry["id"]] != entry_page(entry):
            navigation[entry_page(entry)][owners[entry["id"]]]

    profile_values = defaultdict(dict)
    for row in details["profiles"]:
        profile_values[row["entity"]].update(row["values"])

    ranks = weapon_ranks(catalog, entities, profile_values)

    def browse_key(target, entity):
        kind = entity and ("creature" if entity["id"] in creatures else "item" if entity["id"] in items else None)
        return (ranks.get(entity["id"], ()),) + browse_order(entity["name"], kind, profile_values[entity["id"]]) if kind else ((), entity and entity["category"] == "skill" and entity["id"] or target, 0, target)

    def navigation_lines(targets, story=False):
        lines = []
        entities_by_target = {locations[row["id"]]: row for row in reversed(data["entities"])}
        for target, markers in targets.items() if story else sorted(targets.items(), key=lambda pair: browse_key(pair[0], entities_by_target.get(pair[0]))):
            label = target.split("#")[0]
            source_entity = entities_by_target.get(target)
            if source_entity:
                label = source_entity["name"]
            link = listed_entity(source_entity["id"]) if source_entity else f"[[{target}|{literal(label)}]]"
            lines.append("* " + "".join(map(span, sorted(markers))) + link)
        return lines

    for title, targets in navigation.items():
        if not targets:
            continue
        if title == "Skills":
            for group in sorted((row for row in data["entities"] if row["category"] == "skill_group"), key=lambda row: row["id"]):
                pages[title] += "\n" + span(titled("skill-group", group["name"])) + f'\n== {literal(group["name"])} ==\n'
                pages[title] += f'[[:Category:{skill_category_title(group)}|Browse group category]]\n'
                matching = {}
                for entity in data["entities"]:
                    if entity.get("group") == group["id"]:
                        matching[locations[entity["id"]]] = targets[locations[entity["id"]]]
                pages[title] += "\n".join(navigation_lines(matching)) + "\n"
            if "Level progression" in pages:
                pages[title] += "\n[[Level progression|Earning and allocating skill points]]\n"
            continue
        groups = [group for group in primary_groups(catalog) if group["index"] == title]
        if groups:
            for group in sorted(groups, key=section_order):
                pages[title] += f'\n== {group["title"]} ==\n[[:Category:{group["title"]}|Browse category]]\n'
                if title == "Items" and group["title"] == "Crafting materials" and ingredients:
                    pages[title] += "\n[[#Recipe_ingredients_by_acquisition|Find recipe ingredients by creature drops, gathering, purchases and other sources]].\n"
                if title == "Items" and group["title"] in SECTIONS:
                    if group["title"] == "Clothes":
                        pages[title] += "\nShirts and outerwear, and socks and footwear, use distinct slots. Slot links also include armor where applicable.\n"
                    for label, members, slots in clothing_subgroups(catalog, group["members"], group["title"]):
                        pages[title] += f"\n=== {label} ===\n"
                        pages[title] += " | ".join(f"[[:Category:{slot}|{'Browse category' if slot == label else slot}]]" for slot in slots) + "\n"
                        matching = {locations[identity]: targets[locations[identity]] for identity in members}
                        pages[title] += "\n".join(navigation_lines(matching)) + "\n"
                    if group["title"] == "Clothes":
                        pages[title] += "\nSee also [[#Armor|armor]] and [[#Belts_and_backpacks|belts and backpacks]].\n"
                    if group["title"] != "Belts and backpacks":
                        continue
                    pages[title] += "\n=== Capacity ===\n" + CAPACITY_NOTE + "\n"
                    pages[title] += capacity_table(group["members"], details, catalog, entities, locations)
                    pages[title] += "\n[[#Capacity-granting_equipment|All capacity-granting equipment]].\n"
                    continue
                if title == "Items" and group["title"] == "Armor":
                    for subgroup in armor_groups(catalog):
                        pages[title] += f'\n=== {subgroup["title"]} ===\n[[:Category:{subgroup["title"]}|Browse category]]\n'
                        for identity in sorted(subgroup["members"], key=lambda i: armor_order(entities[i]["name"], profile_values[i])):
                            pages[title] += navigation_lines({locations[identity]: targets[locations[identity]]})[0] + "\n"
                    continue
                if title == "Bestiary":
                    pages[title] += literal(group.get("summary", "")) + "\n"
                matching = {locations[i]: targets[locations[i]] for i in sorted(group["members"], key=lambda i: story_order(entities[i]))}
                pages[title] += "\n".join(navigation_lines(matching, group["title"] == "Quest items")) + "\n"
            continue
        lines = navigation_lines(targets)
        pages[title] += "\n== Browse ==\n" + "\n".join(lines) + "\n"
    capacity_members = {row["entity"] for row in details["profiles"] if "inventory-slots-added" in row["values"]}
    if capacity_members:
        pages["Items"] += "\n== Capacity-granting equipment ==\n[[:Category:Capacity-granting equipment|Browse category]]\n"
        pages["Items"] += CAPACITY_NOTE + "\n" + capacity_table(capacity_members, details, catalog, entities, locations)
    if ingredients:
        pages["Items"] += (
            "\n== Recipe ingredients by acquisition ==\n"
            "[[:Category:Recipe ingredients|All recipe ingredients]] | [[:Category:Crafting materials|Material families]]\n\n"
            "Ingredients can have several sources. Follow a source for quantities and requirements. "
            "Random treasure is listed separately from creature drops, gathering and purchases.\n"
        )
        for method, summary in INGREDIENT_METHODS.items():
            if any(method in routes for routes in ingredients.values()):
                pages["Items"] += f"\n=== {method} ===\n[[:Category:{method}|Browse category]]\n"
                pages["Items"] += literal(summary) + "\n" + ingredient_table(method, ingredients, entities, locations)

    fact_display = {row["fact"]: row for row in catalog.get("fact_display", [])}
    for title in list(pages):
        entity_ids = {row["entity"] for row in catalog["pages"] if row["title"] == title}
        merchant_profile = next((merchant_profiles[identity] for identity in entity_ids if identity in merchant_profiles), None)
        matching_facts = [{**row, **{key: value for key, value in fact_display.get(row["id"], {}).items() if key != "fact"}}
                          for row in data["facts"] if facts[row["id"]] == title]
        matching_profiles = sorted(
            (row for row in details["profiles"] if row["entity"] in entity_ids),
            key=lambda row: (any(key.endswith("-pattern-min") for key in row["values"]), row["id"]),
        )
        price_item = next(iter(entity_ids & price_items), None)
        coin = next((coins[identity] for identity in entity_ids if identity in coins), None)
        matching_entries = [row for row in entries if owners[row["id"]] == title]
        recipes = [row for row in matching_entries if row["kind"] == "recipe"]
        grids = sorted((grid for grid in details.get("grids", []) if grid["entity"] in entity_ids),
                       key=lambda row: (row["kind"] != "health", row["kind"]))
        chop_guide = any(guide["title"] == "Tree health and chopping" for guide in catalog.get("guides", []))
        armor_guide = any(guide["title"] == "Armor points" for guide in catalog.get("guides", []))
        if any(entities[identity]["category"] == "item" for identity in entity_ids):
            from wiki_items import item_article
            pages[title] += item_article(
                entities[next(iter(sorted(entity_ids)))]["name"], matching_facts, matching_profiles, properties,
                entities, locations, prices.get(price_item), coin, recipes, grids,
                catalog.get("construction_recipes", []), armor_guide, chop_guide,
                span("price") + selective_view(price_text(prices[price_item], images), "price", default=True)
                if price_item in prices else None,
            )
        elif entity_ids and all(entities[identity]["category"] == "being" for identity in entity_ids):
            from wiki_beings import being_article
            pages[title] += being_article(
                matching_facts, matching_profiles, properties, entities, locations, grids,
                next((factions[identity] for identity in sorted(entity_ids) if identity in factions), None),
            )
        else:
            pages[title] += stat_table(
                matching_facts, matching_profiles, properties, entities, locations,
                price_item, prices.get(price_item), coin, recipes, images, grids, catalog.get("construction_recipes", []),
                armor_guide, chop_guide,
            )
            for grid in grids:
                pages[title] += cell_grid(grid, entities[grid["entity"]]["category"], images)
        if coin is not None:
            pages[title] += coin_summary(coin, entities, locations)
        for kind, renderer in (
            ("merchant", lambda rows: merchant_table(
                rows, images, entities, locations, "unit_prices" in catalog,
                bool(entity_ids & set(catalog.get("currency", {}).get("standard_merchants", []))),
                merchant_profile["spoiler"] if merchant_profile is not None else False,
                title if entity_ids & npc_locations.keys() else None,
                [guide for identity in sorted(entity_ids & npc_locations.keys())
                 for guide in npc_locations[identity].get("related_pages", [])],
            )),
            ("loot", lambda rows: loot_table(rows, images, entities, locations, title)),
        ):
            matching = [row for row in matching_entries if row["kind"] == kind]
            if matching and not (kind == "loot" and any(entities[identity]["category"] == "item" for identity in entity_ids)):
                pages[title] += renderer(matching)
        if merchant_profile is not None and "compare_with" in merchant_profile:
            compared = merchant_profile["compare_with"]
            own_offers = {row["details"]["item"]: row for row in matching_entries if row["kind"] == "merchant"}
            other_offers = {row["details"]["item"]: row for row in entries
                            if row["kind"] == "merchant" and row["details"]["merchant"] == compared}
            pages[title] += "\n== Comparing stock ==\nThese wares differ between the two shops.\n"
            for merchant, offers, other in ((merchant_profile["entity"], own_offers, other_offers),
                                            (compared, other_offers, own_offers)):
                pages[title] += "\n=== Only in " + literal(entities[merchant]["name"]) + "'s list ===\n"
                pages[title] += "\n".join(
                    f'* [[{locations[merchant]}#{offers[item]["anchor"]}|{literal(entities[item]["name"])}]]'
                    for item in sorted(offers.keys() - other.keys(), key=lambda identity: entities[identity]["name"])
                ) + "\n"
        prose = [row for row in matching_entries if row["kind"] in {"quest", "algorithm"}]
        if title == "Quests and journal":
            prose.sort(key=quest_order)
        for entry in prose:
            pages[title] += "\n" + span(entry["anchor"]) + f'\n== {literal(entry["title"])} ==\n{literal(entry["summary"])}\n'
            if entry["conditions"] is not None and (entry["kind"] != "quest" or entry["details"]["stage"] == "Dynamic location"):
                pages[title] += "\n" + literal(entry["conditions"]) + "\n"
            if entry["kind"] == "algorithm":
                if "table" in entry:
                    pages[title] += "\n" + table([literal(cell) for cell in entry["table"]["headers"]],
                                                 [[literal(cell) for cell in cells] for cells in entry["table"]["rows"]])
                pages[title] += "\n".join("# " + literal(step) for step in entry["details"]["steps"]) + "\n"
                if "notes" in entry:
                    pages[title] += "\n".join("* " + literal(note) for note in entry["notes"]) + "\n"
                if "example" in entry:
                    pages[title] += "\n" + literal(entry["example"]) + "\n"
                for image in images:
                    if image.get("role") == "mechanics" and entry["id"] == image["entity"] + "-mechanics":
                        pages[title] += illustration_markup(image, page_image=False)
                targets = sorted({facts[identity] for identity in entry["details"]["fact_ids"] if facts[identity] != title})
                if targets:
                    pages[title] += "\nRelated details: " + " | ".join(f"[[{target}]]" for target in targets) + "\n"
            related = sorted(relations[entry["id"]])
            if related:
                pages[title] += "\nRelated pages: " + " | ".join(entity_link(identity, entities, locations) for identity in related) + "\n"

    for row in catalog["pages"]:
        identity, title = row["entity"], row["title"]
        related = [entry for entry in entries if identity in relations[entry["id"]] and owners[entry["id"]] != title]
        acquisition, recipes, quests, other = [], [], [], []
        for entry in related:
            target = owners[entry["id"]] + "#" + entry["anchor"]
            if entry["kind"] in {"merchant", "loot"}:
                acquisition.append(f"* [[{target}|{literal(owners[entry['id']])}]]")
            elif entry["kind"] == "recipe":
                recipes.append(f"* [[{owners[entry['id']]}#Recipes|{literal(owners[entry['id']])}]]")
            elif entry["kind"] == "quest":
                quests.append((quest_order(entry), f"* [[{target}|{literal(entry['title'])}]]"))
            else:
                other.append(f"* [[{target}|{literal(entry['title'])}]]")
        if entities[identity]["category"] == "item":
            pages[title] += '\n<span id="Obtaining"></span>\n== How to acquire ==\n'
            if identity in acquisition_notes:
                note = acquisition_notes[identity]
                links = {entities[target]["name"]: locations[target] for target in note.get("related_items", [])}
                pages[title] += linked_prose(note["text"], links) + "\n"
                if note.get("related_items"):
                    pages[title] += "\nRelated recipes: " + " | ".join(
                        f'[[{locations[target]}#Recipes|{literal(locations[target])}]]'
                        for target in note["related_items"]
                    ) + "\n"
            own_recipes = [entry for entry in entries if entry["kind"] == "recipe" and owners[entry["id"]] == title]
            if own_recipes:
                pages[title] += recipe_table(own_recipes, stations, images, entities, locations)
            for recipe in catalog.get("construction_recipes", []):
                if recipe["owner_item"] == identity:
                    pages[title] += construction_table(recipe, images, entities, locations, shown[recipe["id"]])
            offers = [entry for entry in entries if entry["kind"] == "merchant" and entry["details"]["item"] == identity]
            if offers and identity in price_items:
                pages[title] += "\n=== Buying ===\n" + (
                    "Merchants sell it at its [[#price|Value]].\n" if span("price") in pages[title] else
                    span("price") + VALUE_LINK + ": " + selective_view(price_text(prices.get(identity), images), "price", default=True)
                    + " per item. " + VALUE_NOTE + "\n")
            if offers:
                pages[title] += seller_table(offers, {owners[entry["id"]]: [
                    row for row in entries if row["kind"] == "merchant" and owners[row["id"]] == owners[entry["id"]]]
                    for entry in offers}, title)
            loot = [entry for entry in entries if entry["kind"] == "loot" and entry["details"]["outcome"] == identity]
            owned_loot = [entry for entry in loot if owners[entry["id"]] == title]
            loot_owners = {owners[entry["id"]] for entry in loot if owners[entry["id"]] != title}
            documented_sources = {source["title"] for source in acquisition_sources if any(
                row["item"] == identity for row in source["rows"])}
            loot_owners.update(documented_sources)
            if loot_owners or owned_loot:
                rows = loot_rows(owned_loot, locations, title, item_cell=False) + [
                    "{{:" + owner + "|view=loot|item=" + title + "}}\n"
                    for owner in sorted(loot_owners, key=lambda owner: (
                        acquisition_by_title.get(owner, {}).get("kind") not in {"starting", "fixed-location"}, owner))
                ]
                quantities = [entry["details"]["quantity"] for entry in loot] + [
                    row["quantity"] for source in acquisition_sources for row in source["rows"] if row["item"] == identity]
                notes = [LOOT_QUANTITY_NOTE] if any(q and q["min"] != q["max"] for q in quantities) else []
                notes += ["{{:" + owner + "|view=loot-note}}" for owner in sorted(loot_owners)
                          if acquisition_by_title.get(owner, {}).get("loot_context")]
                pages[title] += "\n=== Loot sources ===\n" + html_table(LOOT_ITEM_HEADERS, rows) + "".join(
                    note + "\n\n" for note in notes)
            eligible_sources = [(source, reference, acquisition_pools[reference["pool"]])
                                for source in acquisition_sources for reference in source.get("pool_refs", [])
                                if identity in acquisition_pools[reference["pool"]]["eligible_item_ids"]]
            if eligible_sources:
                pages[title] += "\n=== Random treasure sources ===\nPossible random finds, not guaranteed drops. Pool links list candidates and value-budget rules.\n"
                for source, reference, pool in sorted(eligible_sources, key=lambda row: (row[0]["title"], row[2]["id"])):
                    pages[title] += '\n<div class="treasure-source">{{:' + source["title"] + "|view=pool-source|pool=" + pool["id"] + "}} "
                    pages[title] += "{{:" + acquisition_by_id[pool["owner_source"]]["title"] + "|view=pool|pool=" + pool["id"] + "|item=" + title + "}}</div>\n"
            if identity in coins:
                pages[title] += "[[Currency and trading#currency-coin-consolidation|Merchant change and coin consolidation]]\n"
            elif not own_recipes and not offers and not loot and not documented_sources and not eligible_sources and identity not in acquisition_notes:
                pages[title] += "Acquisition: Unknown.\n"
            constructed = any(recipe["owner_item"] == identity for recipe in catalog.get("construction_recipes", []))
            ways = [label for label, present in (
                ("crafted", own_recipes or constructed), ("bought", offers),
                ("collected", loot_owners), ("found as random treasure", eligible_sources)) if present]
            uses = sorted({owners[entry["id"]] for entry in related if entry["kind"] == "recipe"}
                          | {locations[recipe["owner_item"]] for recipe in catalog.get("construction_recipes", [])
                             if any(component["item"] == identity for component in recipe["inputs"])})
            # An appositive suits plural names (Cranberries).
            lead = ": " + ITEM_GROUP_NOUNS.get(item_categories.get(identity), "an item")
            if ways:
                lead += " that can be " + prose_list(ways, "or") + (" and is" if uses else "")
            if uses:
                lead += " used to make " + (prose_list([literal(use) for use in uses], "and") if len(uses) <= 3
                                            else f"{len(uses)} different things")
            lead += "."
            if acquisition_notes.get(identity, {}).get("kind") == "unreleased":
                lead = ": '''unreleased content'''. Named in the game files, it is not in the game yet."
            label = f"'''{literal(entities[identity]['name'])}'''"
            pages[title] = pages[title].replace(label + "\n", label + lead + "\n", 1)
        for recipe in catalog.get("construction_recipes", []):
            if any(component["item"] == identity for component in recipe["inputs"]):
                recipes.append(f'* [[{locations[recipe["owner_item"]]}#Recipes|{literal(locations[recipe["owner_item"]])}]]')
        if recipes:
            pages[title] += "\n== Used in ==\n" + "\n".join(sorted(set(recipes))) + "\n"
        if quests:
            main = all(text.startswith("* [[Quests and journal#quest-") for _, text in quests)
            pages[title] += f'\n== {"Main quest" if main else "Quests"} ==\n' + "\n".join(text for _, text in sorted(quests)) + "\n"
        if other:
            pages[title] += "\n== Related pages ==\n" + "\n".join(sorted(set(other))) + "\n"
        if entities[identity]["category"] == "item" and not any(facts[fact["id"]] == title for fact in data["facts"]) and not any(profile["entity"] == identity for profile in details["profiles"]) and identity not in {"item-48", "item-49"}:
            pages[title] += "\nStats: Unknown.\n"

    for entity in entities.values():
        if entity["category"] != "damage_class":
            continue
        uses = defaultdict(set)
        number = int(entity["id"].removeprefix("damage-class-")) if entity["id"].removeprefix("damage-class-").isdigit() else None
        for profile in details["profiles"]:
            for key, label in (("damage-class-id", "Attack"), ("ranged-damage-class-id", "Ranged attack")):
                if number is not None and profile["values"].get(key) == number:
                    uses[profile["entity"]].add(label)
        for source in catalog.get("damage_sources", []):
            if source["damage_type"] == entity["id"]:
                uses[source["entity"]].add(source["delivery"].capitalize())
        text = "\n== Weapons and attacks ==\n"
        if uses:
            text += table(["Source", "Attack"], [
                [listed_entity(identity), ", ".join(sorted(labels))]
                for identity, labels in sorted(uses.items(), key=lambda pair: (entities[pair[0]]["name"], pair[0]))
            ])
        else:
            text += "Weapons and creature attacks: Not documented.\n"
        pages[locations[entity["id"]]] += text
    for source in sorted(catalog.get("damage_sources", []), key=lambda row: (row["entity"], row["damage_type"])):
        pages[locations[source["entity"]]] += (
            "\n== Damage behavior ==\n" + source["delivery"].capitalize() + ": "
            + entity_link(source["damage_type"], entities, locations) + "\n\n" + literal(source["summary"]) + "\n"
        )
    for effect in catalog.get("item_effects", []):
        heading = {"Consumables": "Consumption effects", "Seeds": "Where to plant", "Quest items": "How it's used"}.get(
            item_categories.get(effect["entity"]), "Effects")
        pages[locations[effect["entity"]]] += f"\n== {heading} ==\n" + "\n\n".join(
            literal(paragraph) for paragraph in effect["paragraphs"]
        ) + "\n"

    for history in catalog.get("state_history", []):
        before, after = locations[history["before"]], locations[history["after"]]
        pages[before] += "\n== State history ==\n" + literal(history["summary"]) + "\n"
        pages[before] += f'[[{after}|Revived character]] | [[Quests and journal#{shown[history["quest"]]}|Return to the dead camp]]\n'
        pages[after] += f"\n== State history ==\n[[{before}#State_history|Earlier identity and revival]]\n"

    if "Crafting" in pages and stations:
        pages["Crafting"] += "\n== Crafting methods ==\n" + "\n".join(
            f'* [[{row["title"]}]]' for row in sorted(catalog["stations"], key=lambda row: row["title"])
        ) + "\n"
    for station in catalog.get("stations", []):
        title = station["title"]
        pages[title] += "\n== Crafting here ==\n" + literal(station["summary"]) + "\n"
        reports = station.get("reports", [])
        if station["entity"] is None and not reports and station["id"] != "inventory-crafting":
            pages[title] += "\n== Obtaining or finding ==\n" + known(station["acquisition"]) + "\n"
        elif station["acquisition"] is not None:
            pages[title] += "\n" + literal(station["acquisition"]) + "\n"
        for note in station.get("notes", []):
            pages[title] += "\n" + literal(note) + "\n"
        for report in reports:
            if report["section"] is None:
                pages[title] += "\n" + anchor("report", report["id"]) + literal(report["text"]) + " {{Unverified}}\n"
        variant_sections = [(None, None), *[(row["id"], row["title"]) for row in station.get("variants", [])]]
        for identity, heading in variant_sections:
            if heading:
                pages[title] += "\n" + anchor("variant", station["id"] + "-" + identity) + f"\n=== {literal(heading)} ===\n"
            for report in reports:
                if identity is not None and report["section"] == identity:
                    pages[title] += "\n" + anchor("report", report["id"]) + literal(report["text"]) + " {{Unverified}}\n"
            for image in images:
                if image.get("station") == station["id"] and image.get("variant") == identity:
                    pages[title] += illustration_markup(image)
        if station.get("related_entities"):
            pages[title] += "\nRelated pages: " + " | ".join(listed_entity(identity) for identity in station["related_entities"]) + "\n"
            for identity in station["related_entities"]:
                if entities[identity]["category"] == "being":
                    pages[locations[identity]] += f'\n== Workstation ==\n[[{title}]]\n'
        if station.get("related_stations"):
            pages[title] += "\n== Alternatives ==\n" + " | ".join(
                f'[[{next(s["title"] for s in catalog["stations"] if s["id"] == identity)}|Alternative crafting method]]'
                for identity in station["related_stations"]
            ) + "\n"
        if station.get("quest_entries"):
            pages[title] += "\nRelated journal: " + " | ".join(
                f'[[Quests and journal#{shown[identity]}|{literal(next(entry["title"] for entry in entries if entry["id"] == identity))}]]'
                for identity in station["quest_entries"]
            ) + "\n"
        targets = set()
        for entry in entries:
            if entry["kind"] == "recipe" and entry["details"]["station"] in station["methods"]:
                targets.add(owners[entry["id"]])
        targets.update(locations[recipe["owner_item"]] for recipe in catalog.get("construction_recipes", [])
                       if recipe["station_id"] == station["id"])
        rows = ["{{:" + owner + "|view=recipes|station=" + station["id"] + "}}\n" for owner in sorted(targets)]
        pages[title] += "\n== What you can craft ==\n" + html_table(
            ["Ingredients", "Output", "Crafting method", "Base cost", "Conditions"], rows,
        )
    pages["Source provenance"] = "#REDIRECT [[Game mechanics]]\n"
    if "Version 0.9.0.0" in pages:
        # 0.8.9.9 was 0.9.0.0's public test; its old title redirects.
        pages["Version 0.8.9.9"] = "#REDIRECT [[Version 0.9.0.0#Public_test_build]]\n"
    if "Versions" in pages:
        pages["Version history"] = pages["Patch notes"] = "#REDIRECT [[Versions]]\n"
    if "Starting equipment" not in pages:
        pages["Getting started"] = "#REDIRECT [[Main Page]]\n"
    if "currency" in catalog:
        pages["Currency and trading"] = currency_page(catalog["currency"], entities, locations)
        portal_extra.add("Currency and trading")
        if "Merchants" in pages:
            pages["Merchants"] += "\n[[Currency and trading|Currency, coin weights, and trading]]\n"
        for entry in entries:
            if entry["kind"] == "merchant" and "[[Currency and trading" not in pages[owners[entry["id"]]]:
                pages[owners[entry["id"]]] += "\n[[Currency and trading|How prices, condition, and change work]]\n"
    version_history = defaultdict(list)
    for title in sorted((title for title in PAGE_FILES if title.startswith("Version ")),
                        key=lambda title: tuple(map(int, title.removeprefix("Version ").split(".")))):
        section, labels = None, {}
        for line in pages[title].splitlines():
            if line.startswith("== "):
                section = line.strip("= ")
            for target in re.findall(r"\[\[([^\]|#]+)", line):
                if section in ("New content", "Changes") and target in pages and target not in {title, *PAGE_FILES} \
                        and not pages[target].startswith("#REDIRECT"):
                    labels[target] = "Changed" if section == "Changes" else labels.get(target, "New")
        for target, label in sorted(labels.items()):
            if label == "New":
                pages[target] += f"\nNew in [[{title}|{title.lower()}]].\n"
            else:
                version_history[target].append(f"[[{title}|{title.lower()}]]")
    for target, versions in version_history.items():
        pages[target] += "\nVersion history: " + " &middot; ".join(versions) + ".\n"
    categories = category_definitions(data, catalog)
    memberships = defaultdict(set)

    def add_membership(title, category):
        if category in memberships[title]:
            return
        memberships[title].add(category)
        for parent in categories[category]["parents"]:
            add_membership(title, parent)

    for category, row in categories.items():
        for identity in row["members"]:
            add_membership(locations[identity], category)
    for title, assigned in sorted(memberships.items()):
        pages[title] += "\n" + " ".join(f"[[Category:{category}]]" for category in sorted(assigned)) + "\n"
    for category, row in sorted(categories.items()):
        text = f"[[{row['index']}|Index]] | [[Main Page]]\n\n"
        text += linked_prose(row["summary"], {title: ":Category:" + title for title in categories}) + "\n"
        if category == "Merchants":
            text += "\n[[Merchants|Merchant index]]\n"
            if catalog.get("currency", {}).get("standard_merchants"):
                text += "\n== Trading rules ==\n{{:Currency and trading|view=stock}}\n"
        if row["parents"]:
            text += "\nParent categories: " + " | ".join(f"[[:Category:{parent}|{parent}]]" for parent in sorted(row["parents"])) + "\n"
        children = sorted(title for title, child in categories.items() if category in child["parents"])
        if children:
            text += "\n== Subcategories ==\n" + "\n".join(f"* [[:Category:{child}|{child}]]" for child in children) + "\n"
        if row["members"]:
            text += "\n== Articles ==\n"
            if category == "Capacity-granting equipment" and capacity_members:
                text += CAPACITY_NOTE + "\n" + capacity_table(row["members"], details, catalog, entities, locations)
            elif category == "Armor":
                for subgroup in armor_groups(catalog):
                    text += f'\n=== {subgroup["title"]} ===\n[[:Category:{subgroup["title"]}|Browse category]]\n'
                    text += "\n".join("* " + listed_entity(identity)
                                      for identity in sorted(subgroup["members"], key=lambda i: armor_order(entities[i]["name"], profile_values[i]))) + "\n"
            elif category in SECTIONS:
                for label, members, slots in clothing_subgroups(catalog, row["members"], category):
                    text += f"\n=== {label} ===\n"
                    text += " | ".join(f"[[:Category:{slot}|{'Browse category' if slot == label else slot}]]" for slot in slots) + "\n"
                    text += "\n".join("* " + listed_entity(identity)
                                      for identity in sorted(members, key=lambda i: browse_key(locations[i], entities[i]))) + "\n"
            elif category in INGREDIENT_METHODS:
                text += ingredient_table(category, ingredients, entities, locations)
            else:
                armor = set(row["members"]) <= {i for g in armor_groups(catalog) for i in g["members"]}
                text += "\n".join("* " + listed_entity(identity) for identity in (sorted(row["members"], key=lambda i: story_order(entities[i])) if category == "Quest items" else sorted(row["members"], key=lambda i: armor_order(
                    entities[i]["name"], profile_values[i]) if armor else browse_key(locations[i], entities[i])))) + "\n"
            if category != "Capacity-granting equipment" and set(row["members"]) & capacity_members:
                text += "\n== Capacity bonuses ==\n" + capacity_table(row["members"], details, catalog, entities, locations)
                text += "\n[[Items#Capacity-granting_equipment|How added inventory capacity works]].\n"
        if category in {group["title"] for group in faction_groups(catalog)}:
            text += "\n[[Bestiary#Aggression_rules|Normal target selection, same-faction exceptions and retaliation]].\n"
        if category == "Recipe ingredients" or category in INGREDIENT_METHODS:
            text += "\n[[Items#Recipe_ingredients_by_acquisition|Browse ingredients by acquisition]] | [[:Category:Crafting materials|Material families]]\n"
        elif category == "Crafting materials" and ingredients:
            text += "\n[[Items#Recipe_ingredients_by_acquisition|Find recipe ingredients by acquisition]] | [[:Category:Recipe ingredients|All recipe ingredients]]\n"
        text += "\n" + " ".join(f"[[Category:{parent}]]" for parent in sorted(row["parents"])) + "\n"
        pages["Category:" + category] = text
        if category == row["index"]:
            pages[row["index"]] += f'\n[[:Category:{category}|Browse the category hierarchy]]\n'
    if catalog.get("taxonomy") and "Items" in categories and "Miscellaneous items" not in categories:
        pages["Category:Miscellaneous items"] = "#REDIRECT [[Items]]\n"
    if "Belts and backpacks" in categories:
        pages["Category:Carrying equipment"] = "#REDIRECT [[:Category:Belts and backpacks]]\n"
    if any(any("{{" + name + "|" in text for name in ("Coins", "Health grid", "Attack grid", "Creature", "Item", "Tile")) for text in pages.values()):
        coin_icons = {}
        needs_coins = any("{{Coins|" in text for text in pages.values())
        for name, identity in (("copper", "item-72"), ("silver", "item-73"), ("gold", "item-74")):
            image = image_for(identity, images)
            if image is None:
                if needs_coins:
                    raise DataError(f"Coins: an approved {name} coin illustration is required")
                continue
            coin_icons[name] = pixel_image(image, 20, 20, "", name.capitalize() + " coin")
        creature_markup = {}
        for identity in sorted(creatures):
            title = locations[identity]
            image = image_for(identity, images)
            link = f"[[{title}|{literal(title)}]]"
            creature_markup[title] = (
                pixel_image(image, 32, 32, title, title + " portrait") + " " + link if image is not None
                else link
            )
        item_markup = {}
        for identity in sorted(items):
            image = image_for(identity, images)
            title = locations[identity]
            label = '<span class="mirklurk-item-name" style="min-width:0;">' + entity_link(identity, entities, locations) + "</span>"
            item_markup[title] = (
                '<span style="display:inline-flex;flex:none;">'
                + icon(identity, images, entities, locations) + "</span>" if image else ""
            ) + label
        shields = {armor: health_armor_icon(armor, images) for armor in HEALTH_ARMOR_ICONS
                   if any(image.get("health_armor") == armor for image in images)
                   or any(grid["kind"] == "health" and any(cell and cell["armor"] == armor for row in grid["rows"] for cell in row)
                          for grid in details.get("grids", []))}
        tile_markup = {}
        for title in sorted(tile_titles):
            link = f"[[{title}|{literal(title)}]]"
            tile_markup[title] = (
                pixel_image(tile_images[title], 32, 32, title, title + " tile") + " " + link
                if title in tile_images else link
            )
        pages.update(display_pages(root, coin_icons, shields,
                                   creature_markup, item_markup, tile_markup))
    for topics in npc_dialogue.values():
        for topic in topics:
            for link in topic["links"]:
                title, separator, part = link["target"].partition("#")
                if title not in pages or (separator and f'id="{part}"' not in pages[title]):
                    raise DataError(f'NPC dialogue: missing linked page or explicit anchor: {link["target"]}')
    compose_portals(pages, portal_extra, images, entities, (catalog, locations, creatures, items, profile_values))

    if full_catalog and "Version 0.9.9.7" in pages and data["game"]["build"] == "0.9.6.5":
        from wiki_tester import add_tester_pages
        add_tester_pages(root, data, pages)

    validate_transclusions(pages)
    validate_anchors(pages, lenient={*PAGE_FILES, *RESEARCH_PAGE_FILES, *TESTER_PAGE_FILES, "NPCs"})
    validate_readable_identifiers(pages)
    validate_display_dependencies(pages)
    return pages
