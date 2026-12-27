# Curated data and provenance

`content/facts/game.json` is a reviewed publication, not an extraction format.
The validator rejects unknown fields, duplicate JSON keys, missing references,
non-finite values, multiline strings, unsupported page/category names, and
oversized records. The entire file is limited to 640 KiB (655360 bytes).
This bounded allowance covers the vetted expanded reference; every other
publication path and size limit remains unchanged.

## Version 1 shape

The root requires `schema_version`, `game`, `sources`, `entities`, and `facts`.
Optional additive arrays `entries` and `illustrations` default to empty when
absent; the original version-1 dataset remains valid without them.
`schema_version` is integer `1`; booleans are not accepted in integer fields.

| Record | Required fields |
| --- | --- |
| `game` | `name` = `MirkLurk`, `developer` = short name or null, `build` = identifier or null, `steam_app_id` = `3972980` |
| Source | `id`, `path`, `sha256`, `build` |
| Entity | `id`, `category`, `name`, `confidence`, `evidence` |
| Skill entity only | Also `group`, referencing an existing `skill_group` entity |
| Fact | `id`, `page`, `entity`, `property`, `value`, `description`, `confidence`, `evidence` |
| Evidence reference | `source`, `section`, `key` |

Arrays may be empty during authoring. Every published entity and fact must cite
one to eight distinct evidence references. Stable record IDs are unique within
their respective arrays and match `[a-z0-9][a-z0-9_.-]{0,79}`.

Categories are `item`, `being`, `nature`, `skill_group`, `skill`, and
`damage_class`. They map to Items, Bestiary, Nature, Skills, and Damage types.
Mechanics facts may target those pages, Game mechanics, or any researched topic
listed below.

`value` permits only JSON booleans and finite numbers with magnitude at most
1,000,000,000,000,000. Include units or necessary context in `property`.
Do not turn a localized ID into an unproven gameplay identifier.
Use `name` for short factual names and `description` for original explanations,
never quotations or copied localization prose.

Text is trimmed, single-line Unicode. Names, labels, section/key identifiers,
and build strings are at most 160 characters; descriptions are at most 500.
Source paths are at most 255 characters.

## Structured research entries

Every entry requires `id`, `kind`, `title`, `summary`, `conditions`, `confidence`,
`evidence`, and `details`. `summary` is original prose of at most 1200 characters;
`conditions` is original text of at most 500 characters or null. Evidence and
confidence cover **every claim in that narrow record**. Split records when the
claims need different evidence or confidence; do not cite one branch of a
function for an entire inferred system.

| `kind` | Required `details` fields |
| --- | --- |
| `quest` | `quest_id`: short source identifier; `stage`: short label or null |
| `merchant` | `merchant`: being entity ID; `item`: item entity ID; `quantity`: positive integer or null; `price`: nonnegative number or null; `currency`: label or null; `location`: original text or null |
| `recipe` | `station`: short label; `inputs` and `outputs`: arrays of `{item, quantity}`; `cost`: `{amount, unit}` or null |
| `loot` | `table`: short trace identifier; `outcome`: item entity ID or null for an explicit empty result; `quantity`: `{min, max}` or null; `weight`: nonnegative number or null; `probability`: number from 0 to 1 or null; `rolls`: `{min, max}` or null |
| `algorithm` | `page`: Weather, Level progression, World generation (also accepts historical World seed logic), Skills, Crafting, or Loot tables; `steps`: one to twenty original prose steps; `fact_ids`: references to existing numeric/boolean fact IDs |

Quest entries paraphrase a **single** localized journal stage. A summary is not
a quotation, and a localized objective alone does not prove a runtime trigger.

Merchant records describe one offer. Random stock quantities may remain null
with the supported range explained precisely in the conditions/summary. A
known numeric price requires a currency/unit label; do not imply a final price
when only a base field is known. Locations may be unknown.

Recipe quantities are positive integers referencing existing item entities.
Inputs may be an empty array only for a documented recipe with no item inputs;
at least one output is required. Repeated input/output items must be combined,
and alternate output variants are separate records. Costs carry an explicit unit.

Loot quantity and roll ranges use nonnegative integers with `min <= max`.
An explicit empty outcome has null quantity or an explicitly recorded zero-to-zero
quantity range. Any positive quantity is rejected for an empty outcome. Weight is rendered as reported:
the builder **never derives or normalizes probabilities**. A numeric probability
requires supporting evidence for that conditional fraction; otherwise use null
and explain the observed selection semantics in original prose. Do not infer
independent rolls or completeness from a partial table.

Algorithm steps describe only the supported trace, not executable code.
Function symbols and field identifiers belong in evidence references; numeric
facts retain their own citations and are linked through readable anchors.

In all these fields, null means **not established**, not zero or no cost.
The exception is the expressly defined null loot outcome, which means a
documented empty result. Do not use it for an unknown item.

Entries map to Quests and journal, Merchants, Crafting, Loot tables, and the
algorithm page. New topic pages and navigation are generated only when at least
one validated entry or fact supports that page. Their authored introductions
are not published as empty completion-shaped placeholders.

Optional illustration metadata and its pending/approved rights gate are
specified in [IMAGES.md](IMAGES.md). Image bytes remain outside Git.

## Source identity

Each source gives an installation-relative INI path or `data.win` and the
lowercase, 64-character SHA-256 of the exact original file bytes. Backslash or
slash separators are accepted and displayed as slashes. Rooted paths, drive
prefixes, empty components, and parent traversal are rejected. The original
file is never committed, embedded in XML, or needed by the builder.

Source hashes are identifiers, not release numbers or licenses. A null `build`
means that the build is unknown. Do not infer a marketed release from an
internal GameMaker project name. Game-level and source-level build fields may
both remain null even when a file's hash is known.

Evidence `section` and `key` identify the original location. An INI citation uses
its section and key. A narrowly reviewed initializer observation may cite a
function **symbol** as section and a field identifier as key; these are location
identifiers, not copied code. The initial snapshot uses private local inspection
only; no decompiled text or extraction dump is part of this repository.

## Confidence semantics

| Value | Meaning |
| --- | --- |
| `observed` | Name or value observed in the cited source; not automatically a gameplay test |
| `localization-described` | Original summary of a mechanic described in local explanatory text, not a runtime-verified formula |
| `inferred` | Qualified interpretation needing confirmation, including literal initializer fields whose effective behavior is untested |

The first snapshot contains 336 entities: 247 items, 36 beings, 16 nature names,
25 skills, five skill groups, and seven damage classes. Its 79 numeric facts
comprise 28 localization-described summaries and 51 initializer observations.
Those counts describe the curated dataset, not the game's reachable content.

The first expanded handoff appends 28 numeric facts and 249 entries without
modifying the original records. It includes 31 quest/journal notes (28 localized
stage paraphrases and three separately qualified runtime notes), 63 merchant
offers, 96 base recipe variants, 27 conditional loot entries, and 32 algorithm
summaries (25 original skill descriptions and seven runtime/topic summaries).
A final bounded death-handler supplement adds 43 qualified base-loot entries and
one algorithm summary, preserving every prior record. Current totals are five
source fingerprints, 336 entities, 107 facts, and 293 entries: 31 quest/journal,
63 merchant, 96 recipe, 70 loot, and 33 algorithm records. Those immutable
records remain in `game.json`; the encyclopedia adds separately reviewed
presentation, profiles, and server-only image metadata.

For that snapshot the wiki operator confirmed installed build `0.8.1.5`,
matching the menu label; its latest-patch assertion was a user report, not an
independent global release check. The 0.8.9.9 update and 0.9.0.0 release
below replace the documented build and records each deliberate amendment to earlier records.
Coverage gaps are stated on the relevant pages. Reviewed creature death handlers
are documented, but base generation is not a guaranteed harvested yield;
runtime harvesting/recovery modifiers and some merchant locations/prices remain
limited or unverified.

The `world-seed-boundaries` override documents world generation for the same
source fingerprint. New-game map allocation
fixes biome types and the fort, ranger, lair and Library zones, while first-entry
terrain generation and later landmark checks depend on exploration. The active
generators do not call the historical reseeding helpers; the internal seed draw
is not a reusable world seed. The original entry and all three numeric
initialization facts are preserved, with the correction and placement evidence
listed separately under Editorial entry evidence. The authored **World generation**
guide owns the initial placement explanation; its supplemental entry owns the
generation sequence and cites the source scope for the guide. NPCs retain their
own detailed location/access prose.

Historical `World seed logic` fact and algorithm destinations resolve to
**World generation** without rewriting `game.json`. The old title is emitted as
a redirect only when the researched topic is present. Its facts and entries
render on the new page with readable anchors, and generated navigation/provenance links target
the new owner. Both titles are reserved against entity-page/alias collisions.

NPC location evidence supplements distinguish Bhato's ordered orthogonal-neighbor
selection from Gurb-Gurb's and Ihar's delayed exterior creation. Alarm 6 is
scheduled before the saved-area early return, so its eligible-area checks also
run on revisits and save loads. The new-world generator guarantees Drowned Fens
and Broken Fens: the former makes Gurb-Gurb's Savage Mirk fallback unnecessary
in ordinary new worlds; Ihar has no alternative-biome fallback. These are
source observations, not measured spawn probabilities or live gameplay tests.

## NPC conversation guidance

An NPC classification may include `dialogue`, an ordered list of one to eight
reviewed topics. Each topic requires a unique `id` and `title`, one to four
original `paragraphs` (at most 1200 characters each), `links`, a boolean `spoiler`,
`confidence`, and `evidence`. Links contain a unique `label` used in the prose and
a `target`: a canonical page title, optionally followed by an explicit readable
anchor such as `Quests and journal#quest-Find_Bhato`. The builder rejects missing destinations and anchors. At most twelve
links are allowed per topic. Each label must match at non-word boundaries in
the prose; longer overlapping labels take precedence, as in the renderer.
These are original summaries, never dialogue
quotations; menu labels such as Information and Advice are short factual names.

The NPC owns its `dialogue-<id>` anchors and guidance. Story-sensitive topics
render collapsed, and no dialogue prose is included in merchant offer views.
Evidence stays in the local audit report's NPC dialogue section. A localized
account of character history is not evidence of a quest or a player ability.
Menu routing establishes which response appears under each option: Viend and
Ihar use Information for responses whose internal keys are 104 and 105; Tain's
briefing is a quest conversation, and Gurb-Gurb's field-kit tip is in Trade.
No missing Wilda dialogue is fabricated from the menu's presence alone.

For the existing `game-data` fingerprint, Eir's curfew explanation follows
`player_endturn` and the screen transition, not an inference from her warning.
The check uses the post-turn clock: hour >= 21 or hour <= 5, including 05:00.
Before main stage 15 it escorts players within 160 pixels (ten tiles) of the
fort reference point; the undercroft uses a separate whole-interior check only
before stage 6. Clay's sample handover reaches stage 6; Eir's conversation after
Viend's return reaches stage 15. Neither midnight nor the recorder handover grants
those permissions. The escort branch does not assign hostile NPC targets; normal
friendly targeting and damage-triggered retaliation remain separate. These are
source observations for build 0.8.1.5, re-checked against 0.8.9.9 and 0.9.0.0, not a live playtest.

The bounded publication allowance for `wiki_render.py` is 108 KiB to cover the
dialogue rendering and destination checks; `tests/test_dialogue.py` is an exact
allowlisted 16 KiB test file. This provenance reference has a 56 KiB allowance
for the added schema, source-scope and version-update documentation. Other limits and historical
research are unchanged.

Ability and dialogue metadata can coexist on one being. Rendering keeps location,
ability (Viend's Healing), dialogue, and stats in that order, with separate audit
records and no ability or dialogue prose in merchant offer views. Their combined
validator uses a 60 KiB `wiki_catalog.py` allowance.

## Version 0.8.9.9 update

On 2026-10-13 the operator installed 0.8.9.9 from the Steam beta branch
`next_version_tester`, a test build released before the official patch.
`game.build`, the currency build confirmation and `acquisition.json` record it,
and the new `data.win` menu label matches. The replaced `data.win` matches the
original `game-data` fingerprint; both builds were decompiled privately and
compared, and no dump is stored here.

New sources `game-data-0899`, `items-en-0899`, `beings-en-0899` and
`ui-en-0899` carry build `0.8.9.9`. The original five source records are
unchanged, and `nature-en` still matches the new `Nature.ini`.

Additions cite the new fingerprints: 24 entities, 43 entries, profiles and
grids for the new entities, a `tile-range` property with range profiles for
the 48 weapons that declare a reach, and catalog pages, classifications,
factions 10 and 11, taxonomy, guides, item effects, merchant profiles and prices.

Earlier records amended on purpose, each re-cited to the 0.8.9.9 fingerprints:

- Entities `being-35` (Unwanted Guard to Survivor) and `skill-1-0` (Fire
  Striker to Fire Bond); the old titles become redirects.
- Facts `master-basher-stun` (1.5 to 1.2 per rank, melee only) and
  `fire-striker-chance` (entity name only).
- Sixteen corpse quantities. `loot_amountchances(a, b)` now draws from `a`
  to `max(a, b)`; it previously reached `a + b - 1`. Calls with `a = 1` are
  unaffected. Also `loot-amount-distribution` (treasure IDs 0-275),
  `skill-1-0-mechanics`, `crafting-station-modifiers` and
  `corpse-budgeted-treasure`, with matching `entry_display` corrections.
- Profiles: six food AP costs, the Iron and Steel Battleaxe attack patterns,
  and the Wilda and Survivor idle-move chances.

Every other existing profile and grid was regenerated from the new item and
being definitions and matched exactly, so unchanged records keep their 0.8.1.5
citations. Acquisition rows, pools and budgets were recomputed the same way.

Pages show 0.8.9.9 values. The authored **Version 0.8.9.9** changelog keeps
the 0.8.1.5 values beside them; the builder adds a "New in" or "Changed in"
link to each existing page linked from its New content or Changes sections.

Reader text names story events instead of the code's numbered main-quest
stages, for example "after you report Scaal's defeat" for stage 30. Clay's
boss form (`being-41`) displays Clay's name, so its page is titled
"Magus Clay (boss)". The new entities gained reviewed artwork on 2026-10-13
(see `docs/IMAGES.md`).

The Survivors' camp uses the same delayed area-entry check as Gurb-Gurb's
hollow and Ihar's wreck: the first outdoor entry into any Savage Mirk while it
does not exist, including revisits and older saves. The Terror spawns only at
night in that area while Wilda's request is active, and never within 16 tiles
of the camp. These are source observations, not live playtests.

## Version 0.9.0.0 release

On 2026-10-14 the operator installed the official 0.9.0.0 patch. The Steam
beta branch was removed, and the 0.8.9.9 `data.win` was not kept. The new
`data.win` (`game-data-0900`, build `0.9.0.0`) was decompiled privately and
compared with the earlier private 0.8.9.9 decompile; no dump is stored here.
The four localization files still match `items-en-0899`, `beings-en-0899`,
`ui-en-0899` and `nature-en`.

Only nine code entries changed and one was added: the version label and save
version, an item-rotation sound, filename-safe new character names, raft
save handling, flying-creature height after a position snap, a container
local-menu condition, a tutorial countdown format, a debug overlay, and a
deferred tile refresh after changing area. No item, being, merchant, recipe,
loot, quest or skill definition changed, so every 0.8.9.9 record and its
citation stands. `game.build`, `acquisition.json` and the currency build
confirmation (now citing `game-data-0900`) record 0.9.0.0.

Reader text now names 0.9.0.0, the official release, as the version that
introduced the 0.8.9.9 content. The changelog moved to **Version 0.9.0.0**,
whose "Public test build" section lists the fixes above; the builder emits
**Version 0.8.9.9** as a redirect to it, and "New in"/"Changed in" links now
name 0.9.0.0. The patch notes' other claims were checked against the
0.8.1.5 and 0.9.0.0 decompiles before being added to the changelog.

Two reader corrections were made at the same time. On **Quests and journal**,
the Survivors' camp steps now sit between journal entries 30 and 31, because
Grand Mother sells Magus' Shard only after Wilda's quest opens her hut. Eir's
"Clay?" topic is marked as dialogue, not a journal entry. Item summaries now
label the value **Value** and link to **Currency and trading**. Merchants
charge that value and pay it for an item in full condition (`UI_Draw_64`
purchase total; `item_get_price` for selling). Thirteen crafted items whose
initializer value is replaced by the `databank_Alarm_1` recipe-value pass now
show the final value in `item-N-value` profiles (`value` property).

## Version 0.9.0.1 update

Patch 0.9.0.1 (2026-10-15) was diffed privately against 0.9.0.0: 12 code
entries changed. `game-data-0901` and new `items`, `beings` and `ui` `-0901`
sources cite each amended record: orb durability 30 and drains, Poison Arrow
II/III values, Magus Clay's armor, Butchery (`butchery-extra-yield`, inferred
from `UI_Draw_64`), off-screen poison and bleeding, and the hood rename. Its
File titles moved without redirects. Save migration of stored orbs is
inferred, not tested.

