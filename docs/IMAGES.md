# Server-only illustrations and rights review

Image bytes never belong in this repository, its Git history, CI artifacts,
issues, or pull requests. MediaWiki may serve separately approved pictures from
its persistent `/var/www/html/images` storage. Curated imports and contributor
uploads are not exceptions to the repository's asset exclusions.

On 2026-09-25, the wiki operator reported permission to display game artwork
on the public wiki. On 2026-10-14 the operator confirmed that the developer
created all of the game's artwork and approves game artwork and screenshots
on the wiki without further per-image permission. This does **not** put assets
in Git or grant a redistribution license. Curated register imports still use
the operator workflow below so their identity, attribution and bytes are checked.

## Contributor uploads

Eligible contributors use native `Special:Upload` for relevant, attributed
PNG, JPEG and WebP screenshots, game artwork and diagrams. See
[eligibility, limits and deployment](DEPLOYMENT.md#native-image-uploads).
In each File description, state what the image shows, who took or made the
image, the underlying artwork's creator and the relevant game version. No
separate permission request is needed for game artwork or screenshots. Do not
claim a blanket free license for game material, and keep personal information
off the public File page.

Choose a descriptive title (for example, `Jumper mechanics (rank 10 comparison).png`)
and add it through normal `[[File:...]]` markup. Native upload history retains
earlier versions; eligible contributors may replace a file only when they are
its latest uploader. Administrators handle other replacements and moderation.
Community uploads do not automatically join `illustrations.json`, authorize
repository asset publication, or change the separately reviewed curated register.

## Metadata only

Optional `illustrations` records associate an item, being, nature record, or
skill with a local title that follows the [File title convention](#file-titles),
such as `File:Wooden Buckler icon.png`. The encyclopedia
stores new records in the exact allowlisted `content/facts/illustrations.json`
with root `{"schema_version": 1, "illustrations": [...]}` and a 560 KiB cap.
Non-item workstation illustrations use `station` instead of `entity`, with an
optional reviewed `variant` ID. The target must exist in the station registry;
item workstations reuse their entity images. Legacy `game.json` illustration
support remains compatible; duplicate IDs or
File titles across both inputs are rejected. There are no URLs, domain
names, local source paths, image bytes, download instructions, or automatic
uploads in these records.

Every record contains `id`, `file_title`, `caption`, `creator`,
`sha256`, `rights_status`, `rights_basis`, `rights_note`, `confidence`, and
`evidence`, plus exactly one target: `entity`, `station`, `health_armor`, or
`guide`. A `guide` target names a mechanics guide (a ground or area page, or
Terrain); the record can only be placed on that page. A guide record may have
`role: "tile"`, at most one per guide: that tile sprite becomes the page's lead
image and the `{{Tile}}` icon for the page. Ground tiles are frames of the
0.9.0.0 tilesets, and area images are the game's own explored-area maps that
it saves as `Maps/x_y.png`, except the edited
[Survivors' camp scene](#survivors-camp-scene). All were uploaded as File pages crediting game
artwork by Edym Pixels; the bytes stay off Git like every other image.
Only station targets may have `variant`. A being-targeted record may additionally
have `role: "location"`: one supplementary exterior per NPC with a reviewed
location section, or `role: "sprite"`: one supplementary overworld sprite per
being that also has an approved primary portrait, or `role: "ability"`: one
supplementary effect image per being with a reviewed ability section. A
skill-targeted record may have `role: "mechanics"`: any number of figures shown,
in register order, after the skill's own Effects steps. Other roles, other targets,
duplicate roles per being and missing location owners are rejected. Records
without a role retain their primary image behavior; portraits, icons and existing
contextual guide lookups never select a location or sprite image, regardless of
record ordering.
Evidence uses the existing source/section/key format; the SHA-256
identifies the exact separately reviewed **image** bytes, not the original game
container. Captions and rights notes are original writing.

Mechanics guides may reuse an existing approved entity image through
`image_entity` and an original `image_caption` in the guide record. This creates
no duplicate illustration record, image bytes, or import. The caption must
describe the pictured item in context, not relabel item artwork as a stat glyph.
Missing, pending, and unknown image associations are rejected explicitly.

The current reviewed batch attributes game artwork to **Edym Pixels** and
records operator-reported permission for public-wiki display, confirmed on
2026-09-25. Its notes explicitly exclude asset redistribution through this
repository. Actual image hashes and source-to-frame associations must be
reviewed individually; attribution strings are not a substitute for review.

The original metadata batch contains 323 selections: 243 items, 36 beings,
25 skills, 16 nature records, and early/later alchemy plus armor workstations.
Unarmed's internal pixel placeholder is not
used as artwork. Flax and Linen lack verified initializer image associations.
Finish Raft requests an out-of-range sprite frame; no wraparound or replacement
frame is guessed. These four item pages therefore had no image reference until
Finish Raft received its world sprite (see below).

Some nature records use their associated ground tile, explicitly captioned as
not a complete mature specimen; Rift Vine uses a branch detail. Do not relabel
these crops as full procedurally assembled plants. The metadata only identifies
the reviewed selection; source files and images remain outside Git.

Three shared shield records originally brought the total to 326. They use `health_armor`, an integer restricted to 1,
2, or 3, not a fabricated entity. Each level has exactly one reserved File title:

| Armor layers | Shield | File title | Sprite frame | PNG bytes |
| --- | --- | --- | --- | --- |
| 1 | Bronze | `File:Armor shield (bronze).png` | 11 | 188 |
| 2 | Silver | `File:Armor shield (silver).png` | 12 | 213 |
| 3 | Gold | `File:Armor shield (gold).png` | 13 | 230 |

The reviewed `spr_ui_16x16` frames are native 16x16 RGBA overlays, privately
scaled to 64x64 PNG using integer nearest-neighbor scaling. The health-cell
renderer displays the original File at 32px over the existing red base and preserves
the cell dimensions. HP and armor remain in the cell's title and ARIA label
and the image's alt text; there is no additional visible armor-count chip.
The Health and armor guide owns the three-shield legend.
The frame association is cited through `hpcell_draw` in Source provenance.
Actual PNG hashes, rights, and exact evidence keys are in each metadata record.
No additional health art or other frames are included in this approval.

## Viend's healing indicator

The 2026-10-02 selection adds `File:Viend ability (healing popup).png` as an ability illustration
on Viend's page. It is the shared healing popup from
`spr_ui_16x16_fullycenter`, frame 10, called by `being_heal` when Viend restores
a wound. It is not a unique spell portrait or a replacement for his existing
dialogue and overworld images.

The 16 x 16 native frame has no removable transparent margin. Its reviewed
64 x 64 PNG is a 4x nearest-neighbor enlargement, 292 bytes, SHA-256
`26b01e30c749985620208d1e2db64e9b11df2046711c46b4de545d84700169ff`.
The section displays it at 64px using the existing original-file pixel-art
renderer and excludes it from PageImages. The artwork is attributed to
Edym Pixels under the operator-reported public-wiki permission; the operator
expressly authorized this one-image import. PNG bytes and the attribution
sidecar stay outside Git and use the normal operator-only import below.
The one-file batch was imported on 2026-10-02 after a dry run and paired
database/image backup. Anonymous reads confirmed the attribution, dimensions
and exact image hash; a second paired backup preserves the imported state.
The active register is now 338; all 337 previous records are unchanged.
Synthetic smoke fixtures include the new title automatically.

## Jumper jump-cost strips

The 2026-10-14 selection adds two `role: "mechanics"` figures to the Jumper
page: in-game screenshots by DavidLokison, shared with the community on
2026-10-02 (game 0.8.1.5), showing the cursor's AP cost at ranks 0 to 10.
`File:Jumper mechanics (adjacent jump costs).png` (1200 x 200, 6,913 bytes) covers
a jump to an adjacent tile; `File:Jumper mechanics (two-tile jump costs).png` (930 x 80, 3,041 bytes)
covers a jump two tiles away. Both are native-scale screenshots with
`source_scale: 1`. The Effects section gives the cost calculation reviewed in
the 0.9.0.0 `data.win` as a per-rank table with modifier notes; the table
reproduces all 22 screenshot values, and a worked example introduces the
strips. The contributor is credited on the File pages, not in the article.
Upload both exact files before publishing; hashes are in their records.
The active register is now 366.

## Version 0.8.9.9 additions and the finished raft

The 2026-10-13 selection adds 24 primary illustrations: the 17 items added in
0.8.9.9 (258-262 and 264-275), the six beings 36-41 (Grand Mother, the four
bats including the Terror, and Magus Clay's boss entry), and Finish Raft.
Items use the frame named by `itemDB[N].sprite/pic`; beings use frame 0 of
`beingDB[N].sprite`. Magus Clay's boss entry uses plain `spr_clay`, so its
full canvas is byte-identical to `File:Magus Clay sprite.png`; it still gets
its own File title so the boss page has an independent record.

Finish Raft has no inventory icon: its `itemDB` picture is an out-of-range
frame of `spr_ui_items64x48`. The finished raft only exists in the world as an
`obj_station` with `index=171`, drawn from `spr_placed_16x16_wider` frame 1
(frame 0 is the placed Raft Base; frame 2 is shown while steering). The
association is cited from the crafting completion in `UI` Draw 64 and
`player_raft_ensure`. Its caption says that it is the world appearance.
Because it is not an `{{Item}}`, the Items list shows the same sprite as a
32px icon beside its plain link.

Each full padded canvas was enlarged by `min(8, floor(256 / longest native
side))` with nearest-neighbor scaling, fully transparent pixels normalized
to zero, and cropped by the transparent-margin rule above. 23 records use a
`cropped` title; Item-261 has no transparent margin and uses its original.
Every file was decoded independently and checked against its native frame.

The pixels were exported from the installed `next_version_tester` build after
a 2026-10-13 data.win-only hotfix (SHA-256 prefix `55fbc0b8`), not from the
fingerprinted 0.8.9.9 file. The two databank initializers that choose these
sprites decompile byte-identically to 0.8.9.9, so evidence still cites
`game-data-0899`; texture bytes could not be compared with the original file.
Confidence is therefore `inferred`. The 47 PNGs (24 originals, 23 crops) were
imported with the standard attribution sidecars. The active register is 362
with 318 crops; all 338 previous records are unchanged.

Grand Mother and Magus Clay's boss entry also have dialogue portraits:
`gml_Object_UI_Draw_64` selects `spr_ui_portraits` frame 9 for being 36 and
frame 10 for being 41 (the NPC Clay uses frame 1). Frame 10 is Clay's hooded
portrait with glowing eyes; 144 of its 4,480 native pixels differ from frame 1.
Both were added on 2026-10-13 as primary images, matching the other NPCs:
`File:Grand Mother portrait.png` (SHA-256 `3599433a...`) and
`File:Magus Clay (boss) portrait.png` (`7e0a5fb4...`), each a fully opaque 56 x 80
frame at 3x (168 x 240) with no crop. The two earlier sprite records became
`role: sprite` overworld images, now `File:Grand Mother sprite.png` and
`File:Magus Clay (boss) sprite.png` (plus crops). The register is now 364.

Re-exporting frames 0-8 from the hotfixed build reproduced the eight live
portraits pixel for pixel, except Wilda's (frame 8), which differs in 7 native
pixels. The hotfix therefore can touch textures. Frames 9 and 10 have no
pre-hotfix comparison, and the live Wilda portrait was left unchanged.

## Version 0.9.1.0 flint icons

The 2026-10-21 selection adds the inventory icons of the two 0.9.1.0 items,
exported from the fingerprinted `game-data-0910` file. Each uses the frame
named by `itemDB[N].sprite/pic`: Flint (Large) is `spr_ui_items32x16` frame 24
(32 x 16) and Flint Dagger is `spr_ui_items16x32` frame 34 (16 x 32). Both full
canvases were enlarged 8x with nearest-neighbor scaling and cropped by the
transparent-margin rule; both pages embed the crop.

| Item | Original | Crop | Offset |
| --- | --- | --- | --- |
| Flint (Large) | `File:Flint (Large) icon.png`, 256 x 128, 3,774 bytes | `File:Flint (Large) icon (cropped).png`, 208 x 112, 3,349 bytes | 24, 8 |
| Flint Dagger | `File:Flint Dagger icon.png`, 128 x 256, 3,653 bytes | `File:Flint Dagger icon (cropped).png`, 96 x 208, 2,972 bytes | 16, 24 |

Both were decoded independently and reduce exactly to their native frames;
hashes are in the records. The four PNGs were imported with the standard
attribution sidecars. The active register is 399 with 320 crops.

## Version 0.9.5.0 shells and creatures

The 2026-11-05 selection adds four primary illustrations from the fingerprinted
`game-data-0950` build: Snail Shell Shard, Intact Snail Shell, Toadkin Shaman and
Giant Snail. Item frames are `spr_ui_items16x32` frame 35 and
`spr_ui_items32x32` frame 48, respectively, as named by their item records.
The appended placeholder frames 36 and 49 are not used. Creatures use frame 0
of `spr_toadkin_shaman` and `spr_snail`.

The privately exported frames are enlarged by integer nearest-neighbor scaling
(8x for the items and snail, 6x for the shaman), with transparent RGB normalized
to zero, then cropped to their alpha bounds. System.Drawing independently
decodes all eight PNGs and compares every pixel, scale, crop boundary and hash
against the native frames. The retained original and cropped hashes are in
the metadata register. Each File description credits Edym Pixels under the
2026-10-14 developer approval for public-wiki display, not redistribution in Git.
Import originals and crops with attribution sidecars before publication.

The Wood Buckler original and crop are renamed to
`File:Wooden Buckler icon.png` and `File:Wooden Buckler icon (cropped).png`,
without changing their image bytes or leaving File redirects, after the paired
SQL/images backup. The active register now contains 404 records and 324 crops.

## Version 0.9.6.5 spiders, food and revised item icons

Five new primary selections use only defined entities: Spider Meat and Grilled
Spider Meat use `spr_ui_items16x48` frames 29 and 30; Spider Silk uses
`spr_ui_items32x16` frame 25. Mirk Lurker and Deathlob use frame 0 of
`spr_spider_medium` and `spr_spider_boss`. The unused huge-spider sprite,
undefined equipment 280-283 and achievement artwork are not imported.

Four existing usable item frames changed without changing their definitions:
Branch (Elderwort), Shabby Leather Leg Armor, Steel Shield and Grilled Bat Meat.
Their replacement originals use the `0.9.6.5` qualifier; crops use
`0.9.6.5, cropped`. Earlier File titles and image bytes remain intact.
There are no File moves or overwrites in this batch.

All nine native frames are enlarged with integer nearest-neighbor scaling,
transparent RGB normalized to zero, and cropped to their alpha bounds.
Pillow and System.Drawing independently decode all eighteen originals and
crops and compare every pixel, scale, boundary and byte hash. The privately
reviewed batch includes attribution sidecars under the existing developer
approval for public-wiki display, not asset redistribution in Git.
Import only that isolated batch through the guarded operator workflow before
publication. The register contains 409 records and 329 crops; the other
400 records are unchanged.

## Version 0.9.9.7 tester icons

Thirteen newly defined tester items require inventory icons; none replace the
stable 409-record/329-crop register. Their 13 crop records are isolated in
`tester.json`, and the new canonical item pages are explicitly beta-only.
The exact `sprite/pic` selections are 32x48 frames 37-42, 32x32 frames 49-50,
16x64 frames 5-7 and 16x32 frames 36-37. These are the definition mappings,
not a selection based on filenames or the announcement's approximate count.

The 267 registered stable inventory-frame signatures were compared using
normalized RGBA pixels; no selected beta icon matches a registered stable icon.
Each native frame is integer-nearest-neighbor enlarged, transparent RGB
normalized to zero and cropped at alpha bounds. Pillow and System.Drawing
independently check all 26 originals/crops pixel-for-pixel, including scaling,
crop bounds and byte hashes; the contact sheet was visually inspected.
Existing developer permission and attribution wording are retained.

The isolated operator batch contains only those 26 PNGs and their 26 credit
sidecars. Original and cropped File titles follow the canonical new item
names. No File moves, stable replacements, binaries, raw textures or native
frames are imported. The actual guarded prebackup/dry/apply/served-byte and
WikiAdmin attribution checks plus postwrite paired backup must be accepted
before publishing the tester pages. Synthetic Docker fixtures cover these
additional crops without altering stable entity/image defaults.

## Version 1.0.0.0 artwork reuse

The release promotes the 13 approved tester crop records into the ordinary
register: **422 illustrations, including 342 alpha-bounded inventory crops**.
All 13 literal sprite/frame selections and native RGBA hashes were checked
against the release export and are identical to their reviewed 0.9.9.7 sources.
The corresponding 26 original/cropped File titles, bytes, scaling/crop metadata,
developer permission and attribution are reused exactly. Historical extraction
captions are provenance, not a current-beta restriction.

No new inventory-art import, File move, replacement, or logo change is needed.
Current release captions omit the tester channel label; the unchanged registry
records retain the exact extraction captions and source evidence.
Previously accepted import and backup evidence remains history; this release
does not claim a new host write or fresh operator snapshot. Game menu/flag
branding changes are documented in prose rather than unnecessarily importing
new art. `tester.json` retains its original approved records as a historical
snapshot while current pages use the stable register.

## Site branding

On 2026-09-28, the operator selected two supplied PNGs for the wiki logo and
browser favicon and explicitly authorized applying them to the live wiki.
They are attributed to Edym Pixels under the operator-reported public-wiki
display permission above, not licensed for redistribution through Git.

| Role | Original dimensions | PNG bytes | SHA-256 |
| --- | --- | --- | --- |
| Wiki logo / Vector 2022 icon | 256 x 256 | 16563 | `2d0fdbb12de9e09a83be6fd9742ddc40b838be1f8b2a7626b3930171f7112064` |
| Browser favicon | 184 x 184 | 5201 | `d365cdb569ecd682bbfcdbb60835d6ba10b98cf129f576b1554fa9e4ef7e9416` |

Preserve these exact originals. Privately derive a separate 128 x 128
nearest-neighbor logo for legacy skins, which otherwise crop a 256px `1x`
image. Stage the four distinct PNGs in a dedicated, backed-up read-only
branding mount with a public attribution text file, or import them with original
attribution sidecars. Verify their served bytes before configuring the runtime.
Attribution must identify the derivative's source fingerprint and resizing method.
The 184px PNG is supported directly as the favicon; do not relabel PNG bytes
as an ICO file. For the iOS home-screen icon (2026-10-14), privately crop 2px
from each edge of the favicon to an exact 180 x 180 PNG (SHA-256
`03e3c5eaf38ef15f90d9bdda88e4322ba4fa2ae8421dd35b4a06990be79b3f23`, 4743
bytes): every pixel is unchanged, with no resampling. It is already opaque.
Pixel art that is too small should be enlarged only by integer nearest-neighbor
scaling. Vector 2022 shows the original logo in its native 50px header
slot alongside the wiki title, not as a replacement wordmark.

These are site-interface assets, not entity illustrations, and do not change
the 337-entry artwork register or any gameplay page. No branding bytes,
thumbnails or encoded image fixtures belong in Git, the application image,
CI artifacts or pull requests. Runtime paths and rollout requirements are
documented in [Deployment](DEPLOYMENT.md#site-logo-and-favicon).

## Reviewed mature-tree replacements

The acquisition and wellbeing release replaces only the existing illustration
records for Willow, Cypress, Trollgnarl, and Elderwort Shrub. All other 322 active selections,
including the three shields, stay unchanged. The replacement captions identify
representative mature compositions assembled from native trunk, branch, and
leaf sprites using reviewed growth, attachment, origin, mirroring, and draw
rules. They are healthy wind-neutral representatives, not single whole-tree
sprites or a promise to replay one random in-game specimen.

| Preserved old File title | New File title | PNG dimensions | PNG bytes |
| --- | --- | --- | --- |
| `File:Nature-4.png` | `File:Willow sprite (mature).png` | 588 x 564 | 7512 |
| `File:Nature-7.png` | `File:Cypress sprite (mature).png` | 684 x 912 | 15112 |
| `File:Nature-17.png` | `File:Trollgnarl sprite (mature).png` | 340 x 540 | 4356 |
| `File:Nature-20.png` | `File:Elderwort Shrub sprite (mature).png` | 256 x 256 | 2441 |

The reviewed hashes and assembly evidence are in `illustrations.json`.
Elderwort is naturally a small flowering shrub, not a tall-trunk tree.
Import exactly the four new titles with their attribution sidecars through
the approved operator workflow. The four old File pages are not in the data
and were not moved by the [File title rename](#renaming-files). That replacement retained 326 active authored
selections while reaching 330 uploaded game images after the separate import.
Guide pictures reuse existing approved File titles and require no extra
uploads or duplicate metadata. This document is not deployment authorization.

## Reviewed NPC landmarks

The 2026-09-26 selection adds exactly three native exterior frames. All 326
previous metadata records, including the three NPC portraits, remain unchanged.
These additions bring the active register to 329 and, after the separate import,
the retained uploaded game-image total to 333 before site branding. The disposable
test's 337 synthetic fixtures include three branding images and its extra
thumbnail test image; that is not a production count.

| NPC / preserved portrait | New File title | Native dimensions | PNG bytes | Source frame |
| --- | --- | --- | --- | --- |
| Ranger Bhato / `File:Ranger Bhato portrait.png` | `File:Ranger Bhato exterior.png` | 48 x 48 | 2850 | `spr_built_48x32`, 0 |
| Gurb-Gurb / `File:Gurb-Gurb portrait.png` | `File:Gurb-Gurb exterior.png` | 80 x 128 | 4558 | `spr_building_80x80`, 0 |
| Ihar / `File:Ihar portrait.png` | `File:Ihar exterior.png` | 128 x 96 | 5379 | `spr_building_128x64`, 0 |

Exact native-image hashes, Edym Pixels attribution, original captions, evidence
and the operator-reported permission basis are in the three `role: "location"`
records. Gurb-Gurb's smoke is a separate runtime effect, not an overlay in the
PNG. Bhato's frame 0 is the hut, not the different frame 1 entrance.

The location sections now use the original-file integer-scaling policy below.
After the [transparent-margin crops](#transparent-margin-crops), Bhato's hut is
displayed at 192 x 168 (4x), Gurb-Gurb's hollow at 158 x 240 (2x), and Ihar's
shipwreck at 128 x 92 (1x). Approved bytes are never rewritten.
No compact icon consumer uses these exteriors. Import the three exact
titles with their attribution sidecars before the pages that embed them are
published; the sync lists every referenced File that is still missing, and an
existing File title alone is not display evidence. Do not overwrite existing
Files or upload smoke components, previews or unrelated artwork.

## Reviewed NPC overworld sprites

The 2026-10-01 selection adds exactly eight native overworld sprites for NPCs
that previously showed only a dialogue portrait. Soldier and Unwanted Guard
already use their overworld sprite as the primary image and are unchanged.
Dead Unwanted's `beingDB` entry uses `spr_blank`, so it has no overworld sprite.
All 329 previous records remain unchanged; the register is now 337, and after
the separate import the retained uploaded game-image total is 341 before site
branding (345 disposable synthetic fixtures).

Each sprite is the `beingDB[N].sprite` association from
`gml_Object_databank_Alarm_3`, frame 0, exported on its full padded canvas
(matching the existing Soldier and Unwanted Guard convention) and privately
enlarged with integer nearest-neighbor scaling. The figure follows the portrait
on the entity page, adds `notpageimage` and never becomes the page image or icon.

| NPC | New File title | Source sprite | Native | Scale | PNG bytes |
| --- | --- | --- | --- | --- | --- |
| Captain Eir | `File:Captain Eir sprite.png` | `spr_captain_eir` | 48 x 40 | 5x | 1869 |
| Magus Clay | `File:Magus Clay sprite.png` | `spr_clay` | 40 x 40 | 6x | 2481 |
| Ranger Bhato | `File:Ranger Bhato sprite.png` | `spr_ranger_t` | 48 x 40 | 5x | 1641 |
| Viend | `File:Viend sprite.png` | `spr_viend` | 40 x 40 | 6x | 2132 |
| Commander Tain | `File:Commander Tain sprite.png` | `spr_commander_tain` | 40 x 40 | 6x | 1583 |
| Gurb-Gurb | `File:Gurb-Gurb sprite.png` | `spr_gurb` | 32 x 32 | 7x | 2337 |
| Ihar | `File:Ihar sprite.png` | `spr_ihar` | 40 x 40 | 6x | 2273 |
| Wilda | `File:Wilda sprite.png` | `spr_wilda` | 48 x 40 | 5x | 1892 |

Exact hashes, Edym Pixels attribution, original captions and evidence are in
the eight `role: "sprite"` records. All eight were decoded and verified to
reduce exactly to their native frame. Import the eight exact titles with their
attribution sidecars before publishing pages that embed them; do not overwrite
the existing portraits. Pages now embed their `cropped` derivatives (below).

For `rights_status: pending`, creator/hash/rights fields may be null. A pending
entity or station record renders a neutral missing-picture notice, **not** an image or File link.
Its reserved title and rights/evidence details remain on Source provenance.
Do not manufacture empty records for every entity.
Shared shields are required when armored grids or a shield legend are built:
missing or pending shield metadata raises an explicit `DataError`, rather than
publishing broken images, guessing another level, or falling back to brown.
Zero-armor cells and holes never reference a shield; values above 3 are rejected.

For `rights_status: approved`, creator, hash, rights basis, review note and
reviewed `pixel_art` geometry are required.
An approved flag is a recorded human decision, not a legal conclusion made by
the software. The builder cannot verify permission or the live file's existence.
Publish approved metadata only after the corresponding operator import is ready.

## Survivors' camp scene

`File:Survivors' camp area.png` (256 x 280, 30209 bytes, shown at 1x) is the
Survivors' camp guide image. Unlike other area images it is not a game-saved
map: the operator's 0.9.1.0 save was drawn with MirkMap's realistic renderer
from the game's own tiles and sprites, then edited to show only the camp:

- Only tiles whose top-left corner is within 136 px (yard radius 104 + 32) of
  the camp centre are kept, as in `manager_area` Alarm 6; the rest is transparent.
- Two boulders outside the ring and every tree were removed. No tree is part of
  the camp's design; the 0.9.1.0 side-hut clearing removed none in this save.
- Wilda and the three Survivors were moved to separate open tiles in their
  home range. They wander in play.
- The two lit torches add `spr_fire_small` frame 0 at (x, y - 6), as
  `obj_station` Draw does.

The caption says it is one world's layout. The imageless Wilda, Survivor and
Grand Mother location sections link "Survivors' camp" to the guide through
optional `related_pages` (at most four reviewed guides, each named in the
paragraphs). Seller location notes that name a related guide link it, on the
NPC page and in item seller rows; other sellers link their Location and access
section. Neither the save nor the PNG is in Git.

## File titles

Every curated File is named `File:<page title> <role>[ (<qualifiers>)].png`,
with spaces as MediaWiki shows them. The page title is the canonical title of
the page the image belongs to, disambiguator included (`Turnip (item)`). Never
use source IDs such as `Item-27` or `being-7` in any letter case; the validator
rejects them in `file_title` and `cropped_from` (see `tests/test_identifiers.py`).

| Role | Used for | Example |
| --- | --- | --- |
| `icon` | item and skill icons | `File:Turnip (item) icon.png` |
| `portrait` | dialogue portraits | `File:Grand Mother portrait.png` |
| `sprite` | other being, world, workstation and assembled sprites | `File:Alchemy workstation sprite (later game).png` |
| `exterior` | NPC location exteriors | `File:Ihar exterior.png` |
| `ability` | ability effects | `File:Viend ability (healing popup).png` |
| `mechanics` | mechanics figures | `File:Jumper mechanics (adjacent jump costs).png` |
| `tile` | nature and guide tiles | `File:Soil tile (high).png` |
| `area` | explored-area maps | `File:Common Bog area.png` |
| `shield` | health-armor overlays | `File:Armor shield (bronze).png` |

Qualifiers separate variants of one role. A transparent-margin crop adds
`cropped` as the last qualifier, so its preserved original is the same title
without it (`File:Wooden Buckler icon (cropped).png` and `File:Wooden Buckler icon.png`;
`File:Willow sprite (mature, cropped).png` and `File:Willow sprite (mature).png`).
Titles are ASCII raster basenames (PNG, JPEG or WebP) of letters, digits,
spaces and `_.,'()-`, never URLs. MediaWiki resolves these relative File
references after a domain migration.

## Renaming Files

On 2026-10-14 every curated title moved to this convention: 397 active titles
and 318 crop sources, 715 moves. Sections above and below quote the new titles.
Change only `file_title` values; hashes, provenance and every other field stay
as they are. The planner proves that and prints the move list without
contacting any wiki:

```text
uv run --no-project python tools/plan_file_moves.py --base <ref live on the wiki> --output moves.txt
```

It matches records by `id`, rejects any other edit, duplicate or reused title
or source ID, and writes `File:Old.png|File:New.png` lines. The page sync never
moves or uploads Files; until the moves run it lists every new title as
missing and pages show red links. A reviewed live migration therefore runs
**before** the page sync, during an edit freeze:

Use the [bounded operator web-edit freeze](DEPLOYMENT.md#operator-web-edit-freeze),
not the snapshot `read-only` marker: the latter blocks CLI writes too.
Hold the shared lock and drain web writers as documented there.

1. Take and validate a fresh paired database and images backup. Confirm that no target title
   exists and every source title does.
2. Move each File page with its upload and history, suppressing redirects:
   `php maintenance/run.php moveBatch --noredirects -u <operator> -r "Readable File titles" moves.txt`
   (or API `action=move` with `noredirect` and `movetalk`, which needs the
   `movefile` and `suppressredirect` rights). Moves keep the bytes, so the
   recorded SHA-256 values stay valid.
3. Re-download a sample by its new title and compare hashes; a sync dry run
   must report no missing Files. Then sync pages and take a second backup.

No redirects or aliases are kept: links to old File titles break by design.
Uploads outside the data, such as the four pre-mature `File:Nature-4.png`,
`File:Nature-7.png`, `File:Nature-17.png` and `File:Nature-20.png` tiles, are
not moved; a reviewer decides whether to delete them.

## Version 1.0.1.8 Flint Axe

The new Flint Axe uses item 297's `spr_ui_items16x48` frame 31. The private
16 x 48 native canvas is enlarged **5x** (not 8x) with nearest-neighbor
scaling after fully transparent pixels are zeroed. Its alpha-bound crop
removes only transparent margins at uploaded offset 0,10:

| File | Dimensions | Bytes | SHA-256 |
| --- | --- | --- | --- |
| `File:Flint Axe icon.png` | 80 x 240 | 1,175 | `3d74da517d3e3c3c226520cacc50d1a481c2a2e0bcaf019467109cf2d788e920` |
| `File:Flint Axe icon (cropped).png` | 75 x 220 | 1,124 | `46d9a39e081cfa0309d8b5e3329deff6c81db87e59754e90e0c1d7b1942e185c` |

Pillow and System.Drawing independently verify every pixel, native-scale
correspondence, crop boundary and hash. Visual review confirms the selected
inventory axe. Both individually reviewed PNGs and their Summary/Credit
sidecars remain outside Git and retain the established Edym Pixels
public-wiki permission wording, not a repository redistribution license.
The active register becomes **423 illustrations and 343 crops**, preserving
all previous 422 records exactly. No flag, equipped animation or other
unnecessary game asset is imported.

The two-file operator import must follow the guarded workflow below,
including immediate paired pre/post snapshots, shared lock, web freeze,
dry-run review and exact served-byte/WikiAdmin/credit/history acceptance
before publication. Prepared metadata does not assert an import occurred.

## Version 1.0.5.0 items, brewery and Campfire

The eleven new inventory icons use their declared frames: 16x48 frames
32-34, 16x32 frames 38-44 and 16x16 frame 56. Ancient Brewery uses the placed
workstation's taller frame 17, not a nonexistent portable item icon.
Campfire's changed 32x32 inventory frame 5 receives new titles
`File:Campfire icon (1.0.5.0).png` and
`File:Campfire icon (1.0.5.0, cropped).png`; the earlier originals and their
history remain untouched. This is not an overwrite or File move.

All thirteen selections are enlarged by min(8, floor(256 / longest native
side)) using nearest-neighbor after fully transparent pixels are zeroed.
Alpha-bound crops snap to native pixel boundaries. Independent Pillow and
System.Drawing decoding checks every uploaded pixel against its native
source and crop, and a private contact sheet provides visual review.
Twenty-six individually named PNGs and Summary/Credit sidecars stay outside
Git. Only those exact manifest entries may be staged for guarded operator
import; private manifests and contact sheets are not upload candidates.

The active register becomes **435 illustrations and 355 crops**: twelve
additions plus the amended Campfire selection. The remaining 422 prior
records are preserved. Edym Pixels attribution and the established
public-wiki-display permission remain unchanged; no repository asset
redistribution license is inferred. Import and exact served-byte, credit,
uploader and history acceptance are prerequisites to content publication,
not claims established by prepared metadata.

## Transparent-margin crops

The 2026-10-02 crop pass removes empty transparent padding without rewriting
any approved bytes. Each derivative is uploaded under a **new** title with a
`cropped` qualifier (for example `File:Captain Eir sprite (cropped).png`), so
anyone finds the preserved original by deleting one word. Never overwrite or
delete the originals; rename them only as described in [Renaming Files](#renaming-files).

Method: every active PNG was downloaded and hash-checked against its record,
then cropped to its alpha > 0 bounding box snapped **outward** to multiples of
`source_scale`, so the result is still an exact integer nearest-neighbor
enlargement and the native grid is unchanged. Exact RGBA values are kept.
Of 337 records, 295 were cropped (243 items, 35 beings including the eight
overworld sprites, 12 nature records including the four mature trees, the
three location exteriors, and two workstations). Skipped: 39 images with no
trimmable native pixel (four fully opaque nature tiles, 25 skills, nine beings
and the later Alchemy workstation frame) and the three health-armor shields,
whose fixed 32 x 32 overlay geometry is part of the health grid. Uploaded
area fell by 34% (10.7 to 7.1 million pixels); bytes from 198 KB to 155 KB.

Each cropped record keeps the same `id`, captions, rights and evidence. It
gets the new `file_title`, `sha256` and `pixel_art`, plus `cropped_from`:
the preserved source title, its SHA-256 and `pixel_art`, and the `left`/`top`
offset in uploaded pixels. The validator requires offsets on the native grid,
the crop to fit inside and be strictly smaller than its source, the same scale,
a distinct hash, and a source title that is no longer active. Source provenance
names the source, hash and native offset. Smaller canvases may now display at
a larger whole-number scale within the same figure, icon and coin budgets.

Every derivative was decoded by two independent decoders (a pure-Python codec
and System.Drawing): each reduces exactly by its scale, contains every
non-transparent source pixel at the recorded offset, and drops only fully
transparent pixels. The operator's private import list (title, SHA-256,
bytes, source title and hash, offset) and the 295 PNGs are kept outside Git
alongside the other private staging. Import all 295 titles with the same
attribution sidecars as their sources before publishing pages that embed them.
The active register stays at 337; after import the retained uploaded
game-image total is 636 before site branding. Synthetic fixtures stay at 345.

## Crisp integer-scaled presentation

Every approved record carries `pixel_art: {width, height, source_scale}`:
the exact uploaded raster dimensions and its integer nearest-neighbor
enlargement from native pixels. Dimensions must be positive, bounded integers
divisible by the scale. This is metadata, not a new asset or permission grant.
All 329 PNGs current before the overworld sprites were hash-matched and decoded during review: reducing
each by its recorded scale and re-enlarging with nearest-neighbor reproduces
every RGBA pixel exactly. Existing export receipts supply most dimensions.
The 12 active 128px nature tiles have a unique 16px/8x inverse under their
recorded export algorithm; the three workstation frames were additionally
compared pixel-for-pixel with their native frames. Source scales vary from 1x
to 8x; never assume every previous upload was 4x.

The shared `pixel_image` renderer requests ordinary `File` embeds at the
uploaded width, **not** `thumb` or `frameless`. MediaWiki therefore serves the
original, not a resampled thumbnail or density-dependent `srcset`. A shipped
inline wrapper applies `image-rendering:pixelated` and CSS
`zoom:calc(display_scale / source_scale)`. The resulting width and height are
exact integer multiples of the native grid, even when an upload had previously
been enlarged 3x, 5x or 6x. Applying pixelated CSS to a blurred thumbnail would
not restore its lost detail and is deliberately avoided. Link previews likewise
share a nearest-neighbour whole-number enlargement of the lead figure, never a
smoothed thumbnail (see [DEPLOYMENT.md](DEPLOYMENT.md#canonical-urls-descriptions-and-social-sharing)).

Main illustrations choose the largest whole native-pixel scale within a
224 x 288 box, with a minimum of 1x. Captions stay at normal text size.
Table icons use a separate 32 x 32 budget; coins use 20 x 20 (rounding down to
a whole native scale, never below 1x). Shields retain their exact 32 x 32
display over the unchanged health cells, using the original 64px upload at
2x the native 16px grid. Large native sprites are not fractionally squeezed
just to fit an icon budget.

Figure containers are bounded by their parent's width and horizontally
scroll on exceptionally narrow layouts rather than interpolating, cropping
or distorting the art. Ordinary phone layouts fit these figures without
page overflow. This content-only policy ships through the existing namespace
0/14 publisher: it needs no unshipped Common.css, site JavaScript, new runtime
deployment or artwork reimport. File-page links and alt text remain intact.

## Private staging and attribution

After rights approval, prepare a small private directory outside Git containing
only the individually reviewed images for this batch. Exclude symlinks,
unexpected formats, oversized images, unnecessary embedded metadata, and any
unreviewed export. Compare each image's SHA-256 with its approved record.

The basename becomes the MediaWiki File title: `Wooden Buckler icon.png` becomes
`File:Wooden Buckler icon.png`. Follow the [File title convention](#file-titles),
check existing titles before import, and rename only through the
[reviewed move plan](#renaming-files).

Place an original attribution sidecar beside each image, for example
`Wooden Buckler icon.png.txt`. Its wikitext should identify the creator/rightsholder, describe
the actual permission or license basis, record the source and review scope,
and give the original caption and image fingerprint. Do not reproduce
localization prose, private correspondence, personal paths, or confidential
permission details. If sensitive permission evidence must be retained, keep it
in the operator's private records and publish only the appropriate attribution.

## Operator-only MediaWiki 1.43 workflow

The pinned MediaWiki CLI supports `importImages`, `--dry`, `--comment-ext`,
`--skip-dupes`, and `--extensions`. It publishes through the local file backend
rather than the web-upload form. This remains a separate operator-only workflow;
anonymous and unconfirmed accounts cannot use the web-upload form.

Thumbnail generation requires a renderer for both imported and web-uploaded images.
The runtime template explicitly enables ImageMagick at `/usr/bin/convert`, already
installed in the pinned MediaWiki image; PHP GD is not available there. Rebuild
and recreate the app from the reviewed template rather than editing live settings.

The following Linux commands are **instructions only**. They require explicit
operator authorization, reviewed rights, an existing image-volume mount, the
same app/database configuration, a valid operator account, and a verified
backup. They do not configure a server, proxy, or credentials.
First complete the [bounded operator window](DEPLOYMENT.md#operator-web-edit-freeze):
fresh validated paired backup, exclusive shared lock, owned web-only marker,
web-writer drain and web/CLI read-only probes. The mandatory snapshot marker
must remain absent during approved writes; if present, abort without clearing
it. `-e MW_READ_ONLY=` clears only the explicit environment reason, **not**
the independent backup marker. It is not a generic CLI bypass.

```sh
docker compose run --rm --no-deps -T -e MW_READ_ONLY= \
  --volume "$PRIVATE_APPROVED_IMAGE_DIR:/private-images:ro" \
  mirklurk php maintenance/run.php importImages /private-images \
  --extensions png,jpg,jpeg,webp --user WikiAdmin \
  --comment-ext txt --skip-dupes --dry
```

Review the complete preview and every description privately. The script can
fall back to a generic comment if an attribution sidecar is missing, so the
operator must verify that **every** image has its intended sidecar. A dry run is
not a substitute for validating formats, bytes, rights, or attribution.

Only after approving that exact batch, repeat the same command without `--dry`.
Never add `--overwrite`, `--search-recursively`, or `--source-wiki-url`.
Existing same-title files are skipped by default; `--skip-dupes` also detects
matching content under another title. Skips are not proof that the intended
File title now exists, so inspect them rather than ignoring them.

Check the command's exit status and its added/skipped/failed counts. Verify each
File page's title, attribution, served image and reviewed bytes; verify thumbnail
display and public read access under the configured upload policy. Preserve the
rights record privately as required. Update approved reference metadata and
merge affected live wiki pages through the normal review process.
Always remove only the owned web marker in the window's finally/exit handler,
verify restored public health/read-write state and obtain the post-write paired
snapshot after releasing the shared lock. On failure, report partial results
and restoration/backup blockers explicitly.

The image volume and database must be backed up and restored together. Do not
copy random exports directly into MediaWiki's hashed image directories.
The repository neither performs this procedure nor supplies any artwork.
CI imports only original synthetic PNGs generated inside its disposable test:
an RGB thumbnail fixture and distinct RGBA fixtures under the shield, contextual
guide, mature-tree, and legacy-tree File titles.
It reads and decodes resized thumbnails over anonymous HTTP, including 32x32
shield fixtures, then checks actual MediaWiki-parsed shield cells and the legend
alongside the native contributor-upload smoke. Those fixtures are not game artwork or evidence
of approved game-image hashes. No image fixture is stored in Git or CI artifacts.
This does not import game images or establish that any artwork is cleared for publication.
The same smoke checks guide images and links, mature-tree captions/references,
and byte-for-byte preservation of the four legacy tree fixtures after seeding.
Native-sized synthetic landmark fixtures also exercise the explicit 220px request,
both retained portraits and rendered exterior images, and anonymous PNG reads.
