# MirkLurk Wiki

An independent MediaWiki foundation for **MirkLurk**, built from original writing,
short factual names, and carefully qualified mechanics observations. This
repository does **not** contain the game, its assets, its localization prose, or
decompiled source.

The initial curated snapshot contains 336 name records and 79 numeric facts
supported by five source-file fingerprints. Names establish source associations,
not availability or combat behavior. The 28 localization-described mechanics have
not been runtime-verified; the other 51 facts are qualified initializer
observations. The operator first confirmed build **0.8.1.5**, corroborating
the inspected menu label.

The wiki now documents **0.9.0.0**, the official patch the operator installed
on 2026-10-14. Its content was first tested as **0.8.9.9** on the Steam beta
branch `next_version_tester` (2026-10-13). Against that test build only
`data.win` changed, with fixes and no documented value changes; it has a new
`game-data-0900` fingerprint, and the localization files still match the
0.8.9.9 fingerprints. Its menu label matches. Against 0.8.1.5, four changed files (`data.win`, `Items.ini`,
`Bestiary.ini` and `UI.ini`) have new source fingerprints alongside the
0.8.1.5 ones; `Nature.ini` is unchanged. The update adds 24 entities
(17 items, six beings and the Leeching damage type), renames Unwanted Guard
to Survivor and Fire Striker to Fire Bond, and adds 43 entries: 25 merchant
offers, one recipe, 12 corpse-loot entries and five quest notes. Changed
values cite the 0.8.9.9 fingerprints; unchanged records keep their 0.8.1.5
citations. The public **Version 0.9.0.0** changelog
lists the new content and every documented value that changed, with its 0.8.1.5
and 0.9.0.0 values, plus the fixes since the test build; each page it links gets
a "New in" or "Changed in" link back. The old **Version 0.8.9.9** title redirects
there. [Provenance](docs/PROVENANCE.md#version-0900-release) records the amendments.

Patch **0.9.0.1** followed on 2026-10-15. `data.win`, `Items.ini`, `Bestiary.ini`
and `UI.ini` have new `-0901` fingerprints; `Nature.ini` is unchanged. Orbs now
have 30 durability and cost 1 per cast, with higher drains for six of them;
Magus Clay's boss form gains one armor layer per cell; Poison Arrow II and III
cost more; Butchery's extra-item roll applies only to hides and meat; poison
and bleeding keep ticking off-screen; and Clays' Magus Hood is renamed Clay's
Magus Hood, with the old title kept as a redirect. The **Version 0.9.0.1**
changelog lists each change.
[Provenance](docs/PROVENANCE.md#version-0901-update) records the amendments.

Patch **0.9.0.2** followed on 2026-10-16. Only `data.win` has a new fingerprint,
`game-data-0902`; the English text files still match their 0.9.0.1 fingerprints.
No documented value changed. Throwing from a stack now lowers carried and bag
weight, placed outdoor light sources light up again each night, and the main menu
keeps playing music and shows drifting snowflakes. The **Version 0.9.0.2**
changelog lists each change.
[Provenance](docs/PROVENANCE.md#version-0902-update) records the amendments.

Patch **0.9.1.0** followed on 2026-10-21. `data.win`, `Items.ini` and `UI.ini`
have new `-0910` fingerprints; `Bestiary.ini` and `Nature.ini` are unchanged.
It adds **Flint (Large)**, a 2.5% find in five forage-spot tables, and the
**Flint Dagger** crafted from it, with stats, recipe, loot, treasure pools,
categories and icons. Planting costs 6 AP instead of 8 and six seed recipes
are cheaper; coins and gems keep their full value; Forager's, Explorer's and
Expedition Vests no longer count as armor for Tailor-Made; rifts no longer
spawn in Vast Waters; and Controls covers Balanced Zoom, longer scouting and
the on-screen name keyboard. The **Version 0.9.1.0** changelog lists each change.
[Provenance](docs/PROVENANCE.md#version-0910-update) records the amendments.

Patch **0.9.1.2** followed on 2026-10-22. Only `data.win` has a new fingerprint,
`game-data-0912`; the English text files still match their 0.9.1.0 fingerprints.
No documented value changed. You can click far tiles you can see, such as while
scouting, and ranged attacks go ahead on visible targets within range and line of
sight. Pages show 0.9.1.2 values, and the **Version 0.9.1.2** changelog lists each
change. The **Versions** page lists every documented version, newest first, with
its date and a one-line summary; the Main Page and Game mechanics name only the
latest version and link there. **Version history** and **Patch notes** redirect to it.
[Provenance](docs/PROVENANCE.md#version-0912-update) records the amendments.

Patch **0.9.2.0** followed on 2026-10-29. `data.win`, `Items.ini` and `UI.ini`
have new `-0920` fingerprints; Bestiary and Nature are unchanged. Five shields
gain innate block chances, Shield Savant adds to them, and successful blocks
wear the shield. Eight creatures gain blocking and Scaalmyr Warrior's dodge
falls to 10%. Matching torches stack to three and unlit torch attacks are blunt.
The **Version 0.9.2.0** changelog also covers inventory rotation, carry-weight
fixes, distant-attack reactions and optional saved container transparency.
Pages now show 0.9.2.0 values; no entities, recipes or icons were added.
[Provenance](docs/PROVENANCE.md#version-0920-update) records the amendments.

Patch **0.9.5.0** followed on 2026-11-05. Four new fingerprints identify the
binary and regenerated Items, UI and Bestiary files; Nature is unchanged.
It adds Snail Shell Shard, Intact Snail Shell, Giant Snail and Toadkin Shaman,
including approved externally hosted art, exact health grids, regeneration,
spawn conditions and loot. Wood Buckler is renamed Wooden Buckler with a redirect.
Death modes, terrain AP, skill milestones, adjacent crafting and corpse exclusion,
rain, advice and equipment fixes are reflected in the existing guides as well as
the **Version 0.9.5.0** changelog. Reserved equipment names are not obtainable items.
[Provenance](docs/PROVENANCE.md#version-0950-update) records the amendments.

Patch **0.9.5.3** followed on 2026-11-06. A new binary fingerprint records
nine changed code entries compared directly with 0.9.5.0; the regenerated
English files and static databanks are unchanged. Existing guides now cover
same-kind equipment replacement, fire prerequisites, guarded rest and Focus
recovery, raw Wakebug's focus gain, and held versus placed light timing.
No new released entity or icon import is inferred from unused artwork.
[Provenance](docs/PROVENANCE.md#version-0953-update) records the comparison.

Patch **0.9.5.5** followed on 2026-11-11. The direct comparison with 0.9.5.3
updates status scans, opportunity attacks, placement, rift pits, conditional
Crawl burn recovery, sleeping wetness and rain protection, bag moisture exchange
and fire sparks. A new Keys source is recorded; Nature is retained unchanged,
not described as regenerated. Static definitions and wiki-used art are unchanged.
[Provenance](docs/PROVENANCE.md#version-0955-update) records the exact scope.

Build **0.9.5.6** is associated with the 2026-11-12 Simplified Chinese
announcement, which does not name the version or prove an exact release time.
The direct comparison with 0.9.5.5 records packaged Chinese language files,
seven additional Chinese-font glyphs, a second menu flag and two audio-emitter
cleanup fixes. Gameplay, generation and wiki artwork are unchanged.
[Provenance](docs/PROVENANCE.md#version-0956-update) distinguishes packaged
translations, fresh unchanged English files and retained Nature.

Patch **0.9.6.5**, announced on 2026-11-19, is compared directly with 0.9.5.6.
The cumulative update adds three item and two spider definitions, with normal
spider-cave access explicitly unconfirmed, rebalances Scaalmyr Geomancer,
and documents Spanish/Portuguese, windowed display, nearby fuel and save fixes.
All five English language files are regenerated, including unchanged Nature;
packaged translations and the limited Borderless-key migration are distinguished.
[Provenance](docs/PROVENANCE.md#version-0965-update) records the exact scope.
The 0.9.6.0, 0.9.6.1, 0.9.6.2 and 0.9.6.5 announcements have separate
version pages. Source-only changes remain qualified as observed by 0.9.6.5
in the direct comparison, without inventing intermediate-build histories.

Public **1.0**, released on 2026-11-25 and identified by its binary as
**1.0.0.0**, ends Early Access.
The 13 item additions, recipes, cave entrances and raft/tree behavior are documented
with unchanged approved artwork. Release
changes include 14 achievement checks, German, crafting XP rounding and the
spider cave's dungeon-like exposure. Its ordinary population updater still exits
before the later dungeon fallback.
[Provenance](docs/PROVENANCE.md#version-1000-update) records both baseline
comparisons, 25 language fingerprints, source caveats and exact artwork reuse.
Retained extraction metadata remains historical evidence; gameplay has one
current stable reference rather than separate tester explanations.

Patch **1.0.1.0**, released on 2026-11-26,
corrects blocking recognition for Iron Shield, Steel Buckler and Wooden
Shield without changing their stats, adds Russian with selective female-text
variants, and corrects fonts, translations and long equipment labels.
[Provenance](docs/PROVENANCE.md#version-1010-update) records the exact nine-entry
comparison and 30 verified language files. No new item art or world-generation
changes are introduced.

Patch **1.0.1.5**, released on 2026-11-27, adds Polish and an
eating-sound option that substitutes a UI thud, fixes
newly finished raft interactions, and changes the distinct saved spider-cave
revisit caller. Placement can fail and saved non-spiders are not purged;
the ordinary population updater's early exit remains unchanged.
[Provenance](docs/PROVENANCE.md#version-1015-update) records 11 changed code
entries, 35 verified language files and the additive historical caller evidence.
Existing stats, fonts and approved item artwork are unchanged in that patch.

Patch **1.0.1.8**, released on 2026-12-02, added the next stable reference.
It adds the craftable Flint Axe and empty Hidden Hollow deconstruction,
adjusts raft/sand movement, rain ending and Serpent Fang value, separates
Shaman treasure from corpse meat, and tightens post-Scaal ambient spawning.
Inventory, shelter, tool-picker, Codex and fire-menu fixes retain their
source-supported limits. [Provenance](docs/PROVENANCE.md#version-1018-update)
records 20 changed code entries, all 35 runtime language hashes, the ordered
0.43 kg axe calculation and reproduced treasure pools. Only the axe needs
new original/cropped art; previous artwork and tester history are preserved.

Patch **1.0.2.0**, released on 2026-12-03, added the next stable reference.
It adds scoped carried-menu locks and character-specific saved positions,
a saved 70–220-turn rain cooldown, fuller tree-shadow sampling, and cursor,
raft and plant-search fixes. [Provenance](docs/PROVENANCE.md#version-1020-update)
records all 284 code fingerprints, 16 changed entries, and all 35 runtime
language files. The seven changed UI files add only the lock tooltip.
Items, recipes, loot, entity artwork and historical tester data are unchanged;
no File imports are required.

Patch **1.0.2.5**, released on 2026-12-08, added the next stable reference.
It adds a whole-stack drop shortcut, footprint-limited batch burning and a
Lantern offer from Gurb-Gurb, and bounds Crawl to Safety to 128 attempts.
The drop defaults work, but reliable persisted UI rebinding is not established.
[Provenance](docs/PROVENANCE.md#version-1025-update) records all 284 code
fingerprints, 17 changed entries and 35 runtime language files; only seven
UI files add three keys each. Existing stats, recipes, pools, artwork,
menu/weather save compatibility and tester history are preserved.

Patch **1.0.2.6**, released on 2026-12-09, followed 1.0.2.5.
It fixes carried-weight accounting for batch burning and Clay's Magus Hood's
weightless pocket, and prevents an empty temporary stash from closing another
inventory. The hood's base weight stays 0.6 kg. [Provenance](docs/PROVENANCE.md#version-1026-update)
records the new binary fingerprint and nine changed code entries; all 35
runtime language files, item stats, recipes, loot and artwork are unchanged.
The merchant and reader-prose corrections remain intact.

Patch **1.0.2.7** was released on 2026-12-10.
It fixes searching and bramble harvesting beneath interactables, connects
keyboard and controller Drop Item rebinding, and changes both Turnip shapes'
five-stage harvests to 0, 0, 1, 1 and 2. Shared plant bonus-insect rolls now
require a nonempty base harvest. [Provenance](docs/PROVENANCE.md#version-1027-update)
records six changed code entries and the new binary fingerprint; all 35
language files, entity definitions, numeric item profiles, recipes, treasure
tables, merchant rules and artwork remain unchanged. The earlier Drop
rebinding limitation no longer applies.

Patch **1.0.2.8** has an unconfirmed release date,
because no Steam announcement naming it has been identified.
Both Turnip shapes now yield 0, 1, 1, 2 and 2 through their five stages;
ordinary harvesting excludes the first stage, with special tile-state
overrides preserved. Turkish is available but has UI and creature-title
coverage gaps; missing shared lookups return `unknown`. One English Clay
dialogue line changes pronouns. [Provenance](docs/PROVENANCE.md#version-1028-update)
records seven changed code entries, the binary and English Bestiary
fingerprints, and five Turkish files. No entities, recipes or art were added.
The community's Strider page and screenshot remain untouched; the publisher
continues to skip that human-edited page until a separately verified source
reconciliation is appropriate.

Patch **1.0.5.0**, released on 21 December 2026, adds the preceding content update.
It adds eleven items, cairn map markers, an Ancient Brewery with eight recipes,
Dark Vision, bat-eye loot and an Ihar shield offer. Controller inventories and
interior recovery change; Flask of Fire's effective weight becomes 0.35.
Turkish Bestiary coverage is complete, with three UI keys still missing.
[Provenance](docs/PROVENANCE.md#version-1050-update) records the source comparison,
nearest-even price calculation and original-file-preserving artwork additions.

Patch **1.0.5.1**, released on 22 December 2026, is the stable/default reference.
Lamp Oil and Lantern now each cost 5 silver. New oil bottles hold 220 units,
with unchanged full weight and transfer size, and controller inventory snapping
is an optional saved preference, off by default.
[Provenance](docs/PROVENANCE.md#version-1051-update) records all nine changed
code entries, eight changed interface files and the two changed treasure pools.

The reference now contains **107 numeric facts and 385 structured entries**:
37 quest/journal notes, 90 merchant offers, 111 station-specific recipe
variants, 96 conditional loot entries, and 51 original algorithm/skill
summaries. The encyclopedia presentation generates 579 main-namespace pages:
391 stable individual item, being, nature, skill, and damage-type pages,
56 item-family
pages, plus workstation articles, topic guides/indexes, the version pages and
compatibility redirects. Another 125 ordinary MediaWiki category pages support hierarchical
browsing; the retired Miscellaneous items category redirects to Items.

Supplemental source-scoped profiles preserve **3,259 scalar values**
in 648 profiles across 356 entities: 294 items, 46 beings, and 16 nature records.
Their 55 shared property definitions distinguish literal initializer values,
computed attack-pattern totals, and unresolved runtime effects. Flax and Linen
have localized names but no reviewed initializer profile; no stats are invented
for them. Equipment AP costs are documented separately from attack/use costs,
and 55 range profiles record each weapon's literal reach in tiles.

The 154 curated grids preserve 46 base health shapes and 108 attack patterns,
including holes, orientation, armor layers, and occupied zero-to-one cells.
Native `{{Health grid|...}}` and `{{Attack grid|...}}` templates render accessible
tables with coordinate/value hover titles. They reference three separately approved shield
sprites for armored health cells; image bytes remain outside Git. Health cells
represent one HP with separate armor; summed attack ranges are not maximum
actual damage. Damage pages explain initial-hit versus spreading status
effects and link to their weapons, attacks, skills, and remedies.
Explicit projectile evidence adds poison-ammunition and thrown-flask links,
including the flasks' armor-bypass exceptions. Ammunition bonus ranges are
decoded per attack cell, not shown as misleading fractional damage.

`{{Coins|1234}}` displays 1 gold, 2 silver and 34 copper.
`{{Creature|Sceetler}}` displays its reviewed portrait and linked name; Bestiary
and existing authored creature/faction lists use it without changing native
category navigation or copying creature statistics. `{{Item|Iron Hand Axe}}`
is used throughout existing item lists; Recipe row and Ware row compose item
and coin displays without moving facts from their canonical owners. Coin
icons are centered with their denomination text and wrap between denominations.
These seven ordinary templates reuse Scribunto Lua and the same reviewed
image-sizing policy as other artwork. See [author syntax and limits](docs/TEMPLATES.md) and the
[separate runtime deployment prerequisite](docs/DEPLOYMENT.md). Publication
fails closed before page edits if the target wiki lacks working Scribunto.

The metadata-only artwork register covers 435 reviewed selections for items,
beings, skills, nature, workstation variants, and ground and area guides.
Three supplementary NPC-location exteriors and ten overworld sprites
preserve the existing portraits. 355 records now embed transparent-margin crops
under `(cropped)` File titles; the original Files are kept. All File titles
use readable [page-title names](docs/IMAGES.md#file-titles)
([details](docs/IMAGES.md#transparent-margin-crops)).
Three shared health shields show
bronze for 1 armor layer, silver for 2, and gold for 3 at a compact 32px size.
Three item images (Unarmed, Flax and Linen) are deliberately
omitted rather than replaced with placeholders or guessed frames. Willow, Cypress,
Trollgnarl, and Elderwort Shrub now use distinct reviewed mature compositions
assembled from native parts and the verified tree rules. That earlier replacement
preserved the other 322 selections. All 326 prior records remain unchanged when
the three NPC exteriors are added. Older tree
File pages and bytes remain live history, not overwritten artwork. Other nature
pictures retain their explicit ground-tile or branch qualifications. Image bytes
stay in separately approved server storage. The 0.8.9.9 items and beings and
the world-only finished raft gained reviewed artwork on 2026-10-13
([details](docs/IMAGES.md#version-0899-additions-and-the-finished-raft)), and
the 0.9.1.0 flint icons on 2026-10-21 ([details](docs/IMAGES.md#version-0910-flint-icons)).

Viend's Healing section explains his automatic wound healing, target priority,
range, AP cost and idle-turn frequency, with the game's shared health-plus
indicator. It distinguishes wounds from burns and status effects, without
duplicating natural-healing rules or exposing internal evidence in the article.

Separate Satiation, Stamina, Focus, Temperature, Wellbeing, Foods, and Resting
guides explain the survival meters, threshold effects, recovery, weather
exposure, and combat-healing distinction. They reuse approved item pictures in
context, not invented stat icons. Meter-specific rates stay on meter pages,
combined effects on Wellbeing, bed recovery and natural healing on Resting,
and ten reviewed consumption effects on their item owners. Magic weapons,
new equipment, Storage Chest, Magus' Shard, Head of The Terror and Summoning Stone
describe their effects the same way.

Gameplay pages use compact tables and ordinary names. Source records, confidence
and citations stay in repository data and the local `wiki_render.audit_report()`,
not public articles. Genuinely unconfirmed claims use `{{Unverified}}`; missing
values say **Unknown**. Retired research titles remain safe managed redirects
so sync replaces their old contents without deleting history. See the
[retirement checklist](docs/PUBLISHING.md#retired-research-pages).
Each detail has **one editable wiki owner**:
recipes on output items, offers on merchants, quest prose in the journal, and
workstation behavior on its own page. Identical recipes across stations share
one row; 97 variants form 78 condition-preserving recipe groups.
Workstations show the complete applicable recipe rows by selective transclusion
from their output-item owners; editing ingredients or AP there updates every
station view. A separately evidenced Finish Raft action adds an in-place
construction recipe at the eighth workstation, Raft Base; it changes the
placed raft rather than producing an inventory item. Its inputs, result and AP
are owned by Finish Raft, not copied into Raft Base or duplicated in its stats.
Item acquisition sections likewise select seller availability
from merchant-owned rows without copying stock or conditions.

Reviewed merchant profiles distinguish dialogue access from stock availability.
Currency and trading owns the concise stock/funds rule and its named stock
view. The Merchants category displays it; the merchant index and individual
NPCs link there instead of repeating it in every shop or item seller view.
Story-sensitive availability stays in collapsed merchant-owned notes.
Viend is present before the explosion but starts trading only after the later
supplies announcement. His comparison index links to the differing original
offers rather than copying another stock or price table.

Ranger Bhato, Gurb-Gurb and Ihar have location/access sections with their reviewed
hut, hollow and shipwreck exteriors. Bhato's directions link to Captain Eir;
Gurb-Gurb's one-time smoke cue and Ihar's conditional shoreline placement retain
their source qualifications. These are supplementary native sprites, not
screenshots or replacements for dialogue portraits. Wilda, the Survivors and
Grand Mother have text-only location sections that link to the Survivors' camp
guide. That guide shows one world's camp, drawn from the game's tiles and
sprites with the surroundings and trees removed.

Nine characters have original Information, Advice, trade-tip and quest-briefing
summaries, with the actual menu labels kept distinct. Linked mechanics and journal
objectives explain the practical consequences; story-sensitive guidance is
collapsed. Eir owns Fort Solid's turn-end curfew hours, escort behavior and separate
undercroft/fort permissions. Soldier, Clay, Viend and the NPC index link to
that owner. Dialogue quotations and raw game code remain outside the publication.

The **World generation** guide separates
the initial biome/landmark-zone map from terrain generated on entry. It documents
Fort Solid's edge columns, Scaal's reflected lair zone, the Library's distance
constraints and guaranteed fen biomes. Bhato's Common Bog can be north or south
of the fort. Gurb-Gurb, Ihar and the 0.8.9.9 Survivors' camp have entry-triggered
placement checks, including revisits and save loads; Ihar's failed shoreline
searches can retry, and the camp is built in the first Savage Mirk entered. The active
generators do not use the internal seed draw or the unused reseeding helpers,
so the guide does not imply a reusable world seed. The main page and mechanics,
NPC and merchant indexes link to the guide; its finding-NPCs section leads to
the character-owned search instructions and exterior images. **World seed logic**
redirects to the new title. Supplemental citations retain the original research records unchanged.

Twenty-seven source pages own 131 additional acquisition rows, covering starting
equipment, separate dead-camp containers, environmental searches, plant/tree
harvesting, insects, story rewards, Survivor corpses and mapmaking. All 27 historical world-loot
records move to named owners without changing their evidence. Random treasure owns thirteen source-specific pools with 714 verified
eligibility memberships, not invented per-item probabilities. Shared interruption
and story gates remain visible in filtered item views. Pools show alphabetical
item/category lists beneath their budget rules, not repeated unknown quantity
and probability cells. Item readers get short named-source references after
their recipes, sellers and specific acquisition records. All 269 item pages have
documented methods or explicit notes: 266 cover acquisition, built-in equipment,
or construction actions; three explain the limits of the available evidence.

Sixty-one verified standard unit prices include prices covering all 88 offers. Each offered
item owns one `<onlyinclude>` price value, and
merchant tables transclude it rather than copying prices.
The new spider items have documented values but no documented merchant offers.
The Currency and trading guide likewise transcludes coin-owned denomination,
weight, and stack tables. The bundled ParserFunctions extension selects named recipe and seller views;
no new namespace, recipe subpage, synchronization service, or hidden data store
is required. Unparameterized item and coin inclusions retain their original
price-only and coin-summary contracts. Live edits to the owner propagate to
readers of that information.
Exact decimal price formatting uses gold, silver, and copper with the fewest
whole coins, preserving the item-owned selective blocks. Initializer values
remain explicitly distinct from shop prices and finalized recipe weights.
Semantic units show chances and insulation/waterproofing as percentages,
verified weight as kg/g, and action/equip costs as linked AP.

The additive research format supports original quest/journal paraphrases,
merchant offers, station-specific recipes, loot-selection observations, and
weather, progression, skill, and world-generation summaries. Each narrow claim carries
evidence and confidence. New topic pages appear only when backed by reviewed
entries or facts; schema support is not a claim that a subsystem is fully documented.
Reviewed death-handler cases document base creature loot, and lit campfire/
field-kit menus are traced. Some procedural quantities, final item-specific
treasure probabilities and some merchant locations
remain explicitly limited or unverified. Eligibility is exhaustive for the thirteen
documented pools, not a measurement of each item's final drop rate.

## Contents

| Location | Purpose |
| --- | --- |
| `content/pages` | Reader guides, introductions, navigation, and compatibility redirects |
| `content/facts/game.json` | Vetted names, numeric facts, structured research, and provenance, not raw research |
| `content/facts/catalog.json` | Page titles, classifications, prose overrides, and editorial crosslinks |
| `content/facts/entity_details.json` | Bounded typed profiles with shared original property explanations |
| `content/facts/illustrations.json` | Individually reviewed, server-only image references and rights metadata |
| `content/facts/acquisition.json` | Reviewed source rows, exact eligibility pools, conditional context, and scoped item notes |
| `tools/build_wiki.py` | Deterministic MediaWiki XML for seeding a new wiki |
| `tools/sync_wiki.py` | Publishes changed pages through the MediaWiki API; skips person-edited pages unless explicitly adopted |
| `tools/wiki_views.py` | Named selective-view contracts and explicit dependencies |
| `tools/wiki_beings.py` | Combat summary, behavior and attack sections for creature and character pages |
| `tools/wiki_items.py` | Item articles: summary box, attack patterns with damage type, and stat prose |
| `tools/wiki_acquisition.py` | Bounded source, probability, membership, and ownership validation |
| `tools/check_publication.py` | Exact-file, size, text, secret-pattern checks and a complete staged rebuild |
| `tools/smoke_deploy.py` | Disposable Docker install, publication, and reader/editor checks |
| `deploy` | Digest-pinned MediaWiki image, nonsecret runtime template, development Compose |
| `tests` | Publication, facts, escaping, deterministic export, sync, and runtime-policy tests |
| `.github/skills/game-update` | Agent skill for documenting a new game version, from patch report to live check |

## Work locally

The content tools require Python 3.11+ and Git, with no third-party Python
packages. From PowerShell:

```powershell
python -m unittest discover -s tests -v
python tools\build_wiki.py --fresh --output .local\seed.xml
git add -- .gitignore .gitattributes .dockerignore README.md CONTRIBUTING.md docs content tools tests deploy .github
python tools\check_publication.py
```

If `python` is the Windows Store alias and Ubuntu WSL is already installed, use
`wsl --distribution Ubuntu --exec python3` instead of `python`. For the builder,
use `--output seed.xml` from that runtime; the default deny rule also ignores that
output. No package installation is necessary. Python commands work on other
platforms with their usual path separators.

The builder requires an explicit fresh/additive mode, refuses to overwrite an
output file, and never connects to a wiki. **Do not import a fresh seed into an
existing community wiki.** Follow [the import procedure](docs/IMPORTING.md).
Existing wikis are updated by [publishing](docs/PUBLISHING.md) instead.

Entity pages use ordinary names; only collisions are qualified, such as
**Turnip (item)** and **Turnip (nature)**. NPCs are indexed separately from
creatures, without assuming either grouping guarantees peacefulness or
hostility. Skill-specific facts and summaries live on individual skill pages.
Initial research records are unchanged.

Section anchors are readable: a kind prefix plus the canonical title, such as
`Bestiary#creature-Sceetler`, `Magus Clay#offer-Iron_Hand_Axe` or
`Sceetler#loot-Plant_Fiber`. Anchors on an entity's own page omit the entity
(`Giant Slug#base-armor`, `Sceetler#health-grid`, `Iron Hand Axe#price`).
Repeated names get `-2`, `-3`. No identifier-based or retired anchors are kept;
the builder rejects repeated anchors and links to missing ones.

Items can also be browsed by 14 actual equipment slots, weapon families,
consumable subcategories and crafting-material families. Categories form a
validated parent graph and preserve overlapping roles: food can be a recipe
ingredient, an axe a chopping tool, and a torch either-hand equipment. Arrows
remain ammunition despite their off-hand slot, and built-in Unarmed is not
carried equipment. The five localized skill groups have explanatory category
pages linked from Skills and every individual skill. Category names and
introductions add navigation, not duplicate numerical facts or an invented
skill tree.

The Clothes section in Items and its category expose Headwear, Shirts,
Outerwear, Cloaks, Gloves, Pants, Socks and Footwear, derived from those same
reviewed slots without moving an item's primary group. Recipe-ingredient
acquisition browsing joins the 55 actual inputs to existing source owners:
13 creature-drop ingredients, 37 gatherables, one purchased ingredient
(Iron Arrow), four crafted ingredients, and Flint's additional starting grant.
These method groups can overlap. Random eligibility alone does not qualify a
creature drop, gatherable or purchase; material-family browsing remains intact.

## Operate a wiki

[Deployment instructions](docs/DEPLOYMENT.md) describe the reusable image and
secret-file interface. The default policy is public reading, open registration,
logged-in editing, no anonymous edits, and bounded native image uploads for
confirmed or autoconfirmed editors. Required QuestyCaptcha
questions and shared-cache rate limits provide a baseline against signup spam;
they are not a substitute for moderation. Email and email-based resets are
disabled.

Optional [illustration references](docs/IMAGES.md) keep all image bytes outside
Git. The developer approves game artwork and screenshots on the wiki; curated
register pictures are imported by an operator, and pending references never
embed artwork. Contributors use `Special:Upload` for
appropriately attributed PNG, JPEG or WebP images, limited to 10 MiB, 12 megapixels
and 8,192 pixels per side. See [eligibility, limits and rollout](docs/DEPLOYMENT.md#native-image-uploads).
The [site logo and PNG favicon](docs/DEPLOYMENT.md#site-logo-and-favicon) likewise
use separately approved server-only images and optional runtime settings,
not assets bundled in Git or the application image.

The runtime also supplies native canonical links and an operator-refreshed
MediaWiki sitemap, with safe descriptions and social previews from live article
leads. URLs follow runtime configuration. Search results and link previews show
each page's own reviewed lead figure (via bundled PageImages), falling back to
the separately approved site icon. See the [metadata rollout and refresh
contract](docs/DEPLOYMENT.md#canonical-urls-descriptions-and-social-sharing);
content publication alone does not deploy these features.

The hostname is supplied at runtime. This repository does not configure DNS,
certificates, a reverse proxy, a homeserver, or any existing credentials.
Development Compose binds only to loopback and is **not** a production stack.

Merging to `main` publishes: after the checks pass, CI runs
[the API sync](docs/PUBLISHING.md), which creates and updates only the pages
that changed and skips any page a person edited on the wiki unless a maintainer
explicitly adopts it. It needs a bot password stored as a GitHub secret; there
is no edit freeze or manual approval.
The disposable smoke harness uses synthetic accounts/images only.

## Publication and rights

Read [CONTRIBUTING.md](CONTRIBUTING.md), the
[provenance format](docs/PROVENANCE.md), and the
[publication checklist](docs/PUBLICATION.md) before adding anything.

The root ignore file denies everything except individually named authored files.
**Ignore rules do not protect tracked files or files added with `git add --force`.**
Run the staged-blob checker and inspect the staged diff before every commit.

This is an unofficial reference. Game material and names remain subject to their
owners' rights. No blanket license to game content is granted, and no
repository-wide redistribution license is asserted. Public visibility is not a
claim of ownership or permission to redistribute third-party material.