## Version 0.9.0.2 update

Patch 0.9.0.2 (2026-10-16) was diffed privately against 0.9.0.1: 8 code
entries changed and `obj_menu_Step_1` is new. `game-data-0902` records the new
`data.win`; the English `.ini` files match their 0.9.0.1 fingerprints, and no
reviewed fact or entry changed. The changelog cites `cursor_Draw_73` (per-throw
`item_player_weightloss`), `object_update_light` (`radiusMemory` reset in
daylight) and `obj_menu_Step_1`/`Draw_64` (menu music and particles).

## Version 0.9.1.0 update

Patch 0.9.1.0 (2026-10-21) was diffed privately against 0.9.0.2: 23 code
entries changed and `item_correct_weighloss` is new. `game-data-0910`,
`items-en-0910` and `ui-en-0910` record the new `data.win`, `Items.ini` and
`UI.ini`; `Bestiary.ini` and `Nature.ini` match `beings-en-0901` and
`nature-en`. Every patch-note claim was checked against the decompile.

Additions cite the new fingerprints: entities `item-276` (Flint (Large)) and
`item-277` (Flint Dagger), their profiles, range and melee grid, the
personal-menu recipe, and five `loot-N-flint-large-bonus` entries for tables
50, 51, 54, 55 and 64 (`loot_generate`, 2.5%). New entries are appended after
the existing ones. Flint Dagger joins the `skeleton-outdoors` and
`unwanted-remains` pools: a model of `treasure_get_lootarray` (now
`irandom(277)`) reproduced all eleven existing pools exactly before it was
applied to the new IDs; type-18 materials and values under the corpse minimums
keep Flint (Large) out of every pool. Its listed weight is the literal 0.55;
the recipe pass makes the real weight 0.35 x 70 / 100, an exact .5 tie that
GameMaker rounds to 0.24 or 0.25, so readers see "about a quarter".

Amended on purpose: the eight seed initializers (`apCost` 8 to 6) and the
Elderberry, Turnip, Watercress, Willow, Cypress and Trollgnarl seed recipes
(`craftCost`); `loot-amount-distribution` (IDs 0-277); the treasure pools'
`irandom` citations; the Tailor-Made display and three vest item effects
(`item_is_armor` excludes items 196-198); the trade-durability rule
(`item_get_price` and `container_time_pass` skip type 25); a journal stage 8
display (`manager_area_Alarm_4` clears other unseen beings); and the Controls,
Planting, Vast Waters and Rift-Thorn Mire guides (`camera_Step_0`,
`rm_int_Create`, `obj_menu_Draw_64`, `manager_area_Alarm_2`). The test
handoff lists the six seed recipes with the other amended entries.

## Version 0.9.1.2 update

Patch 0.9.1.2 (2026-10-22) was diffed privately against 0.9.1.0: 9 code
entries changed and none are new. `game-data-0912` records the new `data.win`;
the English `.ini` files match their 0.9.1.0 fingerprints, and no reviewed fact
or entry changed beyond the documented build. The changelog cites `cursor_Step_1`
(cursor clamp skipped where `tile_is_visible`), `tile_is_in_rangedarray` (range,
visibility and `collision_line_tile` check before `rangedAvArray`),
`cursor_resolve_highlight` (`collision_point`, 4 px) and `obj_menu_Draw_64`
(particle fade). `obj_player_Create_0` raises `scoutRange` from 240 to 512; its
only daylight use is that clamp. A blanked, unreferenced `spr_logo` frame is not
documented. The authored **Versions** page indexes the changelogs.

## Version 0.9.2.0 update

Patch 0.9.2.0 (2026-10-29 UTC) was compared privately with 0.9.1.2: 17 code
entries changed, none were added, and there are no new entities, recipes,
world-generation rules or item icons. `game-data-0920` fingerprints the new
binary; `items-en-0920` and `ui-en-0920` fingerprint the regenerated English
files. Bestiary still matches `beings-en-0901`; Nature is unchanged.

`gml_Object_databank_Alarm_1` supplies `blockChance` for item 118 (10%),
items 0 and 1 (8%), and items 50 and 58 (12%); items 41, 96 and 212 have
`stackLimit` 3. Their initializer profiles are amended in place and cited
to the new build. Static torch damage remains Fire: the lit-state override
in `gml_Object_obj_player_Step_0` supplies Blunt for unlit attacks.
`item_stack_match`, `item_fits` and `item_stack` in
`gml_GlobalScript_scr_items`, plus both UI stack paths in
`gml_Object_UI_Draw_64`, require exactly matching fuel and durability.

`gml_Object_databank_Alarm_3` supplies creature `blockChance` for beings 31
(5%), 15/18/5/12 (10%), 16 (7.5%), 6 (15%) and 35 (20%). Being 15's
`dodgeChance` also changes from 12% to 10%, not separately announced.
These eight profiles retain their other values. `player_get_block` in
`gml_GlobalScript_scr_basic_useful` confirms the shield base plus 2.5
percentage points per Shield Savant rank. The amended `shield-savant-block`
fact and `skill-3-4-mechanics` entry now cite that runtime calculation and
the new UI description, with inferred confidence. `being_blocks_attack`
and `being_attacks_target` in `gml_GlobalScript_scr_ai_related` establish
whole-attack blocking and shield wear; `loot_amountchances` in
`gml_GlobalScript_scr_items` establishes the 75%/25% split for 1/2 durability.
Item effects and Combat basics explain this separately from armor.

Controls and Placing objects cover the weight and rotation changes, citing
`load_player` in `gml_GlobalScript_scr_saveload`, `item_add`,
`item_add_and_resize`, `item_correct_weighloss`, `item_removed` and
`itemgrid_struct_psynch` in `gml_GlobalScript_scr_items`, and `inventory_sort`
and `player_has_item` in `gml_GlobalScript_scr_basic_useful`.
The changelog distinguishes the optional container `alpha` save field,
read conditionally by `load_containers`, from the water-landing changes
in `gml_Object_obj_container_Step_0` and its shadow draw event.
`attack_aftermath` and `attacker_evades_me` establish missed-attack reactions;
the blocked-attack reaction in `being_attacks_target` does not use that
stealth check. Blend Into Nature remains 6.5% per rank.

Menu version display/check entries confirm the build label. The changelog
also distinguishes unannounced hover-sound and logo changes; those are not
new item art. Normal starting equipment, loot, merchants, prices, weights,
durability maxima, fuel durations and crafting records remain unchanged.

## Version 0.9.5.0 update

Patch 0.9.5.0 (2026-11-05 UTC) was compared privately with 0.9.2.0.
Thirty-nine of 284 code entries changed, with none added or removed.
`game-data-0950`, `items-en-0950`, `ui-en-0950` and `beings-en-0950`
identify the binary and regenerated English files; Nature is unchanged.
Source material remains private; only curated facts and entry/field references
are published. The Steam announcement and installed menu agree on the version.

`gml_Object_databank_Alarm_1` defines items 278 and 279, Snail Shell Shard and
Intact Snail Shell. Their literal profiles, equipment cost, item values,
categories and external image metadata are new. No recipes are defined.
The same initializer excludes Improvised Bedroll 257 from recipe-derived weight
and removes Flint Dagger 277's metal repair category. Item 0's new English name
is Wooden Buckler; the old title redirects and both File titles move without
changing their hashes. Reserved names 280-283 have no item definitions or sources.

`gml_Object_databank_Alarm_3` defines beings 42 and 43 and adds Toadkin 21's
10% block chance. `being_initiate` in `gml_GlobalScript_scr_basic_useful`
establishes their exact HP shapes and inherent armor, separately from static
armor. `gml_Object_manager_area_Step_0` and `gml_Object_obj_being_Step_0`
establish Shaman healing and Snail armor restoration every third own turn.
The former restores lost HP, not burnt cells; the latter restores only living
shell cells' armor. `gml_Object_manager_area_Alarm_4` adds the independent
20% Shaman companion roll. Normal initialization substitutes Snails for selected
Slugs outside area 0 (55% in area 5; 22.5% elsewhere).
`gml_Object_obj_being_Alarm_0` supplies three new explicit corpse entries and
the Shaman's class-5 budgeted treasure. All eleven prior treasure pools are
reconstructed before adding eligible shell memberships; the Shaman's new pool
retains the one-cell, type and budget restrictions. No equal per-item odds are
inferred from eligibility. `loot_amountchances` supplies nonuniform quantities.
As with existing budgeted drops, Random treasure owns the candidate list;
Toadkin Shaman loot supplies the source context on all six eligible item pages.

Amended Strider, Amphibian, Firm Grip, Slow Metabolism, Body Warmth and Pack
Mule entries cite `being_steps_here`, `tile_get_penalty`,
`tile_get_penalty_water`, `tile_get_moment`, `player_get_stat_changes` and
`player_get_carrymax`. The Firm Grip numeric fact changes from 6 to 8.
Hunger's unskilled wellbeing penalty worsens to 1.5 percentage points; the
two wellbeing skills apply their every-third-rank multipliers before rounding.
Movement AP selects one penalty grid, whereas routing still sums both.
Terrain guides no longer derive AP from animation speed.

Death and Difficulty cite creation, draw and save/load handlers plus
`gml_Object_manager_day_Step_0`: default mode 1 for creation and absent old
save fields, deletion at death-menu creation, and qualified crawl recovery
before the ensuing end turn. Crafting cites the two nearby-container helpers,
`player_inventory_lose_reqs`, `item_get_real_craftcost` and UI parent fallback:
24-pixel radius, corpse exclusion, component saving and AP rounding/debt.
Rain cites `player_rained_upon` and container updates, not new waterproof stats.
Other changed guides cover the Add Armor threshold, path cleanup, tent/log
occupancy, NPC advice and ultrawide correction. The changelog records remaining
presentation, audio and backward-compatible identifier fixes, distinguishing
silent changes and avoiding claims of unchanged complete seeded output.

The catalog byte budget increases from 528 to 576 KiB for the two creature
abilities, four entity pages, acquisition context and revised mechanics guides.
Publication and schema limits remain enforced.
The publication caps also grow deliberately: provenance 64 to 72 KiB, image
documentation 36 to 40 KiB and catalog regression tests 76 to 84 KiB.

## Version 0.9.5.3 update

Patch 0.9.5.3 (2026-11-06 UTC, Steam build 26484105) is compared directly
with the previously analyzed and published 0.9.5.0. Nine of 284 code entries
changed, none were added or removed. `game-data-0953` identifies the new binary.
The installed menu, new-game version check and save version agree. A fresh
three-minute title-screen run regenerated the English files; all four hashes
match the existing sources, so no duplicate localization sources are added.
The executable SHA-256 is
`521786cbfc536284be99a3f3e473492a69f9e632aa967974d71150f0554c00b5`.
The announcement's later edits are documented cumulatively, not assigned to
unverified intermediate hotfixes.

`gml_GlobalScript_scr_basic_useful.player_item_consume` now grants raw Wakebug
241 three focus percentage points through the existing capped helper. The
earlier Bursthopper 243 stamina branch remains reachable; its old later focus
branch was unreachable. Grilled Wakebug 244 gains no focus effect. Wakebug,
Foods and Focus now state those distinctions.

`gml_Object_UI_Draw_64` gates same-kind stack merging on `stackLimit > 1`
in both equipment routes, preserving normal swap AP checks and torch handling.
The fire menu requires tinder plus either both spark components or positive
`fireSelfC`; wetness and a positive final chance still matter. The equip-cost
icon uses scaled text width. Controls and Fire reflect these fixes.

`gml_Object_obj_player_Step_0` clamps focus interpolation at its target and
resets `focusDiff`. Ground rest and all sleeper modes require both alarms
negative and the player's turn; their nominal recovery constants are unchanged.
Focus and Resting cite these guards. `station_turnpass` in
`gml_GlobalScript_scr_smartones` accepts an optional held-light flag; only the
area-return caller in `gml_Object_obj_screenfader_Step_0` passes false.
Fire and all three torch effects distinguish held fuel from placed-station
catch-up and ordinary turns.

The version page also records silent Russian/Chinese font routing in
`gml_GlobalScript_scr_text_related.font_lan_match` without claiming complete
translations. The Iron Cudgel weapon animation loses seven opaque pixels in
one frame. Unused new spider art is not a released being. All 266 item, 44 being
and 19 nature definitions, recipes, loot, merchants and world-layout algorithms
remain unchanged; no entity or icon sweep, import or File move is needed.
Existing 0.9.5.0 artwork and completed backup provenance are preserved.

## Version 0.9.5.5 update

Patch 0.9.5.5 (2026-11-11 UTC, Steam build 26586914) is compared directly
with analyzed and published 0.9.5.3. Of 284 code entries, 26 changed and none
were added or removed. `game-data-0955` records binary SHA-256
`5c616834e7aff0567c0e6f152d9bc5c1db61e12dd50af98a33e5adc5f3c4d3ff`.
The executable SHA-256 is
`400452c8412c741e64a953a28e8904c1eddd89114b71c31730ad8797c3595171`.
Menu, new-game check and save version agree. No intermediate release attribution
is inferred.

A fresh three-minute owned title-screen run regenerated Items, UI and Bestiary
with their existing hashes and produced Keys. `keys-en-0955` fingerprints that
new file. The startup writer no longer rewrites Nature: its pre/post content
hash and modification time match, so the existing `nature-en` source is retained,
not described as regenerated. No duplicate sources are added for unchanged files.

Sharp and Poison cite the height-based `statuseffects_find` scan in
`gml_GlobalScript_scr_gen_ingamers`; Combat basics cites the complete
`being_ao_check` geometry refresh in `gml_GlobalScript_scr_ai_related`.
Controls cites half-stack floor rounding in `gml_Object_UI_Draw_64` and localized
mouse names in `gml_GlobalScript_scr_text_related`, including the remaining
second-side-button lookup error. The new Keys source identifies those labels
without reproducing the language file.

Fire and the amended `skill-1-0-mechanics` record distinguish paired spark
bonuses and the Fire Bond gate from tinder, wetness and flame help in
`gml_Object_UI_Draw_64`. Crafting's authored layout note cites that menu context
and `gml_GlobalScript_scr_items.item_draw_info` on the version page's comparison.
Death cites the Crawl branch in `gml_Object_obj_menu_Draw_64`, including its
post-relocation zero-HP guard and separate recovery rolls, and the count-respecting
distinct-cell `being_heal_burnt` helper. Save-list icon rebuilding is in
`gml_Object_obj_menu_Alarm_11`.

Resting cites sleeper entry's `free_tile` call in `gml_Object_UI_Draw_64`
and all state-19 wetness ticks in `gml_Object_obj_player_Step_0`. Weather cites
`player_rained_upon` and `player_gets_all_wet` in
`gml_GlobalScript_scr_basic_useful`: sleeping gear's incoming-rain factor is
`1 - waterproof / 2`, before existing filters, and both bag-transfer directions
use half the item-area share. `wet_transfer` preserves absorption and target
waterproofing constraints.

Placing objects cites the full footprint, anchor, canopy and raft branches in
`gml_Object_cursor_Draw_73`, including the 40-to-56-world-pixel midpoint range.
Signed canopy shade loops are in `gml_Object_obj_station_Step_0`.
Planting and Fort Solid Shorehold replace the obsolete 104-pixel exclusion
with `nature_can_grow`'s 164-pixel radius and explicit placement flag:
through quest stage 22 the exclusion applies to player planting too; later,
only default/natural callers retain its 90% exclusion roll. World generation
also records the removed pit pass in `dungeonlike_areas` for area types 24/25,
not 26, and the resulting random-stream change. Saved terrain is not migrated.

The version page labels silent Unicode filename, Chinese wrapping/case,
font-rebuild and menu-audio changes separately from the announcement.
Font glyph coverage is not translation completeness. All 413 sound assets and
the 266 item, 44 being and 19 nature definitions are unchanged. Seven sprite
frames changed: four flags, two container-information buttons and one Iron
Cudgel weapon frame. The cudgel's unchanged inventory binding is
`itemDB[157].sprite/pic`, `spr_ui_items16x48` frame 16, not the weapon frame.
None of the changed frames supplies a wiki illustration. Profiles, grids,
illustration hashes, recipes, loot and merchants remain intact; no File import,
move or host runtime change is warranted. Earlier artwork and backup provenance
remain historical, not claimed as new evidence.

## Version 0.9.5.6 update

Installed Steam build 26612189 identifies itself as 0.9.5.6 in
`gml_Object_obj_menu_Create_0.versionString`,
`gml_Object_obj_menu_Step_0.manager_area.versionCheck` and
`gml_GlobalScript_scr_saveload.save_player.VERSION`. `game-data-0956` records
binary SHA-256
`c7937f7a13e2070d1faefebcb3b3905800761b90337d2782e80d29bd24487dff`.
The executable SHA-256 is
`deadc6c8f957fc466d230469dfeffde309dc2be8eb6b8225af097d3831ecddd4`;
its changed hash alone is not evidence of native gameplay or generation changes.

The associated official Steam announcement, **Simplified Chinese now available!**
(gid `1849192144182101`), was posted on 2026-11-12 at 08:55:03 UTC.
It does not name 0.9.5.6. The version page uses its UTC calendar date as an
associated announcement date, not an exact binary-release timestamp. The
announcement confirms availability and requests font/translation issue reports;
the author's Google Translate attribution does not establish independent
linguistic accuracy or complete coverage.

The direct 0.9.5.5-to-0.9.5.6 comparison fingerprints all 284 code entries:
six changed, none added or removed. The three version entries above are joined
by `gml_Object_obj_being_Destroy_0`, `gml_Object_obj_tree_Destroy_0` and
`gml_Object_obj_menu_Draw_64`. Both destructors free an allocated audio emitter
inside the existing non-sentinel guard after muting it. Existing sound stopping,
path/grid destruction and tree cleanup remain. The menu language indicator
draws two existing flag frames instead of one. Directory-based language
selection and Chinese font routing are unchanged.

Changed-entry SHA-256 identities (entry names omit the common `gml_` prefix):

| Entry | SHA-256 |
| --- | --- |
| `GlobalScript_scr_saveload` | `85f767717fffc820954eb5bfef25b09c9e0a4e30dd274e0062f1c3fd86854386` |
| `Object_obj_being_Destroy_0` | `864d8ac79b92a37a7bb2a04032ca8efe81fc45e88ffa4934e4e737fa2b81376d` |
| `Object_obj_menu_Create_0` | `90862017a8ea3fd46cbc460299f382a9439f3f6bc753d4c6a2582cb3b20643b1` |
| `Object_obj_menu_Draw_64` | `23d0243e994bff3ddf4f5b48bf35cb94ef94c7c0223d4ac41b1f06356f1ae46b` |
| `Object_obj_menu_Step_0` | `0838fc949355b3af6c8090ceefce591ec76f52571678f12252ca69bcc4922ee4` |
| `Object_obj_tree_Destroy_0` | `9de1cacfc109b83309072735bf20588f827873baca98e6ebfafa3a9598c00986` |

A fresh owned three-minute title-screen run regenerated English Items, UI,
Bestiary and Keys with their existing fingerprints. English Nature retained its
known hash and timestamp: it was not regenerated. Four Chinese files were
present before launch with unchanged pre/post hashes and timestamps. New
language-scoped sources `items-zh-0956`, `beings-zh-0956`, `ui-zh-0956` and
`keys-zh-0956` fingerprint these packaged assets without copying their text or
replacing English entity-name citations. No Chinese Nature file was present.
The startup writer is byte-identical to 0.9.5.5, so no duplicate English
fingerprints or invented regeneration claims are added.

The existing SimSun font grows from 2,162 to 2,169 glyphs, with no removals.
This is character coverage, not a new font or translation-quality audit.
The embedded `spr_achievements` resource grows from five 48-by-48 frames to
nine 64-by-64 frames. No unlock identifier or condition is added in the complete
code/string comparison; this does not prove four new live Steam achievements.
All other 4,101 normalized sprite frames and all 413 sounds are unchanged.

The 266 item, 44 being and 19 nature definitions, all gameplay/generation
entries, recipes, loot, merchants, quests and skills remain unchanged from
0.9.5.5. The earlier fort164 and first/second rift-depth pit rules are retained,
not reattributed. Profiles, grids, illustrations and acquisition mechanics
remain intact. No new entity, File import, move, runtime deployment or host
maintenance is required. Previous publication and backup evidence remains
historical; unrelated operational authorization gates are not cleared here.

## Version 0.9.6.5 update

Steam build 26778843 identifies itself as 0.9.6.5 in the menu display,
new-world version check and saved-player VERSION. `game-data-0965` records
binary SHA-256 `5e7e0cd817151c9f4e76c12ce0575c87bb21e16fb9b1e3100f22d5afb85bca0a`.
The executable fingerprint is
`6b658ef56eaa64c5f1bb4898cd054b42ca40ec2c6920a90e0ea90424d4f72d99`;
no native behavior is inferred from that hash.

The latest version-named Steam announcement (gid `1849827110427476`) was posted
on 2026-11-19 at 08:13:21 UTC. Intervening announcements name 0.9.6.0
(16 November, gid `1849458702688760`), 0.9.6.1 (17 November,
gid `1849458702692481`) and 0.9.6.2 (18 November, Portuguese-availability
body, gid `1849827110422859`). The comparison is directly from 0.9.5.6
to the installed 0.9.6.5 binary. Announcement attribution is not a claim
that intermediate binaries were individually installed or analyzed.
Each announcement now has a separate Version page and dated Versions-index
row. The 0.9.6.2 version is named in the Portuguese announcement's body,
not its title. Announcement-specific changes stay on their respective pages;
unattributed source findings remain under "Changes observed by 0.9.6.5",
explicitly bounded to the 0.9.5.6-to-0.9.6.5 comparison. This section is
outside the New content/Changes headings that generate introduction footers,
so it does not assign the spiders, changed item art or other source-only
findings to an unverified release. Gameplay records and artwork are unchanged
by this history reorganization.

All 284 entries were fingerprinted: 35 changed, none added or removed.
The three new item definitions are Spider Meat (284), Grilled Spider Meat
(285) and Spider Silk (286). Their English names cite `items-en-0965`;
initializer profiles and current unit prices cite `databank_Alarm_1`.
The grilled definition has a one-meat, one-output, 2.4-AP recipe and
postprocessed weight 0.18 kg, but the complete Campfire menu in
`scr_menu_related.menu_psynch` does not add 285. Its recipe remains prose
with an access qualification, not an invented station-specific recipe row.
No recipe consuming silk was found.

Mirk Lurker (45) and Deathlob (46) names cite `beings-en-0965`.
Their profiles, attack grids and health shapes use `databank_Alarm_3`
and the complete `scr_basic_useful.being_initiate` initialization.
Mirk Lurker has 12 HP cells without inherent armor; Deathlob has 25 HP cells
and six inherent armor layers. New conditional corpse entries preserve
the fixed three-meat Mirk Lurker drop and biased silk/meat quantities,
including Deathlob's overstack splitting. The shared turn counter advances
per being-turn processing, not per strike: the poison thresholds in
`obj_being_Step_0` are documented separately from localization descriptions.

The six Geomancer initializer changes are XP 300 to 200, armor 15 to 20,
health size 5x3 to 5x4, detection 7 to 10, ranged distance 8 to 10,
and ranged-center pattern 0.1 to 1.2. Its health/ranged grids and pattern
totals change accordingly; other melee and shield values retain provenance.

`manager_area_Alarm_2` consumes a new chance(0.333) draw only after an
ordinary cave candidate passes collision checks, but its body is empty.
Only `scr_mapcreations.create_solid` maps the special entrance sprite to
area 13; normal generation does not select that sprite. Normal spider-cave
access is explicitly unconfirmed, not a one-third cave-conversion claim.
The latent area generator, webs, movement penalties and conditional treasure
are distinguished from ordinary world reachability. New-location autosaves
do not imply redesigned Gurb-Gurb, Ihar or camp placements.

Treasure candidate IDs extend through 287. That is not a fourth new item:
287 is a special container, and equipment 280-283 remains undefined.
The twelve prior pool eligibility sets were reconstructed before extending
the unrestricted Unwanted pool with 285/286 and Survivor pool with 286.
Ordinary food/material exclusions preserve all other pool memberships.
The amount algorithm and candidate-bound citations advance to this build.
The conditional Webbed treasure source records its separate 8-20 silk
addition and a thirteenth pool with 87 candidates. Its configured 7.5-45
budget reaches integer results 7-44: the half-step loop ends at 44.5 and
`i_r` delegates to `irandom_range`. The 714 total eligibility memberships
do not imply ordinary access to this special container.

Original current prose covers the announced borderless/resolution/windowed
zoom changes, nearby fuel, scrolling, popup merging, same-parent inventory
linking, narrower generic melee allowance, rest path halt, Ihar's exit
boundary, dead-menu removal, boat bobbing and FPS alignment. Empty JSON
and zero-size-buffer handling remain bounded robustness changes, not a
claim that all save failures or rare torch crashes are eliminated.

All five English INIs were freshly regenerated in the owned title-screen
run: Nature's content hash is unchanged, but the Nature writer is restored.
The 0.9.5.5/0.9.5.6 retained-Nature lifecycle does not apply to this build.
Twenty files span English, Chinese, Spanish and Portuguese (Brazil).
Non-English files are packaged translations; startup only inserts a missing
Menus/Borderless key. Spanish UI underwent that limited migration in this
run. New language-scoped hashes record changed or newly present files;
existing identical hashes remain shared, including English Nature and Keys
and Chinese Keys. Neither raw translations nor linguistic accuracy claims
are published. SimSun adds 48 glyphs (2169 to 2217), CI GameDev adds 17
(123 to 140); other font inventories remain unchanged.

New spider/web audio and animation and achievement-art changes do not
establish new live achievement unlocks, another defined spider, or usable
undefined equipment. Only exact initializer-mapped illustration frames
are considered for the separate guarded import described in IMAGES.md.
No runtime redeployment is required by this content update.

Changed-entry SHA-256 identities (common `gml_` prefix omitted):

| Entry | SHA-256 |
| --- | --- |
| `GlobalScript_scr_ai_related` | `33a247dfc0bdb2b0dde8df9b0003887d746bbcf196b287b19a1dff082a2924d7` |
| `GlobalScript_scr_basic_useful` | `6abef285aaf0eccb90fb23885dc69a264159619e4f9f29eafc289ee8a7424acc` |
| `GlobalScript_scr_items` | `d13d461340f5071750dc7638da9743b3618e73c11d6d57e86cc0d5240c5d117c` |
| `GlobalScript_scr_map_and_weather` | `c1526901a68e9192a0fc791055437b7382a40a7977245efc813c89e1a352da6a` |
| `GlobalScript_scr_mapcreations` | `dcc981a2f78e10253dda40f49134251a390363dd54c967c7aa5cace318aec1c3` |
| `GlobalScript_scr_menu_related` | `e812f67d0cd29c67980fe4f5a7b18ec2cdd287099adb0b460b8546e594be7e7c` |
| `GlobalScript_scr_pathfinding` | `b9e952301e14b270d33c6c62ce1c8d4a5adc0ba92427e631ddcb6537478d355b` |
| `GlobalScript_scr_popups_and_effects` | `b4b26bd711d65a9179413d630c46ead5f8e4da94f12cc9e0abffe1dca3ab9f3c` |
| `GlobalScript_scr_saveload` | `7efb08787343d443e89d0e7215f616d0501468422cca67de4888eb3942829ea1` |
| `GlobalScript_scr_smartones` | `528254e4a2e71efbca7751818f0978a3d9a8d4831e2190adb0807ce0f32690b8` |
| `GlobalScript_scr_tiles_autotiling` | `f33dada9de2d203090051ccd4d6be8b9780db6db3e34262255e32d24459e6030` |
| `GlobalScript_scr_tiles_finders` | `d20ff2858d08a3897d252ba5ca664e7d6525b67fb0d361f740222ac44dc6b669` |
| `GlobalScript_scr_tiles_movement` | `1816a0783a218324b25cb6b2961e06eca5a235da8b177f8c1927c3c41e75d799` |
| `Object_PAR_being_Alarm_1` | `a6ec2fd52b0ee9fda36661d0105b60d25984423b9f1db535b5bd046047bb7e2a` |
| `Object_PAR_solid_Create_0` | `dde6987cc067c4bc630d6d20a181037eb4db1f7b1964cfd993c93f2ca8cd5f41` |
| `Object_UI_Create_0` | `45f454b3d12dc22e1526d403f7c1df156c92999a8c18c0612802511a2f20a796` |
| `Object_UI_Draw_64` | `2d5a3fce2bc01dcb537c1979b9109747110f66760240938d8b9f4419cb975c86` |
| `Object_UI_Step_0` | `60be730a4d5c400383aefb7bdb9248586ee80c7f9ff5aecdc8f62185d9c4d9a8` |
| `Object_camera_Step_0` | `60efd2492a1a72398e6575b60dd74c61638e7c5ece13e513126d621836551a2c` |
| `Object_databank_Alarm_1` | `a2486cff71215019cc59d947c0b58fdeb5ad58b38700afafacc59cb25ffd6975` |
| `Object_databank_Alarm_3` | `65dd6f4ad122910d7b9bdcdb90582bd3c9e0a59be91cb3744dfac764c9bf1499` |
| `Object_manager_area_Alarm_2` | `d2dfc1451e9933fed3154b51afd4baf7273a52a0e9bcf0c6be0d33fe34994180` |
| `Object_manager_area_Alarm_6` | `aa5d046b70275399444d8bdc1db132a6574655bc070ef67a109ea41ee0244fb6` |
| `Object_manager_area_Draw_64` | `3d220e6ccd0f757fcc106263456fbfcdc3d35260cdbd2c68e67ebfe7d9474cd2` |
| `Object_manager_particles_Create_0` | `c707b361659029a958dbfe10e8a654264a7e322e936b3eb7376bacb6b00ccff0` |
| `Object_obj_being_Alarm_0` | `63ad2ebc7a896a6fb7fb69ebdc0a5e9483afe35a4aa29dc514ea496255e72e1b` |
| `Object_obj_being_Step_0` | `55163c09e9f0f664746a9ada9da085623991d78ef0d278964f3a148053624e02` |
| `Object_obj_container_Destroy_0` | `ae6d0baa32d91fd588d39b20eebcdec28fae167e8d4b56129ccf9bd0d6bf1d50` |
| `Object_obj_eff_popup_Create_0` | `6b870f4e31d85f5addbcd6365c6608ba23847ad382cde2a9681dc50fd6e1736a` |
| `Object_obj_menu_Create_0` | `a8c6af51f8bcad6b031d3543855423267b8b8734c21f43fd231c09787fa51538` |
| `Object_obj_menu_Draw_64` | `bd755cffaf40902b6bc983d7d79cb3770283eef45d6897b64db165db3f252a71` |
| `Object_obj_menu_Step_0` | `34195d19ab7798afc5dcb1821e9dff9a18ef6ebc5b80eb2a99d42f2f9491dbb3` |
| `Object_obj_player_Step_0` | `b602acd2ef7e7d86c584675fb08e00a85813ccc2ad3d47363d5008a48b8ea12b` |
| `Object_obj_solid_Draw_0` | `4c81e4af1bc2f95d90bd6d43de6afa52c16ecf89660515d385f222c6da1e62fb` |
| `Room_rm_int_Create` | `c8a9be48ac9d4de76851b935a7c248b3afab68fb3584402784d1927098770da7` |

## Version 0.9.9.7 tester

This comparison documents the operator-installed `next_version_tester` build
observed on 2026-11-23; the observation is **not** a release date. The supplied
Discord announcement has no URL, message ID or timestamp. No Steam announcement
identifies this build, and the developer's intention to release 1.0 is not a
released-1.0 claim. At the initial tester publication, stable `game.json`,
`catalog.json`, `acquisition.json`, `entity_details.json` and `illustrations.json`
remained unchanged at 0.9.6.5. The later stable promotion is documented below;
the archived tester metadata and this comparison retain their version scope.

`content/facts/tester.json` is independently bounded and validated using the
existing source, numeric-profile, grid and rights metadata validators.
Its separate `game-data-0997` fingerprint identifies SHA-256
`080a8aa55f78ac94ed01be77379fba4b89b4cd281f33d8cf6d10177afad96d15`.
Five separately scoped English INI fingerprints record the actual launch output;
unchanged file bytes are not claimed as new translations. All 284 decompiled
entry fingerprints and 20 language-file snapshots were checked privately;
28 code entries changed. Raw dumps, native frames and the supplied save remain
outside the repository.

Thirteen new definitions (280-283 and 288-296) use exact `ItemTitles` names.
Four were already named but undefined; the other nine names are additions.
There are 13 isolated profiles/131 numeric values and five attack grids.
Definitions cite `gml_Object_databank_Alarm_1`; equip cost uses its dimensions
pass, pattern totals use its positive-cell summation, and base weight is
qualified because recipe postprocessing can alter it. Item 296's components,
cost and yield are paired with `gml_Object_obj_player_Create_0.myCraftingMenu`
to establish actual crafting access. Item 285's unchanged recipe becomes
accessible in `gml_GlobalScript_scr_menu_related.menu_psynch` only for burning
Campfire 38, not Field Kit 172. Prices do not establish merchant inventory.
`gml_GlobalScript_scr_items.treasure_get_lootarray` now samples through 296;
type, cell, value and NONLOOTABLE guards remain in force.

The special-cave replacement in `gml_Object_manager_area_Alarm_2` occurs after
ordinary-cave selection/collision checks and is skipped for saved terrain.
Area 13 and beings 45/46 were already defined. `area_is_cavelike` includes 13
but `area_is_dungeonlike` does not. Exact HUD calls in `gml_Object_UI_Draw_64`
therefore keep the weather/day clock; `player_gets_all_wet.whatTemp` in
`gml_GlobalScript_scr_basic_useful` uses weather temperature instead of 0.35.
No cave-wide underground exposure behavior is inferred. Deathlob's relative
outside weights in `gml_Object_manager_area_Alarm_4` are not probabilities.

Raft base AP, Push/Pull/Board costs and the failed-push AP order cite
`gml_Object_databank_Alarm_1`, `gml_Object_UI_Draw_64`, `player_interact`,
`menu_psynch` and `gml_Object_obj_station_Step_0`; unsaved motion targets are
not promised to persist. Honey limits retain the nested per-tree selection
and branch guards. `tree_grow` and `smartactivation` preserve view, branch-life,
nearby-log-count, placement and destruction conditions: no guaranteed logs.
Outside revisit Fern attempts are capped and are not log growth.

New canonical item titles are explicitly tester-only pages, outside stable
entity lookups and display registries. Labeled beta sections preserve stable
tables; the tester changelog deliberately avoids stable New/Changed footers.
The homepage and version index distinguish beta from latest stable.
The separate `TESTER_PAGE_FILES` allowlist participates in complete catalog
publication; the legacy base-facts-only renderer retains its stable authored
page set. Tester history is outside stable introduction-footer generation.
Smoke fixtures include the 13 isolated crops without committing game pixels.
Normal source-control review, zero-missing preview and guarded artwork import
plus paired backups remain publication prerequisites.

## Version 1.0.0.0 update

Public gameplay documentation is consolidated into the current stable release.
The legacy `Version 0.9.9.7` title redirects to `Version 1.0.0.0`, rather than
remaining a separate tester presentation. Its original wiki revisions, Git
history, immutable tester snapshot and extraction evidence remain preserved;
the retained historical comparisons are source provenance, not a current beta guide.

The official Steam announcement **Patch 1.0 - Leaving Early Access!**
([announcement](https://steamstore-a.akamaihd.net/news/externalpost/steam_community_announcements/1850460852980209))
has UTC timestamp **2026-11-25T08:02:15Z**. Its title says 1.0; installed public
build 26915460 identifies its binary as **1.0.0.0**. The release date and
Early Access ending are announcement claims, not deductions from version strings.
`game-data-1000` identifies SHA-256
`36df11ceea9089a25eec26f97f42822636e195f828d2eeb3b189164b6abcc539`.

Both complete comparisons were checked independently: 284 code-entry
fingerprints, 34 changes against 0.9.6.5 and 13 against 0.9.9.7, with no
added/removed entries. These counts overlap and must not be added. There are
282 item definitions, 19 nature definitions and 46 being definitions. All
static fields are identical to the tester; only raft action cost changed
among previously defined items compared with 0.9.6.5.

The 13 previously isolated item entities, 131 numeric values, five attack grids
and 13 approved illustrations are promoted into the ordinary registries.
Item titles cite `items-en-1000.ItemTitles`; numeric profiles cite
`gml_Object_databank_Alarm_1`. Promoted profiles use the ordinary initializer
context so matching recipe costs and yields appear only in the recipe display.
The historical six tester source records are
retained because the unchanged artwork still cites its actual extraction build.
`tester.json` is not rewritten. Historical validation permits overlap only for
the complete canonical promoted item set with its exact approved artwork;
it neither renders tester overlays over release pages nor permits arbitrary
entity shadowing.

All 25 verified INI fingerprints are recorded separately for English, Chinese,
Spanish, Portuguese (Brazil) and German, covering Bestiary, Items, Keys, Nature
and UI. IDs use `beings`, `items`, `keys`, `nature` or `ui`, language codes
`en`, `zh`, `es`, `pt-br`, `de`, and suffix `1000`. They distinguish retained
packaged/prior translations from English startup writers. The startup source
is unchanged from the tester; no translation-quality certification is inferred.
German has five packaged files and a fifth menu flag.

Two recipe entries pair literal recipe fields with actual menu access:
`recipe-personal-crafting-menu-296` uses two Twine, two Trollgnarl Branch and
ten Spider Silk for one bow at 8 base AP; `recipe-campfire-285` uses one raw
Spider Meat for one grilled meat at 2.4 base AP, only at a burning Campfire.
`gml_Object_obj_player_Create_0.myCraftingMenu` and
`gml_GlobalScript_scr_menu_related.menu_psynch` establish access. Field Kit
172 receives neither the cooking-menu addition nor an inferred new recipe.
Other new items have no defined recipes; their prices do not establish stock.
Laughable Socks has no confirmed acquisition route among the listed sources:
its type, size and 2-copper value exclude it from the modeled pools, and its
definition has no recipe. Its explicit acquisition note does not assert that
no other source could exist.
Item leads claim buying only for actual merchant offers, not a unit-price row.

All 13 existing treasure-pool sets were reproduced before computing release
membership. `treasure_get_lootarray` samples through 296, retaining its type,
size, value, NONLOOTABLE, durability, quest and candidate-limit rules.
`loot-amount-distribution` is amended in place. The four spider corpse entries,
their acquisition sources, Spider Meat/Silk effects and webbed treasure now
describe access through new-area entrances rather than an unconfirmed entrance.
The separately added silk is not part of the random-treasure pool.

`gml_Object_manager_area_Alarm_2` makes the eligible small-cave replacement
functional; saved Ygrid loading skips generation. `create_solid` and the
existing area-13 layout/spider definitions remain unchanged. Initial spider
weights are 15:1, not globally normalized encounter probabilities. Existing
outside spawn percentages were independently reproduced for 413 table cells,
then renormalized with Deathlob's relative weights 0.125/0.1; tables explicitly
describe conditional weighted selection, not per-turn encounter chance.

Unlike the tester, `area_is_dungeonlike` in
`gml_GlobalScript_scr_map_and_weather` now includes area 13 via cavelike.
The exact `UI_Draw_64`, `player_gets_all_wet` and container Alarm 1 callers
apply underground display and ambient temperature 0.35 before existing
modifiers. This is not a fixed player body temperature or removal of every
rain influence. Complete `manager_area_Alarm_4` eligibility exits for area 13
before its later dungeon fallback. The exact-stage-8 quest branch also exits;
its no-argument helper requires the ranger-camp coordinates and area 21.
No new ordinary cave inhabitants or spider-exclusivity exception is inferred
from the changed classification.

`achievement-checks-1000` documents 14 unique guarded Steam identifiers:
journal checks `ach_viend`, `ach_scaal`, `ach_scaal_perma`, `ach_justice`,
`ach_terror`; midnight checks `ach_day3`, `ach_day10`, `ach_day30`, `ach_day100`;
map check `ach_maps`; death/loot checks `ach_nightmare`, `ach_serpent`,
`ach_troll`, `ach_terror`, `ach_spider`. The Terror's two paths share one ID.
Evidence cites full journal, day-step, cursor-draw and being-death callers.
The map check requires the carried Ledger's complete collected-area matrix
and a 5% eligible-draw check; death checks require completed loot processing.
All exclude demo and check prior state. Display names/backend unlocks are
unverified, and old-save checks are not uniformly retroactive.

`crafting-experience-1000` cites successful crafting in `UI_Draw_64` and
`item_get_real_craftcost`: ceil of half the actual modified cost, minus level
divided by five rounded down, positive gains only; Twine starts at one.
The 0.2-AP cost rounding precedes XP. Poison ones use modulo 10 in
`hpcell_draw`, following the tester opacity fix.

Inherited raft controls, failed-push AP, honey attempt/resource/branch limits,
view-limited branch aging, conditional dead-tree removal/log placement and
capped Fern revisits retain their complete source guards. Entity-specific
procedures reuse bounded algorithm entries on explicitly allowlisted pages.
Tree removal does not guarantee logs or a daily rate. Cured-sickness,
fuel-search, placement-origin collision and jump fixes retain their tester
provenance; their actual source fields are unchanged in the release.

`area_create_map` chooses the debug font except for Chinese/Russian; the debug
font gains 108 glyphs. Language changes refresh UI before menu. One combat
track joins the day manager's battle list; click volumes and menu branding
are release presentation changes, not new wiki art requirements. The serializer
changes only its version literal; no new save fields or relabeled beta fixture.

Publication bounds are deliberately increased to 672 KiB for game facts,
640 KiB for catalog metadata and 544 KiB for illustrations to hold the promoted
definitions, expanded spawn tables and retained fingerprints. Rights checks,
named-page allowlists and source validation remain enforced. The provenance
document's indexed publication cap grows to 104 KiB for this release evidence;
the image-documentation cap grows to 44 KiB for the reuse record.
All retained
original/crop pixels and credits are reused; no new File import or host mutation
is required for this release.

## Version 1.0.1.0 update

The [official Steam announcement](https://steamstore-a.akamaihd.net/news/externalpost/steam_community_announcements/1850460852985197)
was posted at **2026-11-26T11:50:32Z**. Public Steam build 26946940 identifies
itself as **1.0.1.0** in `obj_menu_Create_0.versionString`,
`obj_menu_Step_0.versionCheck` and `scr_saveload.save_player.VERSION`.
`game-data-1010` fingerprints binary SHA-256
`f2a710600e2cac7b4547937a0577775836c73b596a5b27886255aa406e5bb841`.
The complete direct comparison with accepted 1.0.0.0 verifies all 284 code
entries: nine changed, none added or removed. All 282 item, 19 nature and
46 being definitions and their static fields remain unchanged. Recipes,
world generation, save grids, achievement checks, rafts and crafting XP
retain their earlier evidence; no new acquisition or artwork is inferred.

`gml_GlobalScript_scr_items.item_is_shield` adds item IDs 280, 282 and 283
(Iron Shield, Steel Buckler and Wooden Shield). Complete
`scr_basic_useful.player_get_block` requires a recognized shield in equipped
slot 21, then adds `dat.blockChance` and `fighterSkills[4] * 0.025`.
The real `scr_ai_related.being_blocks_attack` caller uses that chance and
the existing successful-block durability loss. This is not a stat increase:
the 12%, 8% and 12% initializer chances already existed in 1.0.0.0, whose
predicate omitted these IDs. Iron Chestplate 281 is not a shield. The three
item effects, Combat basics, Shield Savant display and its algorithm conditions
now explain recognition separately from the unchanged chance and armor.
The algorithm's runtime evidence is re-cited to the new build and includes
the exact predicate; profiles and grids are unchanged.

All 30 runtime-copied INIs were hash-verified across six languages. Ten
previously unrecorded language fingerprints are appended: `items-en-1010`,
`ui-en-1010`, `beings-zh-1010`, `beings-de-1010`, `ui-de-1010`, and five
`beings/items/keys/nature/ui-ru-1010` records. Retained English Bestiary,
Keys and Nature and other unchanged translations keep their existing sources;
the archived 1.0 and tester evidence is preserved. English startup writers
provide `TTgen` keys 26/30 and the changed item-248 `ItemDesc2` wording.
The Chinese Bestiary dialogue and German Bestiary/UI changes are packaged
data, not a claim of wholesale regeneration or translation-quality testing.

`obj_menu_Draw_64` draws six overview flags and maps Russian to flag frame 5.
The existing `font_lan_match` Russian branch remains. Complete
`scr_text_related.textf_get_text` reads the base key, then only for Russian
and an existing female player (`sex == 1`) checks the same key in the
`__female` section before closing the INI. Missing overrides retain base text.
Packaged Russian UI includes 13 popup and 11 journal variants. This does not
promise every section has gender variants or transform arbitrary grammar.

Verified font records show Chinese 2,217 to 2,218 codepoints, adding U+8854;
Russian Arial to Consolas retains 182 codepoints without proving identical
raster shapes. The main font grows from 145 to 161 with 16 Polish Latin
characters; no Polish language folder is added. `UI_Draw_64` measures the
waterproofing and insulation strings and conditionally draws
`spr_ui_frame_smallest` frame 7 when their maximum width exceeds menu width.
Stat calculations and the extracted tooltip-Y expression remain unchanged.
`rm_int_Create.wadder` gains guarded optional translations and a German/Deutsch
argument supplied only for item 296; existing keys are not overwritten.
`obj_being_Draw_0` changes a quick/developer-mode damage shortcut from poison
to the bleeding/status family, not ordinary creature combat.

The sprite comparison verifies 4,236 identical frames, one new equipment
backdrop, one removed news frame and two changed flags; no item, nature or
being icons change. All 422 illustration records, approved credits and
original/cropped File identities are reused unchanged, with zero imports.
Historical tester validation and display-only caption normalization accept
the new stable build while retaining the compatibility redirect to 1.0 and
the exact immutable snapshot. The current wiki has 690 managed titles.
The historical/current-release regression file's publication cap increases
from 8 to 10 KiB for the shield-recognition test; other bounds, rights checks
and namespace allowlists remain enforced.

## Version 1.0.1.5 update

The [official announcement](https://steamstore-a.akamaihd.net/news/externalpost/steam_community_announcements/1850460852988563)
was posted at **2026-11-27T08:15:26Z**, not the next day's verification date.
Public build 26967583 identifies itself as 1.0.1.5 in the menu, version check
and save writer. `game-data-1015` fingerprints binary SHA-256
`262a5d80a360e5020284ae0ecf87dc87513116e34b6ee801497fbe00ef2a0e71`.
All 284 baseline/current code-entry hashes were verified: 11 changed, none
added or removed. The 282 item, 19 nature and 46 being definitions and all
their parsed fields are unchanged. Recipes, achievement checks, serialized
save fields and grids, fonts and item art retain their earlier evidence.

All 35 copied language files were independently hash-verified. Twelve new
language sources are appended: seven `ui-en/zh/es/de/pl/pt/ru-1015` records,
five Polish files in total (`beings/items/keys/nature/ui-pl-1015`), and
`beings-ru-1015`. Together with the binary this brings the source register
from 95 to 108. Existing unchanged path/hash records keep their citations.
`obj_menu_Draw_64` draws seven flags and maps Polish to frame 6.
Complete `scr_text_related.textf_get_text` extends the existing Russian
female-key lookup to Polish, preserving base fallback when the same key in
the `__female` section is absent. Polish UI contains one such popup key;
neither universal gender inflection nor translation quality is inferred.
The Polish glyphs already existed in 1.0.1.0; translation availability is new.
Russian Bestiary and UI corrections change Mirk terminology. All older
language UIs add `Menus/EatSounds`. Complete `rm_int_Create.wadder` gains
optional Russian and Polish arguments; the audio-label call supplies them,
but unsupplied missing translations still become `unknown` and existing
keys are never overwritten.

`rm_int_Create` initializes `global.eatSounds` and absent
`Settings/EatSounds` to true. `obj_menu_Create_0.showStuff[4]` reads the
label, `obj_menu_Draw_64` adds the checkbox, and `obj_menu_Alarm_10` saves
the choice. Complete `scr_basic_useful.player_item_consume` substitutes
`snd_ui_click_darkthud` for the three bite sounds only in the food type-19
branch when disabled; all satiation, sickness and other consumption paths
remain unchanged. Foods and the changelog describe a substitute sound,
not total silence or a universal consumption mute. The menu backdrop still
measures only the four older labels, so no all-label layout guarantee is made.

The successful `UI_Draw_64` craft-171 path now assigns `P.mySleepMenu`
instead of the missing-menu sentinel. Existing station initialization already
used this shared menu. `scr_smartones.player_interact` still boards directly
within 8 pixels; otherwise its generic interaction path requires a valid
local menu and calls `scr_menu_related.menu_psynch`, which supplies the
existing raft Push/Pull/Board options. `release-1000-finish-raft` gains this
completion fix and new caller citations without duplicating its earlier
movement instructions. AP, XP, terrain eligibility and save behavior do not
change. No gameplay reproduction or broader interaction guarantee is claimed.

The new `spider-cave-revisit-1015` algorithm and World generation, Areas and
Interior floors distinguish **two callers**. The earlier corrected 1.0
analysis remains valid: `manager_area_Alarm_4` exits for nonoutside area 13
before its later dungeon fallback. It does not prove the absence of other
placement paths. Complete old/new `obj_screenfader_Step_0` establishes the
distinct saved-area catch-up caller. In 1.0.1.0, cave-like area 13 could use
the ordinary repeat of `min(enemiesLeft, round(passedDays / 2))` with
Mirk Runner/Mirk Mauler/Cave Troll/Firelouse weights 15/5/5/5, and cave-nature
16 regrowth into tile 148. The new area-13 branch makes one weighted
Mirk Lurker/Deathlob 15:1 call per eligible catch-up evaluation, outside that
elapsed-day/population repeat gate. It does not require clearing the cave,
positive elapsed days or fewer than four inhabitants. The growth-stage
alpha guard prevents ordinary frame-by-frame repetition.
Complete `scr_ai_related.spawn_in_dungeon` tries up to 256 candidate positions,
checking margins, terrain/class needs, entrance distance and collisions;
failure destroys the candidate. Therefore a call is not a successful-spawn
guarantee or daily rate. Saved non-spiders are not purged. Area 13 excludes
the ordinary nature-16/tile-148 regrowth branch, while other caves retain it.
No translated name for nature 16 is invented. Initial spider generation
only removes a redundant true condition; its 15:1 pool remains unchanged.
The prior correction and its immutable source/revision history are preserved;
this adds historical evidence about a different caller rather than restoring
the retracted Alarm-4 explanation.

The only changed exported sprite frame is the Polish flag; 4,238 other frames
are identical, with no additions or removals. All 422 illustration records
and existing developer attribution, original/cropped File identities and
served images are reused unchanged, with zero imports. Historical tester
validation and display-only caption normalization explicitly accept the new
stable build while keeping the immutable snapshot and compatibility redirect
to 1.0. The managed title count becomes 691. Focused current-release
regressions distinguish failed placement, saved occupants and substitute
audio from stronger unsupported promises. The provenance publication cap
increases from 104 to 110 KiB and the release regression file from 10 to
12 KiB for this evidence and its focused tests; other policy bounds remain.

## Version 1.0.1.8 update

The public Steam announcement was posted on **2 December 2026 at 08:07:33 UTC**
(news ID `1851095567567415`). The already-installed public build 27081425
identifies 1.0.1.8 in the menu, version check and save writer. The analysis
worker did not perform the Steam installation. Its owned 181-second run
closed gracefully and produced a stable runtime language snapshot; no
gameplay save fixture or compatibility result is inferred.

The independently hash-checked comparison covers all 284 code entries:
20 changed, none added or removed. `game-data-1018` fingerprints the binary
`e00d1fd83d94a6724b76ba3b06e2de1aba0a946374b299e7538dc45e6dc0a44a`.
All 35 language files match the post-run snapshot. Seventeen sources are
added including the binary and previously unrecorded language hashes,
bringing the register to 125. English Items, Bestiary and UI have new
fingerprints; unchanged files retain earlier citations. Translation changes
include the axe name and Deconstruct action in all seven languages,
English dialogue corrections and Spanish names. Fonts are unchanged.

Complete item initialization and numeric-ID-ordered recipe postprocessing
establish new item 297, **Flint Axe**: type 16, Force damage class 16,
6 base attack AP, 35 durability, 1 x 3 cells, range 1.5, 1.2 equip AP and
attack-pattern totals 1--3. Its direct personal-menu recipe has no learning
gate: 2 Twine (92), Branch (Willow) (34) and Flint (Large) (276), yielding
one for 8 base AP. Literal weight 1 is retained in the initializer profile,
not presented as effective weight. Twine normalizes from four Plant Fiber
units to 0.03; the axe's ordered 70% recipe calculation then yields
**0.43 kg**. Its 0.4-silver value is not increased by the price pass.
No missing localized description, merchant stock or fixed loot rate is
invented. The new entity, recipe, profiles, attack grid, taxonomy, hand
classification and acquisition information follow existing item conventions.
The generic noun-based browse order already puts Flint Axe with the axes.

The only amended old database field is item 159's price: **20 to 12.5
silver**, exactly 1 gold, 2 silver and 50 copper. All other old item fields,
19 nature definitions and 46 being definitions are unchanged. Reproducing
all 13 accepted treasure pools from the complete old helper and ordered
item definitions first establishes the baseline. Re-running the same
budget/minimum/type/dimension rules on 1.0.1.8 adds the axe only to
outdoor-skeleton, Unwanted-remains and Survivor-remains pools, and Serpent
Fang to common chests. The helper's candidate range becomes 0--297.
Shaman mode 5 still takes only one-cell items, excluding the axe.
The complete death handler places its existing budgeted treasure in a
separate pickup; meat 162 stays in the corpse. No budget or probability
change is claimed.

`UI_Draw_64` checks an empty Hidden Hollow (108), no cursor item and UI
readiness before returning its exact components: **4 Twine, 10 Twig
(Willow) (19), 2 Branch (Willow)**. Item 19 is not Grass. This branch has
no AP loss call; ordinary item-receiving behavior still governs overflow.
Destroyed containers now close their local menu. Nearby-container amount,
loss and membership helpers exclude status -210 as well as corpse -209,
requiring plant materials to be harvested or picked up before crafting.
Loot All is UI-gated; exhausted throwing, planting and placement references
are forcibly removed. These are scoped fixes, not universal exploit proofs.
Bag equip/drop recalculates anchor-only contents with nested real weight;
Clay's Magus Hood (264) preserves its zero-content-weight exception.

The raft constant and complete new `apcost_raft` helper produce 1.4 AP
cardinally and 2.0 diagonally after the 1.4 multiplier and 0.2 rounding.
Player draw and step callers use it for preview, affordability and loss.
The sand penalty falls from 6 to 2; `apcost_step` gives ordinary clear
cardinal sand 1.2 AP before other modifiers, not a universal step price.
Mud remains 6. Rain's ordered hourly back-to-cloud check changes from
`max(0.01, 0.25 * (1 + balance))` to
`max(0.02, 0.275 * (1 + balance))`; the later direct-clearing check is
unchanged. Weather, terrain, sand and action-point prose is amended.

Complete `manager_area_Alarm_4` establishes that the stage-29 team-5
rejection is now unconditional, formerly 95%. This is the eligible
ambient outdoor/rift-24/25 caller, not all enemies, initial generation,
saved-area catch-up or a purge. The area-13 early exit remains, and the
separate 1.0.1.5 screenfader spider-revisit logic is unchanged. Earlier
retraction history and immutable tester metadata/redirect direction remain.

Simple Shelter's existing 1% step check now accepts weak tree shade as
well as unshaded ground, without removing trees. Menu synchronization closes
stale fire menus before incompatible actions; dousing stops the target
light's emitter stream, not every particle system. Tool pickers gain bounded
arrows/wheel scrolling and reset on closure. Codex filters actual visible
categories before indexing: its bound 39 is not 39 visible categories.
`load_player` resynchronizes movement/ground/depth/camera after loading
coordinates, with no new save fields. These claims are derived from the
complete affected branches and their helpers rather than stronger patch-note
shorthand.

Only the axe inventory frame is newly registered. The private 16 x 48
frame `spr_ui_items16x48`, subimage 31, is normalized at zero alpha and
enlarged 5x nearest-neighbor. The preserved original is 80 x 240; its crop
is 75 x 220 at offset 0,10. Pillow and System.Drawing independently compare
every pixel, scaling, bounds and hashes, followed by visual review.
All previous 422 illustration records stay byte-for-byte unchanged; the
register becomes 423 with 343 crops. The two PNGs and attribution sidecars
stay outside Git. Their reviewed operator import, backups and live byte/
author/credit/history acceptance are separate prerequisites to publication,
not implied by source preparation. The provenance and focused release-test
publication caps grow deliberately from 110 to 116 KiB and 12 to 16 KiB
respectively for this evidence; other limits remain.

## Version 1.0.2.0 update

The official announcement was posted on 3 December 2026 at 08:52:59 UTC.
The installed public menu, version check and save writer identify 1.0.2.0
(Steam build 27110335). The coordinator observed the already-installed game
running for 180.795764 seconds and closing gracefully; this is not evidence
of a save-load, gameplay or restore test. No new save fixture is claimed.

All 284 old/new code-entry hashes were independently compared with their
private dumps: 16 differ, none were added or removed. The database constructors
retain all 283 items, 19 nature records and 46 beings; quests, loot, merchants,
recipes and world generation remain unchanged. `game-data-1020` records the
new binary identity. All 35 language files match the immutable runtime
snapshot; only the seven `UI.ini` files changed, each adding `TTgen` key 49.
Their seven new source records bring the source register to 133. Only five
English files were freshly written at startup; not every translation is
claimed regenerated. Raw strings, dumps and binaries remain private.

`weather-state-machine` is amended in place and both its catalog display
override and Weather guide are updated. The complete `player_endturn`
function in `gml_GlobalScript_scr_basic_useful` decrements a positive cooldown
once per accepted eight-minute turn, zeroes only the hourly cloudy-to-rain
roll while it is positive, and starts an inclusive `i_r(70,220)` counter only
when positive rain fading reaches zero. `i_r` in `scr_smartones` delegates to
the inclusive integer range helper. Thus the counter is 560–1760 game minutes
(9h20–29h20), not an exact dry-interval prediction or protection from every
weather change. `manager_day_Create_0` initializes zero; `save_player` and
the guarded `load_player` persist optional `MDrainCooldown`. Existing
1.0.1.8 ending coefficients and separate direct-clearing checks are preserved.

The new inferred `menu-locking-and-persistence-1020` algorithm cites complete
`ui_grabbercloser`/`UI_close_all`, `UI_Step_0`, `menu_add`/`menu_close`,
`save_player`/`load_player`, and `textf_keyreplace` implementations plus the
new tooltip identity and player menu construction. Only player-parent types
0, 1 and 6 qualify; unlinked menus expose a toggle and linked eligible menus
inherit the parent value. The Close sweep skips locked menus, whereas dragging
and direct X closing remain separate. Movement, targeting and other menus can
still delay Options. Existing configurable keyboard/controller Close bindings
are substituted into the tooltip; no new input action is introduced.

The seven optional `[X,Y,locked]` arrays are `equipSETS`, `statSETS`,
`craftingSETS`, `fireSETS`, `campfireSETS`, `journalSETS` and `largeTTSETS`.
Every load is individually existence-guarded. They are not seven lockable
classes or a list of open menus; carried inventories also travel through the
existing equipped-item serialization and grid reconstruction. The Controls
guide's unbound-Esc sentence now respects locks. `menu_close` clears the cursor
highlight/tile and primes `checkTick=7`; the cursor caller retains its gated
eight-tick check, so no exact real-time response is promised.

The Version page records the complete guarded `apcost_raft` behavior without
changing valid 1.4/2.0 AP costs, removal of the repeated-search collision bypass
without changing plant yields, and tree-shadow stride 3 to 2 with existing
culling and branch/vine/leaf rules retained. Codex tooltip storage changes,
not the 35 visible categories. Fonts are unchanged. Of 4,248 identical sprite
frames, only two UI frames changed and three UI frames were added; entity
artwork is unchanged and no optional padlock images are imported. The removed
`ost_final` resource does not establish ending behavior; all other 426 sound
records/audio remain unchanged.

There are now 366 entries and one new authored page, Version 1.0.2.0.
The prior 385 entities, 107 facts, all profiles, grids, recipe rows, treasure
pools, illustrations and tester source remain preserved. Flint Axe retains
its 0.43 kg effective weight and Serpent Fang its 12.5-silver value. All 28
accepted live Files and their history remain outside this source-only update.
Publication and any runtime changes still require a separately coordinated
window; source readiness is not deployment acceptance.
The provenance publication cap deliberately grows from 116 to 120 KiB for
this evidence; other caps remain unchanged.

## Version 1.0.2.5 update

The official announcement was posted at 08:59:23 UTC on 8 December 2026.
Public build 27226369 identifies 1.0.2.5 in the menu, version check and save
writer. Source `game-data-1025` fingerprints its immutable `data.win` as
`f8049a73e598ee0eea3000d0d5858049d07cc48a0904c8c2e451d66100789488`.
All 284 old/new code-entry hashes were independently compared; 17 changed.
The coordinator's actual owned title-screen run lasted 180.3927428 seconds,
closed gracefully and loaded no save. This is not a gameplay reproduction.

All 35 captured runtime INIs match the analysis copies. Only seven UI files
change: each adds `KeyNames/DropItem` and `TTgen/50,51`. Their identities are
`ui-{en,zh,es,de,pl,pt,ru}-1025`; all other 28 files remain byte-identical.
English was regenerated at startup; foreign files receive missing-key-only
additions. The changed embedded Russian tooltip-49 fallback does not overwrite
an existing translation, and the captured Russian value remains unchanged.

The amended records and source boundaries are:

- `inventory-drop-shortcut-1025` cites `gml_Object_UI_Draw_64`,
  `gml_Object_cursor_Step_1`, and `scr_startups`, `scr_items`,
  `scr_gui_general` and `scr_mapcreations` global scripts, plus UI hints.
  Defaults are D/68 and controller Down/32782. Keyboard input is held,
  controller input pressed; only a hovered player-owned bag item qualifies,
  subject to `UI.canSwitch`. The whole item struct/stack is transferred.
  `UI_switcheroo(12)` throttles attempts; there is no new explicit AP charge.
  `get_nearest_free_drop` searches rings 1-2, allowing the player's position
  and status -205 ground piles while excluding other container statuses.
  Failure retains the item. The shortcut is outside the earlier mouse-action
  turn/cursor gates. Do not invent extra requirements or an empty-adjacent
  guarantee. `keys_from_array` reads plural `DropItems` for keyboard row 25,
  unlike singular runtime/default `DropItem`; `keys_write_array` lacks
  keyboard row 25 and controller row 28. Working defaults are not evidence
  of reliable persisted UI rebinding.
- Fire cites the complete `gml_Object_UI_Draw_64` branch and UI tooltip 51.
  Highlight is the existing modifier, not Strict Move. Footprint caps are
  6/4/3/2 for areas 1-2/3/4/5+, limited by the actual stack. A valid attempt
  charges `1 + 0.4 * (n - 1)` AP before the success roll, rounded to the
  existing 0.2-AP grid. Normal successful fuel duration and consumption scale
  with amount, including nearby-container consumption. Player-held torch
  lighting exits before normal stack consumption. Chances and fuel stats do
  not change. The Campfire station note and the existing
  `crafting-station-modifiers` entry now distinguish the single-item cost
  from batch attempt costs; their new cost evidence cites this build.
  Controls' startup evidence also explicitly cites the corrected
  `Pad/StrictMove` load in this build. The 2% contextual-hint roll in `scr_items.item_draw_info` is
  not an item-drop or item-loss probability.
- `merchant-26-item-110` cites `scr_menu_related.menu_add`: Gurb-Gurb adds
  Lantern to its existing offers, without removing one. Existing merchant rendering automatically
  supplies both the merchant's wares and Lantern's acquisition view. Its
  unchanged 3.5-silver base value joins the unit-price display and covered
  offers. The later merchant editorial correction below reconciles its
  standard price and unlimited stock with the complete transaction handler.
- Death cites `gml_Object_obj_menu_Draw_64` and `scr_basic_useful`.
  The search is bounded to 128 attempts, relaxes the 112-pixel distance at
  attempt 64, and restores original coordinates on reaching 128, even if the
  last candidate could qualify. Earlier acceptance still requires free,
  non-water terrain. `haelth = 0.01` sets normalized wellbeing, not HP.
  Recovery targets, low-HP burn/wound treatment and equipment damage remain.
  The old unconditional seven-tile relocation promise has been removed.
- Controls qualifies its broad rebinding claim. `scr_startups` now loads
  controller Strict Move from `Pad/StrictMove`, not `Pad/Jump`; its default
  stays 32779. `scr_mapcreations.get_nearest_free` now receives an instance
  and center explicitly; `manager_area_Step_0` and `obj_screenfader_Step_0`
  callers pass them. Do not infer changed world generation or player-distance
  ranking in the manager-instance context. The Codex retains 35 categories
  while excluding the two new contextual hints from standalone entries.

There are now 141 sources, 385 entities, 107 facts and 368 entries, with one
new authored page, Version 1.0.2.5. All 283 item, 19 nature and 46 being
database records, recipes, grids, loot pools, quests and save fields remain
unchanged; the save script differs only in its version string. Existing
1.0.2.0 menu/weather behavior and historical tester pages remain. All 4,253
retained sprite frames, 426 sound records/payloads and fonts are unchanged.
One unreferenced soundtrack graphic does not require public artwork or prove
a visible new interface. No File import, image move, snapshot or runtime
deployment is part of this update. The 28 accepted File pages, individual
credits and originals are preserved; raw game material remains private.
The provenance byte cap grows deliberately from 120 to 128 KiB for this
source ledger, and the catalog-test cap from 96 to 100 KiB for two focused
regressions, without relaxing content or publication safeguards.

## Merchant and reader-prose correction

The 8 December 2026 editorial pass corrects an unsupported qualification in
Version 1.0.2.5. Prices are fixed, shared between merchants, and independent
of negotiation. The full `gml_Object_UI_Draw_64` trade branch uses final item
price times quantity for purchases and `scr_items.item_get_price` for sales.
The latter applies the existing durability or fuel factor, not a merchant
markup. Sale selection uses the same quest-item and Rift Weave story gates
for every shop. Confirmation creates purchases and change without consuming
a finite merchant inventory or purse. Merchant-specific item lists and
story access requirements remain distinct.

The five shared transaction/value rules now cite `game-data-1025`. All 89
merchant entries lose obsolete uncertainty text in their summary/conditions;
their offer identities, numeric fields, confidence and original listing
evidence remain unchanged. The shared unit-price context no longer suggests
vendor-specific rates. Lantern's existing 3.5-silver value is unchanged.
Currency rendering keeps real durability, fuel, access and copper-rounding
rules without duplicating audit instructions or speculative qualifications.
The regression follows fixed-price/stock rules through merchant and item
views, rather than treating valid rendering as evidence of correct prose.

The accompanying editorial review enumerated all 695 managed outputs and
reviewed authored text and shared prose generators. The selected cleanup
removes generic stat disclaimers and internal implementation narration,
groups inferred patch links under neutral Version history, and replaces
19 stale historical-current introductions with a Versions reference.
Existing guide data also resolves contradictory tree-aging, Sand movement,
Shaman treasure-placement and fort-planting wording. Four algorithm records
change explanatory steps only. Specific restrictions, original release
comparisons, New in annotations, evidence, numbers and artwork remain intact.
Focused regressions cover merchant consistency, meaningful caveat retention,
history grouping and the corrected guide wording.

## Version 1.0.2.6 update

The 9 December 2026 patch announcement was posted at 09:17:53 UTC.
`game-data-1026` identifies public Steam build 27254498's binary:
`dd6ac64b264343932484cd2cacf8cee6e2c3c9b2886dc021f0c15928fd45c257`.
The executable fingerprint is
`2d2c1a454b789b5345eae5ccdf9f8a65ee55b9edc00a06a5f0887248a54366bc`.
All 284 code entries were compared; nine changed, none were added or removed.
All 35 freshly snapshotted language files match 1.0.2.5, so no duplicate
localization source is added. Menu, version-check and save VERSION markers
identify 1.0.2.6 without a new save schema.

The Fire guide cites `gml_Object_UI_Draw_64` for passing the full consumed
`burnAmount` to `item_player_weightloss`. Footprint caps, ignition AP,
success/accident checks and fuel timing are unchanged. The Hood effect
cites `scr_items.item_stack`, `item_player_weightloss` and
`container_recalc_weight`, the equipped-inventory lookup
`scr_basic_useful.player_has_item_where`, and UI partial-transfer,
half-stack and cursor-stack guards. They preserve the existing weightless
contents of item 264's 3 x 3 pocket; its literal base weight remains 0.6.
The Placing objects guide cites `scr_menu_related.menu_close` and the
container Create/Destroy events' `closeMenuOnDestroy` guard, with
`item_placed`/`bag_destroy_temporary` as the caller path. This prevents
reentrant deletion of the next inventory menu while retaining normal empty
stash cleanup. Internal mechanics stay in this ledger, not article prose.

All item definitions, scalar profiles, entities, recipes, loot, merchants,
world generation and artwork are unchanged. The post-PR94 merchant and
reader-prose corrections remain the baseline; fixed shared prices and
unlimited wares retain their existing evidence. Drop rebinding is not fixed.
The provenance byte cap increases deliberately from 128 to 132 KiB for
this source ledger; publication content checks remain unchanged.

## Version 1.0.2.7 update

The 10 December 2026 announcement was posted at 12:35:11 UTC.
`game-data-1027` identifies public Steam build 27287517:
`0cd7760bcb62167a5fa75c7df7a670ea83c0452dd8214d7e7051032af9b05dab`.
The executable fingerprint is
`0754abe54a5bb8bff857132e2dd27cefa458ce9a960137887a1000d9ab3adcff`.
Six of 284 code entries changed, with none added or removed: `scr_items`,
`scr_startups`, `obj_player_Step_0`, and version-only `scr_saveload`,
`obj_menu_Create_0` and `obj_menu_Step_0`. All 35 language files match the
previous release, so their original source fingerprints remain.

Controls cites the complete search-mode collision branch in
`obj_player_Step_0`: ordinary interactables no longer block a search target,
but `obj_container.status=-208` remains the exact exception. The retained
`scr_smartones.player_interact` caller checks search AP and dispatches
NatureData 1/3 to Brambles/Rift Vine harvesting. Visibility-or-distance,
occupied-being, menu, quest and world-action gates remain. No collision or
AP bypass is inferred outside this branch.

`scr_startups.keys_from_array` now reads singular `Keys/DropItem` at
keyboard index 25. `keys_write_array` now persists that index and controller
index 28 to `Pad/DropItem`. Full default/read/write helpers and both
`obj_menu_Step_0` edit/conflict/refresh paths were read together. Current
Controls prose and an additive display override supersede the old
Drop-rebinding caveat; immutable 1.0.2.5 source records and release history
remain. Default bindings, whole-stack semantics and drop eligibility stay
unchanged.

Planting cites the full `scr_items.loot_generate` branch and
`scr_nature.nature_spread/nature_grow`. Turnip Hinderance tiles 150-154
and 155-159 each yield 0, 0, 1, 1, 2, formerly 1, 1, 1, 2, 2.
All ten cases were checked; tiles 153/158 fall from two to one as well.
The existing growth timing is not changed or newly measured.
The entire Creepy-Crawlies block now shares the existing nonempty-array
guard with Green Fingers for loot cases 1067, 63, 1069, 1065, 1064, 1068
and 57: Turnips, Calmia Root, Watercress, Water Lilies, Vile Bulbs,
Cranberries and Fern Plant Fiber. Skill display overrides cite that
prerequisite without rewriting the original localization records.
For nonempty harvests, chance is rank times 0.05 and searches are
floor(rank/3)+1. The 1%, 3%, 5% and 20% insect replacement checks remain
sequential conditional rolls, not unconditional final probabilities.
Plant harvesting and its Turnip acquisition row now show the 0-2 base
range and exact stage sequence, not the old guaranteed positive yield.
Harvested insects and all seven ground-insect acquisition rows cite the
new prerequisite; their exact conditional species fractions are retained.

All entity definitions, scalar profiles, recipes, merchant offers/rules,
treasure tables, world generation, sprites and audio are unchanged.
Prior Hood contents/base-weight and batch-burning fixes remain intact.
No new entity, recipe, language source, image import or runtime change is
needed. Technical source details stay here and in metadata, not articles.
The README publication cap increases deliberately from 32 to 34 KiB for
the release ledger; all content-policy checks remain unchanged.

## Version 1.0.2.8 update

The public menu, version check and save writer identify **1.0.2.8**.
The installed build is compared directly with 1.0.2.7. No Steam news item
naming 1.0.2.8 was found in the 100-item API response checked on
16 December 2026; its release date remains **unconfirmed**. That check date
and filesystem timestamps are not release dates.

The binary adds `game-data-1028`. Seven code entries differ:
`gml_GlobalScript_scr_items`, `gml_GlobalScript_scr_tiles_autotiling`,
`gml_Object_obj_menu_Draw_64`, `gml_Room_rm_int_Create`,
`gml_GlobalScript_scr_saveload`, `gml_Object_obj_menu_Create_0` and
`gml_Object_obj_menu_Step_0`. The last three changes are version literals.

- `loot_generate`, case 1067, gives both Turnip shapes five-stage base
  yields **0, 1, 1, 2, 2**, replacing 1.0.2.7's **0, 0, 1, 1, 2**.
  The positive-only push and shared nonempty-harvest gates for Green Fingers
  and Creepy-Crawlies remain unchanged. The Planting comparison retains
  both older sequences; its current prose and `harvest-turnip` acquisition
  row cite the new binary.
- `tile_is_harvestable` ordinarily rejects first-stage tiles 150 and 155.
  Its earlier NatureData 1/3 overrides still return true before that test.
  This is ordinary harvestability, not a global prohibition; the loot
  quantity and whether a tile can be selected are distinct rules.
  Complete `nature_grow`, the relevant `nature_spread` case and
  `player_interact`'s search-target branch confirm growth and caller scope.
- Turkish joins the menu; flag selection and language-preview spacing
  change, and the default font gains six Turkish glyphs. All five Turkish
  INIs receive source identities: `items-tr-1028`, `ui-tr-1028`,
  `beings-tr-1028`, `nature-tr-1028` and `keys-tr-1028`.
  Independent key comparison finds Items 417/417, Nature 16/16, Keys 11/11,
  UI 545/548 and Bestiary 156/199. The 43 missing Bestiary keys are creature
  titles; the three UI omissions are `DEMO/End`, `InGame/Proceed` and
  `TTtitles/40`. Coverage does not establish translation quality.
  `textf_get_text` returns literal `unknown` for a missing selected-language
  lookup; it does not fall back to English. Other direct UI reads can use
  their own defaults.
- English Bestiary changes only `Clay/216`, correcting a dialogue pronoun.
  Its fingerprint is `beings-en-1028`; 216 is a dialogue key, not an item or
  new quest stage. The version article summarizes the edit in original
  prose without reproducing the dialogue. The other 34 old language files,
  all 283 item, 46 being and 19 nature definitions, recipes and numeric
  profiles are unchanged. Flags are reassigned, not new wiki item artwork.

The source register grows from 143 to 150 without altering old records.
There are no new entities, recipes, renamed titles or illustration changes;
the only new article is `Version 1.0.2.8`. Main Page, Game mechanics,
World generation, Versions and current-build acquisition notes advance
without changing earlier release dates or merchant prices and stock rules.

The human-edited Strider article and its uploaded screenshot are outside
this patch. Normal publisher ownership checks must continue to skip that
article, without adoption or overwrite. Any later source reconciliation
requires independent fact verification; this release does not perform it.

## Version 1.0.5.0 update

The official Steam announcement names **1.0.5.0** and was published at
08:06:14 UTC on **21 December 2026**. The public menu, version check and save
writer agree. The direct comparison is against 1.0.2.8: 32 of 284 code
entries change, with no added or removed entries. `game-data-1050` records
the new binary. All 40 runtime language files were independently compared
with the analysis copies; 17 new fingerprints cover Items and UI in eight
languages plus Turkish Bestiary. The remaining 23 fingerprints are reused.

Eleven definitions, 298-300 and 302-309, add the two Cairns, Ancient Energy,
Flask of Ancient Flames, Time Bender's Brew, Ancient Antidote, Potion of Silt
Blood, Poison Arrow IV, Sight of the Scaalmyr, Intact Bat Eye and Salve of
Wonders. Names cite `ItemTitles` in `items-en-1050`; numeric profiles cite
`gml_Object_databank_Alarm_1`. Station 301 is Ancient Brewery, not an item
definition or a portable twelfth item.

The initializer and effective values remain distinct. The numeric-ID recipe
pass gives the Cairns weight 1.12, Ancient Energy 0.92 and Poison Arrow IV
0.17 per arrow. Its recipe produces four arrows. Price sums one value per
component row, not quantity; the value adjustment uses nearest-even
`round`, as documented by GameMaker. Thus Distinct Cairn is **0.256 silver**,
not the half-up result 0.264. Both Cairns retain fractional-copper base
values through the existing base-value display; no integer coin rounding
or new merchant stock is inferred. Flask of Fire's initializer remains
0.35, but the new thrown-item exemption makes that its effective weight
instead of the old 0.17. Other existing processed item values are unchanged.

The ten new recipes cite the initializers, personal menu or
`menu_psynch`'s active station-301 branch, ingredient checks and crafting
yield handler. Eight belong to Ancient Brewery; two Cairns belong to the
personal crafting menu. `dungeonlike_areas` adds the brewery on a 37.5%
roll in the ordinary ruin-interior branch outside the active stage-eight
quest branch. `manager_area_Alarm_2` loads existing saved areas before that
generation path; there is no retroactive injection or global ruin guarantee.
`station_turnpass` preserves its infinite activity threshold. The new
generation draws can change later seeded interior choices.

Cairn placement, height-gated pale versus ungated orange map markers,
existing-map requirement, dismantling refunds and overlap redraw cite
`cursor_Draw_73`, `area_map_add_special`, `area_map_remove_special`,
`UI_Draw_64` and `obj_station_Destroy_0`. The displayed dismantle AP is not
described as charged: the direct branches do not call the AP helpers.
Normal placement still does. The shared sleep-menu structure does not make
a cairn a bed.

`player_item_consume` verifies the new stamina timer, capped AP restoration
and Wellbeing loss, all-cell poison and bleeding removal, burned-cell
restoration and Dark Vision sources. `player_endturn`,
`player_get_viewradius`, the guarded save/load fields and UI effect 32
verify timer stacking, one-turn decay and a 72-unit dark-radius floor,
not a universal four-tile maximum. Intact Bat Eye still performs the normal
food/sickness check. Poison Arrow IV's encoded extra damage is 3-4 per
positive attack-pattern cell, not a flat 3.4; projectile and attack callers
are cited. The ancient fire flask uses 10 damage within radius 32, compared
with the ordinary fire flask's 5.

Ihar gains the existing Steel Buckler at its shared fixed full-condition
value; merchant stock remains unlimited. Two new corpse entries cite
`obj_being_Alarm_0` and `loot_amountchances`: Mirkfang and Giant Mirkfang
each roll zero, one or two eyes with probabilities 11/18, 5/18 and 1/9.
The amount helper is not uniform over that range. Independent models
reproduce all thirteen old treasure pools exactly; only the two unrestricted
corpse pools gain Intact Bat Eye. Other new items are explicitly excluded
from general random treasure. Candidate selection now includes IDs through
309; undefined station 301 is not made into an item.

Controls and Areas own the inventory snapping, corrected controller
examine prompt, reverse blocked-path cleanup and conditional saved-wall
recovery. New sounds include distinct bleeding removal and brewing/effect
feedback. The announcement's quick-key fix has no new matching persistence
delta against 1.0.2.8; the camera coordinate recovery check is not presented
as proof of every reported transition fix.

Turkish now matches all 199 English Bestiary keys and all 442 item keys.
Nature and Keys remain complete. UI is 546/549: `DEMO/End`,
`InGame/Proceed` and `TTtitles/40` remain absent. The two Bestiary placeholders
are corrected. These are coverage observations, not a translation-quality
certification, and the missing-key `unknown` lookup behavior is unchanged.

Totals become **168 sources, 396 entities, 107 facts and 385 entries**.
The original 293-entry handoff changes only its already-amended loot
algorithm; new rows append. The 648 profiles preserve 3,259 scalars;
154 grids are unchanged. Metadata covers 435 illustrations and 355 crops.
Twenty-six new private PNGs cover eleven items, the brewery and versioned
Campfire originals/crops. Old Campfire Files and all human contributions
remain untouched. The human Strider page and screenshot are explicitly
preserved; normal publisher ownership checks must continue to skip Strider.

The four JSON publication caps increase narrowly to fit the reviewed new
records: game 704 KiB, catalog 656 KiB, details 784 KiB and illustrations
560 KiB. Provenance documentation grows from 136 to 144 KiB, image documentation
from 44 to 46 KiB, and the directly affected follow-up test from 20 to 21 KiB.
No game assets, raw text, decompiled source or private analysis
paths enter the repository.

## Version 1.0.5.1 update

The Steam announcement was posted at 08:36:35 UTC on 22 December 2026.
The installed public menu and version check identify 1.0.5.1. Compared with
1.0.5.0, nine of 284 code entries changed. All 294 processed item definitions
were recalculated in numeric ID order with nearest-even rounding: only Lantern
110 and Lamp Oil 112 change price, both to 5 silver. Lamp Oil's literal
maximum durability, used as oil capacity, changes from 150 to 220.
Distinct Cairn 299 remains 0.256 silver; no other processed price or weight
changes. No new item, recipe, sprite, sound or world-generation change belongs
to this patch.

Nine sources are added: `game-data-1051` and the English, Chinese, Spanish,
German, Polish, Brazilian Portuguese, Russian and Turkish UI fingerprints.
All eight UI files gain `Menus.InventorySnap`; the other 32 language files
are unchanged. The new key is present in all eight languages, not missing
from the seven non-English interfaces. Turkish's three older UI gaps remain.

The two item profiles and purchase/base-value rows are amended in place and
cited to `gml_Object_databank_Alarm_1`. `gml_GlobalScript_scr_items` establishes
the constructor's full-new-bottle capacity and preserved saved quantity,
`items_bonus_compatible` and `items_bonus_apply` retain the up-to-ten-unit
refill, and `item_get_realweight` retains 0.4 plus 1.2 times the current fill
fraction. A full bottle remains 1.6 kg. The unchanged treasure expression
uses the new capacity: nearest-even rounding gives the old upper bound 82
from 150 times 0.55 and the new upper bound 121 from 220 times 0.55.
Neither capacity change refills an existing saved bottle nor changes a
lantern's own 100/120-unit fuel capacity.

The independent treasure model reproduces all thirteen previous pool sets
before applying the two price changes. Only outdoor skeletons lose Lantern
and indoor skeletons gain Lamp Oil. These candidate changes do not imply
equal probabilities or guaranteed drops. Pool evidence and the existing
loot-distribution algorithm are amended; no other membership changes.

The existing controller-inventory algorithm now describes an optional
default-off checkbox, backed by `gml_Room_rm_int_Create`,
`gml_Object_obj_menu_Draw_64`, `gml_Object_obj_menu_Alarm_10`,
`gml_Object_cursor_Step_1` and `gml_Object_UI_Draw_64`. The menu's existing
Destroy and Alarm 4 paths call the settings writer. The existing deadzone,
six-tick repeat and inventory bounds remain; mouse navigation is unchanged.
Reset layout/hover and stick-swap hover changes stay on the Version page.
The Controls guide carries the setting's visible behavior; the adjacent
algorithm carries its source references without exceeding the guide's
sixteen-reference limit.

The combined publication retains every 1.0.5.0 item, recipe and artwork
addition. It adds no further image imports and does not change the protected
human Strider article or screenshot. Version 1.0.5.0 remains historical;
the current build, latest-version links and acquisition caveats advance
to 1.0.5.1.

## Build output

The builder reads exactly the named authored pages and vetted JSON. It sorts
titles, records, and evidence for deterministic output; inputs are not executed.
Structured text is enclosed in escaped `nowiki` content, then XML-escaped.
MediaWiki export 0.11 includes content byte counts and base-36 SHA-1 fields
(format requirements, not security claims).

Page/revision IDs are synthetic, local to the bundle. The fixed seed timestamp
`2000-01-01T00:00:00Z` makes output reproducible; it is **not** a publication date,
game release date, or evidence of historical research. No deployment hostname
is embedded; entity and File links are relative MediaWiki links.

## Encyclopedia identities and ownership

`content/facts/catalog.json` (448 KiB maximum) contains `schema_version: 1`,
`pages`, `classifications`, and `entry_links`, with reviewed `entry_display`,
`stations`, `unit_prices`, `currency`, `taxonomy`, `state_history`, `guides`, and `item_effects` additions. It changes presentation
without rewriting historical evidence:

- `pages`: `{entity, title, aliases}` for every item, being, nature record,
  skill, and damage type, exactly once. Titles are locked ordinary names. Only collisions
  receive qualifiers: `Turnip (item)` and `Turnip (nature)`. Do not redirect
  ambiguous `Turnip` to just one record. Aliases are explicit previous
  titles, emitted as redirects; none may collide with a canonical title,
  another alias, or an authored index. Namespace syntax, fragments, markup,
  noncanonical spaces/underscores, and duplicate titles are rejected.
  Every other authored cross-reference in the catalog and acquisition files
  (guide `related_entities`, `image_entity` and table cells; ability and
  location `related_entities`; station, taxonomy, faction, entry-link,
  state-history, currency, merchant-comparison, damage-source type and construction references;
  acquisition sources, rows and item notes) names an entity by this canonical
  title, never its source ID or an alias. Unknown titles and IDs are rejected at
  load. Only a record's own subject key (`entity`/`item` of the record being
  described), source entry/row identifiers and extracted loot-pool memberships
  keep source IDs; `tests/test_references.py` fails on an ID anywhere else.
- `classifications`: `{entity, kind, confidence, evidence, note}`, where
  `kind` is `npc`, `creature`, or `unclassified`. Name/dialogue/database
  evidence supports this navigation grouping, not universal hostility,
  friendliness, survival, or reachability. A missing classification remains
  visibly unclassified; it is never silently labeled an enemy.
  An optional original `summary` (at most 500 characters) explains a reviewed
  distinction on the entity's own page using the same evidence; technical
  `note` text remains in Source provenance. Unwanted Guard retains an inferred
  NPC grouping, with its friendly base faction, possible retaliation and
  unverified encounter/dialogue availability distinguished explicitly.
  NPCs may have a `location` object with `paragraphs` (one to three, each at most
  800 characters), `related_entities` (up to eight unique references),
  `confidence` and `evidence`. It owns original location/access prose separately
  from trade availability; citations remain in Source provenance. Supplementary
  `role: "location"` illustrations require that owner and never replace portraits.
  A being may also have one `ability` object with a plain `title`, one to six
  original `paragraphs` (at most 800 characters each), up to eight unique
  `related_entities` and eight `related_pages` pointing to reviewed catalog guides,
  plus its own `confidence` and `evidence`. The section lives only on that
  being's page; its evidence appears only in the local audit report.
  An optional `role: "ability"` illustration requires this owner, stays inside
  the ability section at a compact integer scale, and cannot become a portrait,
  entity icon or PageImages thumbnail. Viend's Healing section documents wound
  selection, range, priority, AP cost, exclusions and turn scheduling; it does
  not change the original research records or copy Resting's natural-healing rules.
- `entry_links`: `{entry, entities}` for reviewed editorial crosslinks to
  existing records. These are see-also relationships, not a place to add a
  mechanic or unsupported semantic claim.
- `entry_display`: `{entry, title?, summary?, conditions?, steps?, confidence?, evidence?, table?, notes?, example?}` gives
  bounded original reader wording for an existing entry. Omitted fields keep
  their original value; conditions alone may be null. An empty override `steps`
  list suppresses technical boilerplate while keeping its evidence and original
  record. Algorithm entries may add a `table` (`{headers, rows}`, two to six
  columns and up to thirty rows) shown before the steps, bulleted `notes`, and
  an `example` paragraph shown just before any mechanics illustrations. Technical stage/table
  labels can be replaced by reviewed descriptive titles without changing IDs,
  ordering, source evidence, or the underlying record. No guessed names for
  unidentified categories are introduced.
  Paired optional confidence/evidence fields support newly verified reader
  corrections. Source provenance lists those supplements separately and
  retains the original research citations. Recorder pickup remains owned by
  Story rewards and finds; its Eir hand-in and midnight progression are owned
  by the ordered journal entries, with item and character crosslinks.
- `merchant_profiles` optionally covers each documented stock owner exactly
  once with `{entity, conditions, spoiler, confidence, evidence}` and an
  optional `compare_with` merchant. These replace generic historical offer
  conditions without changing the offers. Competing per-offer condition
  overrides are rejected. Conditions occur once in the merchant's selective
  offer view, so item readers inherit the same availability and collapsed
  spoiler warning. Stock comparisons derive links to existing offer anchors,
  never a second stock/price table.

Five localized skill groups remain sections of Skills and have linked category
pages; seven damage types now have their
own pages, with Damage types retained as a directory.
Facts with an exact,
unambiguous entity-name/category match move to that entity's page; ambiguous
matches fail. In particular, legacy skill facts retain `page: Game mechanics`
in the immutable data but are rendered only on their skill owners.
The completed-turn clock fact is owned by Action points.

`taxonomy` contains `groups` and `tags`, each with `{title,index,members}` and
optional `{parents,summary,confidence,evidence}`.
Every item, creature, and nature record belongs to exactly one primary group;
cross-tags may overlap. NPC classifications cannot be bypassed by taxonomy.
Each membership points to the same canonical article.

`index` selects the existing readable index and root category, not necessarily
the immediate parent. Explicit `parents` contains one to four unique category
titles within that index and requires a concise original `summary`; omitted
parents retain the existing direct-to-index relationship. Confidence and
evidence occur together. Roots, localized skill groups and taxonomy titles
share one collision-checked graph, bounded to 128 categories. Unknown parents,
cross-index edges, cycles, orphans and empty leaves are rejected. An empty tag
may be a hub only when it has populated descendants. Primary groups remain
nonempty. Articles receive their direct categories and all ancestors, so edible
ingredients and other dual-role items also appear in the appropriate root
lists. Category pages link to their parents, children, direct articles and
readable index; no fake main-namespace category links or extra fact owners are
created.

The disposable reader smoke also compares actual MediaWiki category memberships
and namespace existence for every generated article/category with the exact
seed tags. It batches category queries, follows continuation, and verifies parsed
Skills and category browse links, rather than treating raw category text as proof
that the parser and category indexes agree.

`skill_groups` optionally supplies `{entity,summary}` once for each existing
skill-group entity. Category titles and all skill memberships are derived from
the localized group names and `game.json` group references, never a second
editable membership list. Wanderer, Survivor, Hunter, Warrior and Forager each
retain five skills, each with a `Skills#skill-group-<Group>` anchor. These are the
game's recorded groups, not a new prerequisite tree.

Equipment categories use the native `item_fits_slot` acceptance rules and
`myEquips.subSlots` declarations, not inventory dimensions or equip AP costs.
Fourteen descriptive slot labels cover 102 carried items and 105 memberships:
the three torches fit either hand. Helmet/hood, shirt/outer torso,
pants/leg armor and socks/footwear remain distinct slots. Arrows are accepted
off-hand ammunition, not weapon-family members. Non-ranged two-handed weapons
occupy both hands without being independently placeable off hand; bows leave
that slot for arrows. Built-in Unarmed is excluded from inventory equipment.

Items and Category:Clothes display the 30 clothing members under Headwear,
Shirts, Outerwear, Cloaks, Gloves, Pants, Socks and Footwear, intersecting the
primary Clothes group with those reviewed slots. Each primary item anchor
appears once even if slot tags overlap; unmatched future members stay visible
under Other clothing. Slot links retain access to protective equipment in
other primary groups.

Armor now uses the same slot evidence: the 18 primary Armor members are
partitioned into Head armor, Torso armor, Armored gloves, Leg armor and Shields.
Each armor section is ordered by armor points, then price, so it reads basic to
best. Belts and backpacks (formerly Carrying equipment) lists Belts, including
Magi's Ropebelt, and Backpacks by their reviewed slots.
These child categories are derived intersections, not another editable
membership list. Each links to Armor and its equipment-slot category.
Validation rejects missing or overlapping armor-slot coverage.

### Aggression factions and added inventory capacity

`catalog.aggression` owns reviewed `factions` (integer `id`, descriptive `title`,
`summary`, `members`, `confidence`, `evidence`) and shared original `paragraphs`
with their own confidence/evidence. All 36 beings must belong to exactly one
faction. Seven creature factions replace the former primary Bestiary taxonomy;
the friendly faction's 11 NPCs remain under NPCs. Earlier appearance categories
are retained only as secondary navigation. Faction names are editorial, not
invented lore organizations.

The source-traced `beingDB.team` groups are 0 (friendly NPCs), 3 (mixed wildlife),
4 (Giant Slug), 5 (Scaalmyr including Mutated Unwanted), 6 (Toadkin), 7 (Viper and
Red Fang), 8 (Nightmare and Raving Unwanted), and 9 (trolls). The player's team 1
is separate. `being_get_target` normally excludes equal teams but explicitly
permits team 8 to target faction-mates; self is excluded. Team 0 additionally
skips the player. Eligibility still depends on acquisition checks, and
`attack_aftermath` retaliation can assign the attacker without a team check.
Do not turn these rules into an unconditional friendliness or hostility claim.
The register cites the initializer, target-acquisition and retaliation sources.

Exactly 13 equipment items receive storage subinventories in the reviewed
`item` constructor: four backpacks, four herbalist belts, three pocketed vests,
Hiker's Shirt and Hiker's Pants. Each new profile supplies the positive integer
properties `inventory-slots-added`, `storage-grid-width` and
`storage-grid-height`; the bonus must equal the grid area. Profiles describe
storage available while equipped, not item footprint, weight allowance, stack
limit or total player capacity. Each grid remains separate; replacing equipment
replaces that item's contribution. Forager's Vest adds exactly 9 cells (3 x 3).
Hidden Hollow's placed storage is not an equipment bonus. The capacity category
must match all capacity profiles and cover every Belts and backpacks member;
all members must have a reviewed equipment slot. Item stats and browse tables
use the same profiles. These are source-traced facts, not runtime playtests.

Recipe ingredients and their acquisition categories are derived, not stored
as another membership dataset. The 53 inputs across inventory recipes and
in-place construction are joined to named creature loot, source-owned
gathering/search records, merchant offers and recipe outputs. Creature drops,
Gatherables, Purchased ingredients, Crafted ingredients and Other ingredient
sources overlap without changing material families. The only current merchant
intersection is Iron Arrow; Flint also has a starting grant. Pool-only routes
are labeled eligibility under Other ingredient sources, never promoted into
the first three groups. Inputs lacking any recorded route retain an explicit
Unverified ingredient sources link to their item notes. Empty method categories
are not generated. All displayed source links target existing owners and anchors,
not copied quantities, prices or guarantees.

Weapon and material families are editorial browsing labels based on reviewed
names, definitions, profiles and recipe roles, not invented native item types.
Axes retain their cutting/chopping role; Heavy Branch remains a weapon, wood
material and fire-making supply. Food ingredients are exactly the intersection
of reviewed food definitions and inventory-recipe inputs. Lamp Oil stays out
of food. Repair kits, successful outdoor Map Drawing Kit use, and thrown
Summoning Stone are consumed by their traced handlers; a rejected indoor map
attempt does not consume a kit, and from 0.8.9.9 neither does an attempt while
already carrying a map of the current area. Summoning Stone is not a damaging thrown flask.
Flax and Linen remain explicitly localization-only. Numeric facts, recipes,
acquisition rows and illustrations are not rewritten for classification.

Category titles are generated in namespace 14; arbitrary namespace titles
remain forbidden in the entity registry. Groupings of creatures remain
editorial navigation, not biological claims.

`guides` contains bounded original paragraphs, existing related-entity page titles,
confidence and evidence for the seven damage owners and the finite mechanics
owners: Health and armor, Action points, Satiation, Stamina, Focus, Temperature,
Wellbeing, Foods, Resting, Weather, Armor points and Tree health and chopping. Optional `related_pages`
links only to other existing reviewed guide records. New mechanics owners are generated only
when their evidence-backed guide exists, never as empty schema placeholders.
Optional `image_entity` and `image_caption` must appear together and reuse an
already approved illustration with a contextual caption, not a fabricated stat
icon or duplicate image record.
Optional `section_titles` matches the paragraph count, with null for a
continuation paragraph. Explicit related-guide and related-entity names become
safe links without treating prose as executable wikitext.
Optional `index_page` names another reviewed guide that is not itself indexed;
the guide then links back to that index instead of Game mechanics and the Main
Page, and the index lists its pages. Terrain indexes one guide per ground kind and
Areas one guide per area kind (the game's own word; it never says biome or zone).
Optional `tables` (at most 12) and `images` (at most 12) follow a section index
given by `after`. A table has 1 to 10 column headings, 1 to 64 rows and an
optional caption; each cell is literal text, one `entity`, `page` or `tile`
reference, or a list of 1 to 12 such references joined with commas. An entity cell
names the canonical page title, such as `{"entity": "Titanspine Crab"}`. Entity cells reuse the Item and Creature templates or the
ordinary icon link, page cells must be reviewed guides, and tile cells must be
Terrain-indexed pages, rendered with `{{Tile}}`. Placed images name an approved
illustration whose `guide` target is that page (or that has no guide target);
an area page may also place a ground page's `tile` illustration.
Percentages in the area and tile tables are computed from the game's spawn,
tree and generation weights and rounded to two decimals; tougher-form odds are
listed separately. Guides with numeric tables may cite up to sixteen evidence
references instead of eight.

The meter pages own their contribution thresholds and ordinary losses;
Wellbeing owns the combination, rounding, active-effect and shared difficulty
rules. Resting owns bed/sleep recovery and natural healing, and Action points
retains the completed-turn clock. Per-rank values remain on skill pages.
`item_effects` records `{entity,paragraphs,confidence,evidence}` for a unique item
and one to four original paragraphs. Those consumption effects render only on
the item, with source references on Source provenance; overview guides link to
them rather than copying their amounts. Seeds use a "Where to plant" heading.

Personal temperature is a normalized cold-to-hot meter, not a physical-degree
scale or the same thing as the ambient-temperature interpolation on Weather.
Accident modifiers belong to relevant action checks, not an automatic roll
each turn. Bed-state AP refill is suspended, so explicit bed recovery is not
silently doubled. Rest healing uses the reviewed inclusive wellbeing threshold
and excludes burned-away cells. An unreachable duplicate food-handler branch
is not treated as an additional effect.
Reverse damage links are derived from profiles, never guessed
from weapon names. Remedies and related skills link back to the rule owner.
`state_history` links two being records and a canonical quest, with attributed
operator confirmation and optional source evidence. Revival instructions stay
in Quests and journal, not copied onto character or potion pages.

`damage_sources` adds explicit projectile-handler evidence for ammunition and
thrown effects not represented by an ordinary weapon's profile damage class.
Each row has `{entity,damage_type,delivery,summary,confidence,evidence}`; delivery
is `ammunition` or `thrown`. Effects and their amounts belong to the item.
Damage-page reverse lists contain only source links and delivery labels.
The three poison arrows override the bow's damage class. The two reviewed
flasks bypass armor, so general Poison/Fire rules explicitly distinguish
ordinary direct hits from item-specific thrown exceptions.

Merchant offers are primarily owned by the merchant. Recipes belong to the
output item (lowest stable item ID if a future recipe has several outputs).
Loot belongs to its uniquely identity-cited being, otherwise its outcome item;
unassigned/empty outcomes and general loot rules use Loot mechanics.
Skill mechanics entries use
the exact existing `<skill-id>-mechanics` association. Other algorithms and
quests retain their topic owner. Generic skill allocation is on Level
progression, not the Skills directory. Crafting is a workstation directory;
Inventory crafting owns general carried-tool requirements. Station-specific
behavior lives on the relevant workstation, with links to skills instead of
copied skill formulas.

Typed merchant/item/input/output/outcome references and exact matching entity
identity evidence produce bidirectional links. No substring guessing or
weight-to-probability normalization is used. Each complete record has one
primary editable wiki owner. Acquisition and workstation tables transclude
named views of those owners instead of creating editable copies of prices,
ingredient quantities, AP costs, or stock conditions. Ingredient and NPC links
do not copy quest prose. Identical recipes may share one row with all applicable stations, but
different inputs, outputs, costs, or conditions remain distinct. Retired
identifier-based anchors (`entity-`, `fact-`, `entry-`, `profile-`, …) are not
kept; see [Readable anchors](#readable-anchors).

Source provenance keeps IDs, hashes, confidence, evidence references, and
methodology. It points to the editable gameplay owner rather than duplicating
its values or prose. Reader pages contain invisible readable anchors, not
visible machine labels or repeated citation columns. Exact duplicate legacy
initializer facts and profile fields can share the same value row and retain
both anchors. Initializer crafting cost and yield share the canonical recipe
cells only when all relevant recipes agree on value, units, confidence, and
source-field scope; mismatches remain explicit stat rows. Ingredient "Used in"
links point once to each output's Recipes section, while each recipe keeps its
own anchor on that output. Base, conditional, and potential values are not summed or
converted into invented final stats.

### Readable anchors

`tools/wiki_anchors.py` builds each anchor from a kind prefix and the canonical
title (spaces become underscores), omitting the entity on its own page:
`Items#item-Iron_Hand_Axe`, `Bestiary#creature-Sceetler`, `NPCs#npc-Captain_Eir`,
`Giant Slug#base-armor` (fact), `#stats-base` (profile), `#health-grid`,
`#attack-grid-melee`, `#image`, `Iron Hand Axe#price`,
`Magus Clay#offer-Iron_Hand_Axe`, `Sceetler#loot-Plant_Fiber`,
`#recipe-<Output>`, `Quests and journal#quest-Find_Bhato`, `#rules-<Entry>`,
`Beehives#acquisition-Honey` and `Random treasure#pool-item-chest-common-Amethyst`.
Repeats on one page are numbered `-2`, `-3`; recipe anchors are numbered
wiki-wide because workstations transclude them. Offer, loot and acquisition
anchors are `noinclude`, since item pages transclude several owners' rows.
The builder rejects repeated anchors and generated links to missing lowercase
anchors. No identifier-based or compatibility anchors are kept.

The CLI and Docker smoke load the checked-in registry and supplemental files
explicitly. `build_pages` also supports small caller-supplied datasets: omitted
catalog/profile arguments use a generated title proposal and no profiles.
Publication must use the reviewed inputs, not an automatically renamed
registry. Tests reject title collisions and verify complete record coverage.

## Workstations and user reports

Station rows contain `{id, title, entity, methods, summary, acquisition,
confidence, evidence}`. `entity` is either the existing canonical item ID
(the title must match) or null for a non-item workstation. `methods` account
for every exact source recipe-method label, without creating fake item IDs.
Optional `notes`, `related_entities`, `related_stations`, and `quest_entries` provide original
station behavior and verified crosslinks. Optional `variants` have `{id,title}`.

One Alchemy workstation article covers early-game and later-game variants,
with a shared illustrated recipe table; both variants' identical recipes
are edited only on output-item pages and displayed through selected rows.
Armor workstation is identified
at Bhato's hideout with an evidenced follow-up-conversation unlock; it is not
marked unused merely because the item-title table lacks an entry.

Optional station `reports` are `{id, section, text, attribution, recorded_on}`.
The section is null or a known variant ID; attribution must be `Wiki operator`
and the date is ISO format. These are explicitly user-reported gameplay in
technical provenance, distinct from source-file evidence. Personal
correspondence and private identities are never included.

## Item-owned prices and currency

`unit_prices` contains version, verified unit, bounded original context,
`prices`, and exact `covered_offers` / `unresolved_offers` ID sets. Each price
is `{entity,value,confidence,evidence}` for a known item. Values are nonnegative
finite numbers, never booleans. The reviewed unit is silver coin equivalents.
The offer coverage is validated against actual merchant-to-item references.

The original 36 price records are preserved. Six additional reviewed values
retain their initial prices after the actual numeric-ID-ordered recipe-value
pass, with the game's comparison and rounding behavior, rather than a recursive
or quantity-multiplied reconstruction. The builder publishes the curated
results; it does not reimplement the game engine. All 42 standard prices now
cover the 63 offers, with none unresolved. Each
offered item owns one selective price value: the Value row of its summary
box, anchored `#price`. Buying links to that row instead of repeating it.
The same item's matching raw initializer-value row is folded into it rather
than rendered twice. Merchant wares use `{{:Canonical item title}}`; the rest
of the item article is not transcluded. A base value below one copper is shown
as decimal copper (`14.4 copper`), never as a bulk `N copper per D` price. Actual vendor-specific prices, if
separately documented, remain owned by the vendor offer instead.

### Named selective views

The pinned runtime explicitly loads bundled ParserFunctions. A shared block uses
`<onlyinclude>{{#switch:{{{view|<noinclude>page</noinclude>}}}|page|VIEW=CONTENT|#default=}}</onlyinclude>`.
On its own article the default is `page`; during inclusion it is empty.
Price blocks also accept an empty case, preserving `{{:Item}}` exactly.
A coin page's one unparameterized block is its row of the guide's single
Denominations table; the header stays on the guide.
Multiple balanced blocks are intentional; counting one pair per article is
no longer a valid readiness check.

| Reader | Inclusion | Editable owner |
| --- | --- | --- |
| Merchant wares | `{{:Item}}` | Item's summary Value |
| Workstation recipe table | `{{:Item|view=recipes|station=station-id}}` | Output item's recipe rows |
| Item seller row | `{{:Merchant|view=V|item=Item title}}`, V = `offers`, `location`, `availability` (`offer-quantity`, `offer-price` when recorded) | Merchant's offer cells and shared notes |
| Item loot rows | `{{:Source|view=loot|item=Item title}}` (`item=empty` for nothing) | Creature or other documented loot owner |
| Item loot qualifier | `{{:Source|view=loot-note}}` | Source's `loot_context` |
| Item random-source context | `{{:Source|view=pool-source|pool=pool-id}}` | Source's condition, including tier/attempt qualifications |
| Item pool reference | `{{:Random treasure|view=pool|pool=pool-id|item=Item title}}` | Compact eligibility reference and shared story gates |
| Currency guide | `{{:Coin}}` | Coin's value/weight/stack summary |

`acquisition.json` is a separately bounded, build-matched source register
(256 KiB maximum). Its named source pages own original context, explicit
conditions, quantities, rational conditional probabilities, and source evidence.
Starting equipment and Dead camp contain 17 fixed records, distinguishing
difficulty-dependent grants from the initial contents of two separate camp
containers. Certainty is conditional on the recorded event, not repeated stock
or respawn. Unknown probabilities require an explicit note and never become
zero or a guessed percentage. Terminating percentages are exact; other
probabilities retain their exact fraction and selection scope.

An item's Buying section is likewise one table that it heads itself: Seller,
Location and Availability, with a row of cell views per merchant. Wide tables
clear the floated summary box instead of squeezing beside it.

Items select these source rows with the existing `view=loot` contract.
Loot and acquisition rows share fixed columns (Source, Item, Quantity,
Conditional probability, Conditions and notes). The owner prints the header
and notes outside `<onlyinclude>`; each row is its own `loot` block, and its
Item cell is `<noinclude>`. An item page therefore writes one four-column
header over the rows of every source, then the quantity note and each
source's `loot-note` once. Before 2026-10-21 each owner returned its own
header and notes, so an item got one table per source, header-only tables
for sources whose other table held its rows, and repeated notes.
Historical loot records can be assigned to a named source through
`existing_entry_ids` without modifying or copying the original research entry;
the record then renders only on its source page. Source titles,
item references, inherited entry ownership, related pages, evidence, and
contextual approved image references are validated before publication.

The complete acquisition register has 21 source pages, 130 new rows, and ten
pools with 538 memberships. The original 43 enemy-loot rows remain in place;
all 27 historical world-loot entries acquire explicit source owners.
Source `loot_context` is a single editable shared block, exposed as the
`loot-note` view: the boulder's pre-loot Viper interruption and conditional
insect-distribution scope appear once under each reading item's table.
Being/nature illustrations reuse existing approved entity records just as item
illustrations do; no source image creates a synthetic entity or a new upload.

Pool membership means eligibility under at least one valid source budget,
not an equal or guaranteed final chance. The owner and unfiltered pool views
show alphabetical Item/Category tables with all member anchors; shared rules
and each pool's budget appear once on the owner. Item-filtered views instead
return a short linked pool reference, without an empty quantity/probability
table. Named source contexts remain separate, including chest-tier, bonus and
retention checks. The generator's counted-attempt limit, diminishing budget
and condition/stack rules are established. Fixed-context outcome probabilities
could be modeled, but proposal, accepted-selection and whole-container chances
are not interchangeable and no new drop rates are calculated here.
Item-specific gates have one canonical shared block, selected alongside
the applicable member: Summoning Stone's story requirement is present in its
filtered chest-pool views. Source context and pool tables use separate constant
arguments, so their dependencies are statically visible without dynamic
forwarding or recursive inclusions. Tier odds, bonus-generation checks, and
retention checks must not be relabeled as per-item probabilities.

Seven `item_notes` cover built-in equipment, the in-place construction action,
Calmia Root gathering advice, and four explicitly unverified items. The latter
distinguish absent item definitions from valid definitions without a verified ordinary route. These
are limits of this inspected build, not universal impossibility claims.
The `gathering` note keeps Calmia's intact-item sale proceeds on the item owner;
it does not create a standard purchase-price record or a default price view.
The plant source owns the purple-flowered overworld identification and base
harvest yield. That yield is not a count of plants in a patch, and its
Green Fingers bonus is separate from additional insect stacks.
Context on a related entity can explain a distinct caller, such as the
single berry-insect check versus Creepy-Crawlies' repeated ground checks.

`catalog.construction_recipes` records in-place outcomes separately from the
unchanged 96 inventory-producing recipe variants. Each record has a validated
action owner, registered station, ingredient quantities, base AP, and an
explicit `result.kind = in-place`; an inventory output field is rejected.
Raft Base's completion row is transcluded from Finish Raft with `view=recipes`.
Matching literal initializer AP/yield fields are folded into that canonical row,
including the stronger directly observed construction evidence. Profile
records and provenance are preserved; the completed structure is not
Survivor's Field Kit and no fictitious completed-raft item is introduced.

Recipe inclusions return HTML table rows, not a second table or owner article.
Each row filters the requested station; its ingredients, output, AP, conditions,
and anchors occur once in the editable owner. Shared table markup is
ordinary MediaWiki-supported HTML, avoiding table-pipe escaping in parser
functions. Merchant offer inclusions return a filtered table. Standard price
cells are enclosed in `noinclude`, so an item selecting its sellers does not
recursively transclude itself for a price. The item's own single price is shown
beside seller availability, not copied into the item summary.

The builder validates every generated transclusion owner and declared view.
The migration planner records all parameterized dependencies rather than
silently skipping unknown or missing contracts. Structural checks do not
execute MediaWiki; the disposable integration test separately proves normal,
default, filtered, and live-edit behavior without cache purges or reimports.

`currency` preserves the reviewed build confirmation, three coin definitions,
and seven original rule explanations, plus a reviewed stock/funds rule, with
evidence and confidence. Optional `standard_merchants` must exactly match the
documented offer owners and cannot override an explicit finite offer quantity.
The concise stock rule retains Currency and trading as owner, `view=stock` and
the `currency-trade-stock-and-funds` anchor. Only Category:Merchants transcludes
it at browse level; its six members derive from documented NPC offers.
The merchant index and full NPC pages link there. NPC links are `noinclude`-only:
filtered offers repeat neither the stock rule nor its link and remain leaves.
Reviewed NPC location links replace historical unknown-location display text,
without rewriting the offers or copying location prose into seller views.
The finite stock projection must contain exactly its rule, with no article
links, anchors, tables or extra parser dependencies.
Quest-item and early Rift Weave sale restrictions remain separate from merchant
cash availability; an unpopulated Trade dialogue option creates no stock list.
The schema validates positive value/weight fields, coin identity, gram/kilogram agreement,
and exact agreement with existing profile values. Coin pages alone own value,
weight, and stack limits in selective summary tables; Currency and trading
transcludes those tables instead of hardcoding conversion/weight duplicates.

The guide distinguishes purchase value from condition-adjusted resale.
Fuel-based reduction replaces durability reduction when the required fields
exist; they are not multiplied. Rounded copper change is not claimed to
guarantee perfect sub-copper value preservation or globally optimal coin count.
The builder reports these reviewed rules; it does not execute game logic or
claim that a local arithmetic mirror was a gameplay test.

Unit-price decimals are parsed directly as `Decimal`, not binary floats.
Displayed whole-copper values are decomposed into the fewest gold, silver and
copper coins, using accessible text and only approved coin File references.
Sub-copper purchase amounts fail explicitly rather than being rounded.
This display policy does not alter the game's separate change rounding.
Literal initializer values are not reformatted into asserted shop prices.

## Compact typed profiles

`content/facts/entity_details.json` (768 KiB maximum) has:

```json
{
  "schema_version": 1,
  "properties": [
    {
      "id": "example-property",
      "label": "Original property label",
      "unit": null,
      "description": "Original explanation of the field and its interpretation."
    }
  ],
  "profiles": []
}
```

Each profile is `{id, entity, context, confidence, evidence, values}`.
`values` is an object mapping one to 64 declared property IDs to finite
numbers, booleans, or null. Numeric magnitudes cannot exceed 10^15. Null
means unknown, never zero; strings, arrays, undeclared properties, duplicate
IDs, and missing/invalid evidence fail validation.

The profile's context, evidence, and confidence cover **every included value**.
Split profiles when evidence differs. Distinguish a literal initializer from
later postprocessing or a runtime measurement, particularly for weight, price,
damage, and availability. Shared labels/units/descriptions are original,
bounded prose, not copied item descriptions. Profiles supplement historical
facts rather than silently replacing them or claiming complete mechanics.

The current profile snapshot contains 49 property definitions, 475 profiles,
and 2,559 scalar values for 297 entities (245 items, 36 beings, 16 nature
records). The original 48 definitions/372 profiles/2,456 values are preserved
exactly; 103 added profiles document equip costs. Seventy-five original profiles describe the initializer's computed
attack-pattern totals. HP-grid dimensions are not presented as an invented
total HP. Literal weight/value fields are explicitly before recipe
postprocessing and trade/runtime changes. Flax and Linen retain source-known
name pages but have no invented initializer profile.

Optional `grids` contains at most 256 records with
`{id,entity,kind,rows,context,confidence,evidence}`. Kinds are `health`, `melee`,
or `ranged`, unique per entity. Each rectangular row-major matrix has 1-32
rows/columns; null is a hole. Occupied attack cells have integer `{min,max}`,
including zero-to-one cells but excluding zero-only cells. Health cells have
`{health:1,armor:0..3}`: armor is not extra HP. Every grid's dimensions or
range sums must agree with its original scalar profile. The reviewed release
contains 118 grids: 36 base health and 82 attack patterns.

Original accessible HTML tables preserve shape and orientation without
image bytes or a runtime extension. Grid-owned dimensions/totals replace
duplicate profile rows while retaining their `stats-…` anchors. Item attack patterns
are not labeled melee-only, particularly bows. Damaged/story-specific health
instances are never substituted for base shapes.

Three metadata-only shared illustrations map armor levels 1, 2, and 3 to the
reviewed bronze, silver, and gold shields. Evidence identifies the health-cell
draw routine's raw values 2, 3, and 4 and the corresponding UI sprite frames
11, 12, and 13; these raw values are not additional HP. The curated grids remain
unchanged. Only occupied armored cells use the approved 32px shields; one-HP
semantics and armor counts remain in title, ARIA, and alt text. Unarmored cells,
null holes, attack ranges, and all grid coordinates/dimensions are unchanged.
The guide supplies a small legend. Required missing/unapproved shield metadata
fails the build explicitly. The finite target mapping and server-only rights
workflow are documented in [IMAGES.md](IMAGES.md).

Explicit property IDs select display units: fraction-based chance,
waterproofing, insulation, satiation and tinder fields become percentages;
AP costs link to Action points; verified weight uses kg/g. Armor and durability
have plain labels and numbers. Movement, time, distance, and other unsupported
units are not converted to invented real-world quantities. Stored values
and source scope are unchanged. Initializer weight/value caveats remain
visible; technical source terminology stays in Source provenance.
The six ammunition `extra-damage` fields are encoded minimum/maximum ranges,
not fractional direct damage. Their display decodes the verified projectile
logic while retaining the raw profile values. Health and armor owns the
shared per-occupied-cell bonus-roll explanation.

Image metadata has its own exact allowlist and schema, described in
[IMAGES.md](IMAGES.md). Neither supplemental file changes `game.json`, carries
image bytes, runs extraction, or authorizes deployment.
