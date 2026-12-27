# Portable MediaWiki deployment contract

This repository supplies an application image, not homeserver orchestration.
It does not manage DNS, certificates, reverse-proxy routes, existing credentials,
or live deployment. The operator owns those choices.

## Pinned images and persistent state

Build from the repository root using `deploy/Dockerfile`. It extends the
official Apache image, pinned by MediaWiki 1.43 LTS tag and digest in its `FROM`
line. That line is the single source of truth for the base; do not copy the
digest elsewhere. Never deploy a base whose PHP is older than 8.3.36, the fix
for the PHP2Shell pre-auth RCE (CVE-2026-109618, CVE-2026-109619). As
defense in depth the image also sets `session.upload_progress.enabled=0`;
MediaWiki does not use PHP session upload progress.

The development database and agreed production interface use:

`mariadb:11.4.13@sha256:70cc072b29b4a89ae07abb2d4da2c64678a7f2dfe092751bb51c87d67dc1338b`

A digest makes a build repeatable, not perpetually secure, so base security
updates are automated. Upstream ships PHP fixes as new 1.43 patch tags or as
same-tag digest rebuilds. Dependabot (`.github/dependabot.yml`) proposes either
daily. The `Auto-merge base image patches` workflow merges such a pull request
after the required checks pass, but only when its whole change is that one
`FROM mediawiki:1.43.N@sha256:…` line. MediaWiki minor and major upgrades are
ignored. They can need `update.php`, so they stay a deliberate manual release
with both tag and digest refreshed. GitHub starts no push checks for these
automatic merges, so the daily `Validate auto-merged main` workflow starts
`Validate and publish` when the tip of `main` has never had a run. The homeserver
waits for those checks. Merging never deploys; the homeserver owns
rollout. No game content is baked into the image.

Apache serves HTTP on container port 80. Production should expose only the app
through an operator-managed TLS proxy; do not publish the database port. The app
joins a proxy network and a private database network; MariaDB joins only the
database network.

Store MariaDB data, images, backups, and secret files outside the checkout.
Persist `/var/www/html/images` and provision it deliberately for Apache's
`www-data` user (UID/GID 33 in the pinned image);
never recursively change ownership of a shared parent directory.
Preserve existing contents and ACLs; never mount an empty directory over live images.
Development Compose provides a named images volume; production owns its existing
bind mount and coordinated database/files backup.

Future rights-approved server-only illustrations use [the private operator import
workflow](IMAGES.md). No artwork is supplied or cleared by this repository.
Contributors use the bounded [native upload workflow](#native-image-uploads).
The runtime explicitly uses the pinned image's
`/usr/bin/convert` (ImageMagick) for thumbnails; it does not rely on PHP GD.

The original nonsecret template is baked as `/var/www/html/LocalSettings.php`.
Do not bind-mount another settings file over it. Rebuild/recreate for changes.
The template loads bundled ParserFunctions for named canonical views,
Scribunto with the bundled `luastandalone` engine for [display templates](TEMPLATES.md),
VisualEditor, TemplateData, PageImages for per-page search and sharing icons,
Echo, Linter and DiscussionTools for talk page replies,
and ConfirmEdit/QuestyCaptcha. The Docker build asserts the extensions exist;
no extension download is needed. Scribunto registers Module namespace 828
and the `Scribunto` Lua content model. Its standard CPU/memory limits remain
enabled, alongside the display module's explicit input/geometry bounds.

**Rollout order matters:** separately authorize the runtime rebuild/deployment
before publishing pages using Lua. Follow the upgrade procedure below and
verify the new image in a disposable wiki first. A Git merge does not rebuild
the homeserver image. The publisher fails before any page edits when the target
lacks the required extensions, namespaces, content models or a working Lua
engine; it also probes unsaved module compilation. Never bypass that gate or
seed Lua pages into the old runtime. No production action is implied by the
repository changes. Do not roll back the runtime while live Lua readers remain.

## Visual editing

Signed-in editors get both **Edit** (VisualEditor) and **Edit source** on
articles, User, Category, Help and File description pages; anonymous users cannot edit.
Image uploads have their own eligibility policy below. VisualEditor uses
MediaWiki 1.43's integrated PHP Parsoid client, so no RESTBase or Node Parsoid
service is needed; do not configure `$wgVirtualRestConfig['modules']['parsoid']`.
Templates, modules and interface pages remain source-edited.

**Shared-data owners stay source-only.** A page whose current wikitext contains
`onlyinclude`, `includeonly` or `noinclude` supplies data other pages transclude
(recipes, prices, wares, loot, pools, coin values). VisualEditor moves those
markers around table rows on every save, which breaks the selective views and
the publisher's view detection. `deploy/mirklurk-editing.php` therefore hides the
visual tab and section links on those pages, explains why on the source editor,
and refuses `visualeditoredit` API saves there. The check reads the page's
latest revision, so it follows human edits: removing the markers re-enables
visual editing. Pages that only *display* shared data remain visually editable.

**Separate operator rollout:** back up, rebuild the reviewed image and recreate
the app. Neither extension adds database tables, so no schema update is needed.
VisualEditor's
browser code only calls `/api.php` (Parsoid runs in-process), so no extra proxy
routes are needed. Then, as an ordinary user, visually edit and save a practice
page, and confirm a shared-data owner such as an item with a price offers only
**Edit source**.

## Talk page replies

Bundled DiscussionTools adds **Reply** links and **Add topic** to talk pages,
indenting and signing for editors. It requires Linter; Echo adds topic
subscriptions and on-wiki reply/mention notifications (no email). The reply tool
saves through `visualeditoredit`, so the shared-data refusal above still applies.

**All three add database tables.** `install.php` runs `update --quick` with the
baked settings after the core installer. Existing wikis need the upgrade
procedure below (`update --quick` with `MW_READ_ONLY` cleared) before the new
app starts; purge old talk pages to show their reply links.

## Responsive Vector 2022

The runtime sets `$wgVectorResponsive = true` alongside the existing
`$wgDefaultSkin = 'vector-2022'`. In the bundled Vector 1.43 code,
`VectorResponsive` defaults to false: `SkinVector22::isResponsive()` gates
the device-width viewport on that setting even though the skin emits
`skin--responsive`. Without it, the skin uses its fixed `width=1120`
desktop viewport. CSS alone cannot correct that mobile scaling.
See the [1.43 setting](https://github.com/wikimedia/mediawiki-skins-Vector/blob/REL1_43/skin.json)
and [skin implementation](https://github.com/wikimedia/mediawiki-skins-Vector/blob/REL1_43/includes/SkinVector22.php).
No MobileFrontend service, alternate skin, user-agent redirect, or zoom
restriction is required.

The setting is baked into the application image. **A separately authorized
rebuild/recreate is required**; publishing wiki pages does not apply it.
Local horizontal scroll wrappers are a separate content change: the generator
publishes ordinary editable article markup and `Module:Display` renders the
grid wrappers. Their inline styles use the existing publishing path; there is
no `MediaWiki:Common.css`/JavaScript publication or expanded namespace grant.
Publish the wrappers before, or together with, enabling the responsive runtime,
so wide existing tables do not become page-wide overflow at phone widths.
Human-edited pages/modules remain skipped and need the normal explicit review
and adoption before they acquire the new presentation.

Check anonymous Vector pages at 320px and 390px after both changes: actual
layout/visual viewport width must match the device, document scroll width must
not exceed it, and wide tables/grids must scroll locally by keyboard and touch.
Recheck desktop at 1440px. The disposable smoke covers real Items, merchant,
recipe, creature/grid and long-item-name pages plus a no-JavaScript phone and
desktop resizing. CI's `vector-layout` artifact contains synthetic-art
screenshots and `responsive-geometry.json`; never use game screenshots in Git.

## Short article URLs

Articles use `/w/$1` (for example `/w/Items`); scripts remain at the origin
root: `/index.php`, `/api.php`, `/rest.php`, `/load.php`, `/resources`, `/skins`
and `/images`. `MW_SERVER_URL` remains the sole canonical origin. Native
`[[Title]]`, template and category links need no content changes. Titles, page
IDs, revision history and the database are unchanged.

The image enables `mod_rewrite` and installs `deploy/apache-short-urls.conf`
as its port-80 virtual host. Following the
[MediaWiki Apache short-URL instructions](https://www.mediawiki.org/wiki/Manual:Short_URL/Apache),
only `/w`, `/w/...` and `/` are mapped internally to the fixed root `index.php`.
The original request URI and query are preserved; **never rewrite a captured,
decoded title into `?title=$1`**. MediaWiki parses and encodes titles itself.
`AllowEncodedSlashes NoDecode` is set inside that virtual host, allowing encoded
subpages on both article and REST paths without Apache decoding them first.

Root and empty article paths lead to MediaWiki's configured main page, not a
hardcoded title. A small action hook supplements core title normalization:
plain `/index.php?title=...` GET/HEAD views, optionally with `action=view`,
receive a 301 to MediaWiki's own title URL. It does not canonicalize duplicate
parameters or requests with any other parameters. POSTs, special pages,
history, old revisions, diffs, search, login, raw/render/edit/submit and API
requests retain upstream behavior. Native wiki redirects still show their
redirected-from notice. Browser fragments survive ordinary HTTP redirects;
the server neither receives nor rewrites them.

**Proxy prerequisite:** route `/w` and `/w/...` to this same application, in
addition to the existing root script/static paths. Forward the original encoded
path, query string and method without stripping `/w`, decoding `%2F`, rewriting
titles, or dropping REST `PATH_INFO`. Do not configure an upstream catch-all
Main Page redirect, or a redirect for all `index.php` requests. Retain the
canonical Host/protocol and the verified forwarding-header/trusted-proxy policy.
DNS, TLS and homeserver/proxy changes require separate operator authorization.

**Rollout:** first pass the disposable image HTTP smoke, preserve the previous
image reference and take the normal verified backup. Separately authorize and
apply any proxy prerequisite, rebuild the reviewed image, then recreate only
the app with the same database, images, origin and secret mounts. No schema
change, seed import, database copy, article rename or content sync is required.
Merging/publishing wiki text does **not** install these Apache/settings changes.
Keep the API publisher URL ending in `/api.php`.

Existing parser-cache entries may contain old generated links. After the app
and proxy are ready, invalidate parser output using MediaWiki's supported
`$wgCacheEpoch` deployment setting (a UTC `YYYYMMDDHHMMSS` timestamp for this
rollout), or perform an authorized bounded page purge through the API. Then
invalidate any proxy/CDN HTML cache, including prior `/w/...` Main Page
responses and root redirects. Do not clear session storage or edit pages to
refresh links. Confirm fresh article/category/template links and siteinfo,
encoded punctuation/subpages, 404s, root scripts/assets and a login/edit/save
through the public proxy before declaring the runtime rollout complete.

**Rollback:** before public rollout, restore the previous image and matching
proxy configuration together; no database restoration or reverse content sync
is needed for this URL-only change. Purge affected proxy HTML/redirect caches.
Once short URLs have been shared, a pre-short-URL image cannot serve those
bookmarks, and browsers may retain 301s. Prefer a forward fix or rollback image
that retains this article-path/routing pair. Do not revert just one half or
add reverse redirects from `/w/...` to legacy views (which can loop with cached
301s). A complete removal after public use requires a separately reviewed
compatibility plan; clearing server caches cannot erase browser redirects.

## Runtime variables

| Variable | Contract |
| --- | --- |
| `MW_SERVER_URL` | Required canonical origin, HTTPS in production; no path/trailing slash. Only loopback origins may use HTTP. |
| `MW_DB_SERVER` | Default `mirklurk-db`, standard MariaDB port |
| `MW_DB_NAME` / `MW_DB_USER` | Default `mirklurk` |
| `MW_DB_PASSWORD_FILE` | Required path, convention `/run/secrets/MIRKLURK_DB_PASSWORD`; at least 16 characters |
| `MW_SECRET_KEY_FILE` | Required path, convention `/run/secrets/MIRKLURK_SECRET_KEY`; at least 64 characters |
| `MW_UPGRADE_KEY_FILE` | Required path, convention `/run/secrets/MIRKLURK_UPGRADE_KEY`; at least 32 characters |
| `MW_CAPTCHA_QUESTIONS_FILE` | Required path, convention `/run/secrets/MIRKLURK_CAPTCHA_QUESTIONS` |
| `MW_TRUSTED_PROXY_CIDRS` | Optional comma-separated verified proxy IPs/CIDRs; no all-address prefix. Required operationally for correct client-IP throttling behind a proxy. |
| `MW_READ_ONLY` | Optional maintenance reason; freezes ordinary edits while set |
| `MW_LOGO_URL` / `MW_LOGO_ICON_URL` | Optional pair of root-relative PNG paths: a legacy logo no larger than 135px wide and the square Vector 2022 icon. Set both or neither. |
| `MW_FAVICON_URL` | Optional root-relative PNG path for the browser tab icon; independent of the logo pair. |
| `MW_APPLE_TOUCH_ICON_URL` | Optional root-relative opaque 180 x 180 PNG path for iOS home-screen bookmarks; independent of the other branding. |

### Site logo and favicon

The optional branding settings use MediaWiki's `$wgLogo`, `$wgLogos` (`1x`
and `icon`), `$wgFavicon` and `$wgAppleTouchIcon`. With all of them unset,
upstream branding remains unchanged. iOS ignores `rel="icon"` for home-screen
bookmarks and needs the `apple-touch-icon` link; it fills transparency with
black, so use an opaque image. The wiki deliberately has no web app manifest
or service worker. Vector 2022 displays the square icon at 50 x 50 beside the existing
site-name text; do not pass the square artwork as a wordmark. Legacy Vector
needs its own smaller raster because it does not shrink an oversized `1x` logo.

Paths must start with a single `/`, end in `.png`, and use only ASCII letters,
digits, underscores and hyphens in directory segments; filenames may also
contain dots. Origins, traversal, query strings, fragments and external image
hosts are rejected. Use new versioned filenames rather than overwriting an
image when refreshing browser-cached branding.

Stage the [separately approved branding images](IMAGES.md#site-branding) in a
dedicated, backed-up directory outside Git, mounted read-only at
`/var/www/html/branding`. Include a public `attribution.txt` identifying the
creator, display permission, original fingerprints and derivative method.
Use versioned paths such as `/branding/2026-09/logo-128.png`.
Do not mount over existing image storage or put assets into the application image.
Alternatively, use the private operator import workflow with attribution
sidecars and obtain direct root-relative paths from MediaWiki's `imageinfo`
API, not File description pages or `Special:FilePath` redirects.
Neither approach requires public uploads or changes to gameplay pages.

Rebuild the runtime from the reviewed source and recreate only the app with
the configured paths. A content-publishing merge does not apply these settings
to the homeserver. Confirm the rendered `mw-logo-icon`, favicon and
`apple-touch-icon` links use
the intended paths, the API's legacy logo uses the smaller image, and each URL
returns the expected PNG dimensions and bytes anonymously. Preserve the
existing access policy, database and artwork.

### Secrets and proxies

The CAPTCHA file is a private JSON **object** mapping original, harmless question
strings to nonempty arrays of short answer strings. Use multiple questions
appropriate for visitors, not trivia requiring purchase or game spoilers.
Question text is HTML-escaped before QuestyCaptcha renders it. Keep the answers
outside Git, rotate them when abused, and do not treat a question CAPTCHA as
strong bot protection.

Generate independent high-entropy application keys/passwords. The app reads
secret **files**, not password environment values. Missing, unreadable, empty,
or malformed required configuration fails explicitly. Do not disclose secret
contents in logs or support requests.

For Linux bind-backed Compose secrets, protect the parent host directory with
mode 0700 and use files readable by the container's Apache process. Files with
mode 0444 inside that protected directory are one option: the parent prevents
other host users from traversing it, while the mounted file is readable to
UID 33. Respect your deployment's ACLs and container trust boundaries. Mount only
the app's four secrets into the app; MariaDB alone also receives its separate
root password. The administrator's initial password is a separate one-shot
mount, not a permanent service secret.

Trust only verified proxy addresses and ensure that proxy overwrites forwarding
headers. Without explicit trust, requests share the proxy's rate-limit bucket.
Do not solve that by trusting the internet or an unreviewed shared network.

## Initial installation

The database must already exist, with the dedicated `mirklurk` user granted
access only to that database. MariaDB's image initialization variables can
create it on an empty data volume. Start the database and wait for its
`healthcheck.sh --connect --innodb_initialized` check before installing.

This one-off Linux command assumes the operator's Compose service is `mirklurk`:

```sh
docker compose run --rm --no-deps \
  --volume "$PRIVATE_ADMIN_PASSWORD_FILE:/run/secrets/MIRKLURK_ADMIN_PASSWORD:ro" \
  mirklurk php /usr/local/lib/mirklurk/install.php \
  --admin WikiAdmin --password-file /run/secrets/MIRKLURK_ADMIN_PASSWORD
```

The administrator file must contain a strong password of at least 16 characters.
The helper refuses a nonempty database, uses upstream `--dbpassfile` and
`--passfile`, and writes the installer's generated settings only to a random
private temporary directory outside the web root. A shutdown handler removes
that file. The normal image template remains in place. Keep the administrator
credential in the operator's password manager, not the running web container.

Do not expose the web service until setup and [safe seeding](IMPORTING.md) are
complete. Health is expected to fail before installation. The image's baked
check, `php /usr/local/lib/mirklurk/healthcheck.php`, queries the local API's
database-backed site statistics; it makes no external request.

## Access, moderation, and upgrades

Public users can read and register. Logged-in users can edit; anonymous users
cannot edit or create pages. Uploads require confirmation; remote image embedding, outgoing email,
and email-based password resets are off. Plan administrator-assisted recovery
and record the first administrator's credentials securely.

Bundled ConfirmEdit/QuestyCaptcha protects registration, bad logins, and link
additions. Shared database caches support account and edit rate limits across
Apache workers. Limits include three registrations per IP per hour and ten
per day; edit buckets allow ten checks per minute, or three for newcomers.
MediaWiki 1.43 API saves count both authorization and edit-constraint checks, so
these are not guaranteed numbers of successful saves. Review moderation burden
and false positives after launch.

For upgrades, back up and verify the database and image storage together, stop all web/background writers,
build the reviewed new image, and run
`php maintenance/run.php update --quick` in a one-off app container with
`MW_READ_ONLY` cleared. Check its exit status before starting the new app.
Content reaches an existing wiki through [publishing](PUBLISHING.md), never a
full reseed.

Maintain encrypted, access-controlled backups outside Git. Verify a restore
into a **separate disposable database** before relying on the backup. Do not
test restores against production or assume an XML content export preserves
accounts, permissions, and all database state.
Include original images, prior versions, deleted files, thumbnails and separate
branding in the same recoverable snapshot. Deleted files and backups are private.

Changing domains is an operator action: update `MW_SERVER_URL`, rebuild only
if source changes, recreate the app, and handle redirects/TLS externally.
Authored pages and the seed contain no deployment hostname.

## Native image uploads

Use core `Special:Upload`, not a custom upload endpoint or filesystem copying.
It creates ordinary `File:` descriptions, upload logs and revision history.
No UploadWizard extension, anonymous upload grant, or new file hosting service is needed.

| Policy | Runtime setting/behavior |
| --- | --- |
| Eligibility | `autoconfirmed` requires both 24 hours and 5 edits; `confirmed` is a manually assigned alternative. |
| Replacement | Eligible contributors have `upload` and `reupload-own`, not `reupload`. Core interprets "own" as the **latest uploader**. An admin replacement ends that contributor's replacement privilege. |
| Administration | Sysops can upload/replace any file and add/remove `confirmed` via `Special:UserRights`. Do not make contributors administrators or bots. |
| Formats | Strict allowlist: `png`, `jpg`, `jpeg`, `webp`; native MIME and script checks remain enabled. No SVG, GIF, documents, archives or saves. |
| Bytes | `$wgMaxUploadSize` = 10,485,760 bytes (10 MiB), including assembled uploads. PHP `upload_max_filesize=10M`, `post_max_size=12M`. |
| Dimensions | Both axes at most 8,192 pixels and their product at most 12,000,000. `UploadVerifyFile` checks without decoding the bitmap, including normal stash verification. Admins have no size/dimension exemption. |
| Throttling | Native `upload` user/newbie buckets: 20 per 3,600 seconds. Existing edit throttles also apply. Sysops/bots retain core `noratelimit`; do not grant it to contributors. |
| Sources | Local file selection only. URL uploads and external image embedding remain disabled. |

Core grants are cumulative: default `user` upload/reupload/reupload-own/reupload-shared
grants are explicitly removed before eligible groups are granted limited rights.
The manual `confirmed` group also grants the native `autoconfirmed` right, so
confirmed editors are no longer treated as newbies for existing limits.
Raising automatic confirmation thresholds likewise affects existing newbie edit
limits; it does not revoke ordinary logged-in editing.

The small hook in `deploy/mirklurk-uploads.php` supplies the hard dimension check
and a visible notice on the native upload form explaining limits and attribution.
`$wgMaxImageArea` is left at its upstream thumbnail limit: it is **not** an upload
rejection policy (ImageMagick JPEGs bypass it). Native content checking remains
authoritative; dimension checks are additional, not a substitute.

Prefer PNG for pixel art and annotated comparison strips. Contributors should
identify source, creator and game version in the File description; the
developer approves game artwork and screenshots, so no permission request is
needed. Use descriptive filenames and `[[File:Name.png|thumb|Caption]]`
to place an image in an article; uploaded bytes stay outside Git. See
[contributor attribution and curated imports](IMAGES.md#contributor-uploads).

Apache applies image-directory safety in its virtual host, not a volume's
possibly missing `.htaccess`: no PHP execution, CGI, server-side includes or
directory listings; `nosniff` on responses; only allowed raster extensions served.
`images/deleted` and `images/temp` are explicitly denied over HTTP. Deleted files
stay at core's existing `images/deleted` path; no migration or history deletion.
Older revisions in `images/archive` are still public, as in core MediaWiki.
If the proxy serves images directly, apply equivalent restrictions there too.

### Backup and deployment order

The app sets native `$wgReadOnlyFile` to `/var/lib/mirklurk-backup/read-only`.
An optional dedicated operator-controlled directory is mounted read-only at
`/var/lib/mirklurk-backup`; a nonempty marker makes the wiki read-only with the
marker text as its reason. `MW_READ_ONLY` continues to work independently.
The backup marker is unconditional for **both web and maintenance CLI**;
`-e MW_READ_ONLY=` does not bypass it. Never clear or mask it for imports.
This is **not** a drain barrier for requests already running. With `CACHE_DB`
sessions, logins can also be unavailable while locked; the anonymous statistics
healthcheck remains usable. Operators, not `Special:UnlockDB`, remove their own marker.

The coordinated homeserver design uses a brief daily wiki interruption, approved
by the operator: a shared deployment/maintenance lock, a native marker,
graceful shutdown of the wiki frontend, then a database dump and full images/
branding snapshot while writers are stopped. Restart the same frontend and
verify health before removing the owned marker. CLI imports, background jobs
and administrative filesystem writers must honor that same maintenance lock.
The homeserver runbook owns schedules, retention, permissions, offsite copies
and recovery; this image does not schedule or run backups.

### Operator web-edit freeze

For approved CLI File maintenance, use the separate presence marker
`/var/lib/mirklurk-backup/web-edit-freeze` in that **same existing read-only
operator-control mount**. No new environment variable, mount, secret, group
grant or root privilege is needed. The existing operator creates/removes it
on the host; Apache must retain directory read/traverse access but no write
access. It is not in public image storage. Any existing entry (including an
empty file, unreadable/malformed contents, directory or dangling symlink)
freezes non-CLI web requests with a fixed maintenance reason. Contents are
an operator ownership record, not configuration. Do not remove an unexpected
entry or rely on marker expiration: a crash leaves web edits safely frozen.
An inaccessible/missing control mount violates the deployment contract; verify
the mount and directory access before entering a window.

Only PHP's actual `cli` SAPI ignores this **web-only** marker. A nonempty
`MW_READ_ONLY` still freezes web and CLI; a nonempty backup `read-only` marker
also freezes both, even when the web-only marker exists or CLI clears the
environment reason. The reason shown is environment, then web-only, then
backup; this changes reason precedence, never backup write protection.
Native read-only mode still allows anonymous API/database statistics and the
unchanged healthcheck; sessions/logins may need writes, so authenticate first.
The marker is not a request-drain barrier or a substitute for the shared lock.

This template-only change is schema-neutral: no extension, database, image
path, auth, healthcheck or schema migration changes. Build the reviewed merged
source and activate through the existing **manual** image-release procedure
with predecessor/rollback provenance and normal acceptance. Content publishing
does not activate it. Do not set the marker during rollout, or broaden the
nightly base-image-only updater gate to accept template changes.

#### Bounded File-maintenance window (Linux operator commands)

1. Before taking the maintenance lock, obtain a fresh paired snapshot through
   the existing authorized operator service. On the homeserver this is the
   attended `sudo systemctl start mirklurk-snapshot.service`; if unavailable,
   report the blocker, not a new sudo/service workaround. Check its
   `Result=success`, `ExecMainStatus=0` and actual start/finish times. Resolve
   `.last-snapshot` safely to a regular nonsymlink daily bundle; validate
   `gzip -t`, safe `tar -tzf` member paths, exactly one `manifest.json` and
   `database.sql.gz`, `tar -xOzf "$bundle" database.sql.gz | gzip -t` under
   `set -o pipefail`, and actual images/branding members. Inspect manifest
   format/source/image, fresh `created_utc`, and evidence that the frontend
   stopped gracefully under the Compose lock. Retain private evidence and
   prior restore validation; never print SQL/image contents. A generic
   26-hour backup-age check is not an immediate pre-move snapshot.
2. One owner holds the existing shared Compose/maintenance lock for the entire
   bounded window. Coordinate publishers, jobs, snapshots, updates and all
   other CLI/filesystem writers; recheck snapshot freshness after acquiring it.
   Never start the snapshot service while holding its lock. On the homeserver:

   ```sh
   cd /srv/homeserver/docker
   exec 9</run/lock/homeserver-compose.lock
   flock -x -w 30 9
   ```

   Open the existing lock inode read-only; never replace/chmod it. Use only
   `docker compose --file /srv/homeserver/docker/docker-compose.yml` and the
   named `mirklurk` service, not a category-wide `up`.
3. Confirm canonical/live `MW_READ_ONLY` is empty, both markers absent,
   correct control mount/ACLs, healthy/read-write public API, authenticated
   operator and exact authorized sources/targets/hashes. Refuse an existing
   marker, symlink, backup lock or conflicting owner. Install a shell
   `EXIT`/`HUP`/`INT`/`TERM` cleanup handler **before** creating the marker;
   track successful exclusive creation, its inode and an operation-unique
   token (UTC timestamp, PID and random suffix). Create it without clobbering:

   ```sh
   marker=/srv/docker/data/mirklurk/backup-control/web-edit-freeze
   owner="web-maintenance-$(date -u +%Y%m%dT%H%M%SZ)-$$-$(openssl rand -hex 8)"
   (umask 027; set -C; printf '%s\n' "$owner" > "$marker")
   ```

   Check every exit status. Cleanup must unlink **only** the regular nonsymlink
   entry with that captured inode and exact token, never `read-only`. On
   ownership/guard drift, stop further writes and report explicit recovery.
   Retain the lock until cleanup and public state verification finish.
4. Drain pre-marker web writers before File writes using the existing
   authorized graceful frontend stop/start procedure, retaining the control
   mount and marker. Verify the stop was graceful (not a timeout/forced kill),
   then start the same container and confirm health. Do not assume a delay or
   a `readonly` flag proves in-flight writers have drained.
5. Prove the public API reports `readonly` with the fixed operator reason:
   `/api.php?action=query&meta=siteinfo&siprop=general&format=json`. Confirm
   statistics/health and ordinary reads still work. In the actual maintenance
   runner, under the same app configuration, probe without writing anything:

   ```sh
   probe=$(printf '%s\n' \
     '$m = MediaWiki\MediaWikiServices::getInstance()->getReadOnlyMode(); if ($m->isReadOnly()) { fwrite(STDERR, "CLI is frozen\n"); exit(1); } echo "CLI-WRITABLE\n";' |
     docker compose --file /srv/homeserver/docker/docker-compose.yml \
       exec -T --user www-data mirklurk php maintenance/run.php eval) || exit 1
   case "$probe" in
     *CLI-WRITABLE*) ;;
     *) printf '%s\n' 'CLI probe did not complete successfully' >&2; exit 1 ;;
   esac
   ```

   This queries core's effective read-only mode, not a speculative import or
   unrelated test edit. A backup marker or explicit reason must abort this
   probe. Check both exit status and the success sentinel: `eval` can catch
   exceptions and exit zero without completing the input. CI additionally
   proves native web edit/upload rejection and the
   real CLI precedence matrix on a disposable wiki; do not make unrelated
   production edits to test the guard.
6. Perform only the reviewed, time-bounded CLI imports/moves, checking command
   exit status, added/skipped/failed counts, source/target titles, hashes,
   attribution and no-redirect expectations. Recheck lock, both markers,
   ownership and read-only state before each batch; stop on drift. Validate
   actual File results and the sync dry run before releasing dependent content.
7. On success **or failure**, the finally/exit handler removes only its owned
   web marker, confirms its absence, health, readable statistics and public
   read/write state (no `readonly` key when the other guards are absent).
   A remaining backup/environment freeze is not permission to clear it:
   report its owner and incomplete restoration. Release the shared lock.
   Obtain and validate the post-write paired snapshot through the same
   authorized service **after** unlocking. If the trigger is unavailable,
   report missing post-write protection rather than claiming completion.

For error/crash recovery, inspect the operation record and lock, stop competing
writers, reacquire the same lock, verify no surviving CLI maintenance or
in-flight writers, and validate actual partial File results against the paired
backup. Remove only the confirmed abandoned operation's web marker; do not
delete foreign/backup markers or change canonical environment/mounts. Restore
and verify public health/read-write state explicitly. Failed restoration or
unknown ownership requires operator recovery, never a success-shaped fallback.

Before enabling uploads:

1. Confirm the existing images mount, contents and UID 33 write access. Provision
   only the dedicated backup-control directory; preserve image/branding mounts.
   Keep proxy POST limits at least 12 MiB, including multipart overhead.
2. Take a coordinated full baseline snapshot, and verify restoration in an
   isolated environment. SQL-only dumps are not complete file-library backups.
3. Build/recreate the reviewed application image with the same data, origin and
   secret mounts. No schema changes are needed for this upload policy. A content
   publishing merge alone does not deploy it.
4. Verify native upload/newbie denial, PNG/JPEG/WebP acceptance, exact byte and
   dimension boundaries, replacement permissions, thumbnail/public reads,
   private-path denial, and recreation persistence. Enable the coordinated
   backup schedule and monitor storage, inodes, snapshot age and offsite copies.
5. In `Special:UserRights`, locate DavidLokison's **actual wiki account** (a chat
   display name is not proof), grant only `confirmed`, and confirm the upload
   form appears. No live account grant is performed by this repository.

Native upload rate limits are not byte/storage quotas and do not bound all
temporary staging activity. Monitor originals, old revisions, deleted files,
stashes and thumbnails. Retain core image-processing resource limits and review
abuse in `Special:Log/upload` and `Special:ListFiles`. Existing curated artwork
must not be replaced casually; operator imports keep their separate rights review.

## Canonical URLs, descriptions and social sharing

The image enables MediaWiki 1.43's native `$wgEnableCanonicalServerLink`.
Core chooses article, redirect-target, historical-revision, history and info
canonicals using its Title/config APIs. No hostname or article-path assumption
is baked into metadata: the deployed-source `/w/$1` and the previous
`/index.php?title=$1` both work with `MW_SERVER_URL`/`$wgCanonicalServer`.
Core robots/noindex policies remain authoritative. Missing pages, special pages,
nonarticle responses and unreadable pages have no canonical: core's generic
fallback otherwise copies arbitrary request parameters into that tag.
History/info retain their native action canonical; diffs, edit views and old
revisions retain the native article canonical, but receive no social description.

`mirklurk-metadata.php` is a small local output hook, not a third-party SEO
extension. It runs after core has built the head, uses the existing canonical
for `og:url`, and never writes user/request-derived data into a parser or shared
cache. Only anonymous, current, indexable main/category wikitext article views
receive Open Graph title, site, type and URL, plus a summary social card.
Titles retain their original punctuation/Unicode; MediaWiki escapes attributes.
Logged-in views, previews, old revisions, redirects shown with `redirect=no`,
nonreader namespaces, errors and noindex views have no sharing tags.

Descriptions follow the **live rendered lead**, including community edits and
normal MediaWiki transclusion invalidation, not a generated-source manifest.
Only direct visible lead paragraphs before the first heading are candidates;
tables, navigation, images/captions, hidden content, reference/unverified markers,
raw wiki markup and research/editorial caveats are excluded. A description uses
at most 240 Unicode characters, preferring a complete paragraph or whole
sentences rather than chopping words or bytes. Paragraphs whose only text is
links or bold labels (the `Main Page | Items` breadcrumb, the entity's bold
name, `Related acquisition guide`) are navigation, not descriptions. Generated
item pages continue the bold name with a one-line lead from reviewed data, e.g.
`Calmia Root: a crafting material that can be collected or found as random
treasure and is used to make Simple Burn Remedy.`: the Items group, the
acquisition routes on the page and up to three things it makes (else a count).
If no suitable short lead exists, the description is omitted rather than
invented. Improve other leads through the ordinary editorial workflow.

`og:image` uses the article's own page image, chosen by the bundled PageImages
extension, expanded against the canonical origin. Only an entity's reviewed lead
figure is a candidate: generated inline icons, coins, shields and portraits carry
`class=notpageimage`, so index and guide pages without their own figure fall back.
That figure is already publicly displayed on the article under the
[image permission policy](IMAGES.md); sharing previews reuse the same original
file, never a new or guessed asset. Link-preview services smooth small images
when enlarging them, so the shared copy is that file enlarged by the largest
whole-number factor keeping its longer side within 1024px (a 128px icon becomes
1024px), using ImageMagick `-sample` nearest-neighbour replication: every pixel
becomes an exact square block, with no new colours. Copies are written once to
`images/mirklurk-preview/<sha1>-<n>x.png` (keyed by content, so a changed file
gets a new URL) and declared with
`og:image:width`/`height`. Files already 1024px or larger, or any failure to
write the copy, share the original file. Deleting that directory is safe. When a page has no page image, `og:image`
falls back to the explicitly configured `MW_LOGO_ICON_URL`, the operator's
separately approved branding asset. With neither there is no image tag.
PageImages' own Open Graph output is disabled so each view has one image tag.
No analytics, external metadata service or search-engine account is involved.

The same page image is the per-page icon in the Vector search typeahead and on
`Special:Search` (`$wgThumbnailNamespaces` includes articles). The pixel-art
figures are 80-160px wide and up to 1:5 tall, outside PageImages' default size
and aspect-ratio preferences, so the template makes both neutral: any lead
figure, however small or narrow, is chosen. A runtime `SearchResultProvideThumbnail`
handler replaces PageImages' downscaled ImageMagick thumbnails with the
original file. The `mirklurk.pixelThumbnails` module then recovers each file's
native pixel grid (reviewed files are stored at an integer source scale) and
sizes the icon to the largest whole multiple that fits the search box, as
article figures do. Both search boxes are enlarged to an 80px inner area (from
Vector's ~38px typeahead and ~74px `Special:Search` boxes) so every item figure,
up to 16x80 native, shows at 1x or more; 16px icons show at 5x. A few large
trees and creatures, cross-origin files and no-JavaScript views fall back to an
uncropped `image-rendering: pixelated` fit.

Search-box suggestions use `MirklurkSearch` (`deploy/mirklurk-search.php`,
`$wgSearchType`). MediaWiki's MySQL suggester only matches the start of a title,
and most item titles begin with a quality word, so typing "socks" suggested
nothing. The engine keeps those prefix suggestions first, then fills the free
slots with article titles that contain the typed text anywhere (case-insensitive,
redirects excluded), ranking matches at the start of a word and shorter titles
first. Namespaced input and later result pages keep the default behaviour.
Full-text `Special:Search` results are unchanged. The infix match cannot use an
index, but it scans only this wiki's few thousand titles and keeps 200 candidates.

PageImages stores its choice in page properties during links updates. After
deploying this runtime to an existing wiki, populate them once (then drain jobs):

```sh
docker compose exec --user www-data mirklurk php /var/www/html/maintenance/run.php \
  /var/www/html/extensions/PageImages/maintenance/initImageData.php
```

Ordinary edits and publications keep the properties current afterwards.

### Native sitemap generation and serving

The bundled `generateSitemap` maintenance script owns database enumeration,
Title URLs, timestamps, namespace splitting and XML escaping. The local
`refresh-sitemap.php` wrapper only checks the reviewed public policy, stages and
validates that output, and publishes it atomically. It selects namespaces
**0 (articles) and 14 (categories)** via `$wgSitemapNamespaces` and passes
`--skip-redirects`. It excludes missing pages, actions, special/user/talk/template/
file/module pages and native `__NOINDEX__` page properties. The configuration
sets `$wgExemptFromUserRobotsControl = []` so article authors can now use
`__NOINDEX__` as well as category authors; it does not override existing noindex.

Core 1.43's generator does **not** honor per-article/per-namespace config robot
policies or private-wiki permissions. The wrapper therefore fails explicitly
if reading is private, default robots differ from `index,follow`, any
`$wgArticleRobotPolicies` exist, main/category namespace robot overrides exist,
author noindex controls are exempted, or the sitemap namespace set changes.
Do not bypass this guard by invoking the
raw generator against served storage. New access-control extensions or indexing
policies require a fresh integration review. Before making a public wiki private
or restricting previously public titles, remove its published sitemap/index and
cached copies first; a failed refresh deliberately preserves the previous index.

Apache serves `/sitemap.xml` and uniquely named root-level `sitemap-*.xml`
shards from `/var/lib/mirklurk-sitemap/public`, with XML content types,
no directory listing and a five-minute public cache lifetime. Root-level shard
URLs allow articles in either URL layout without sitemap directory-scope
ambiguity. Staging and locks are outside the web root and have no public alias.
The image does **not** run a refresh on startup or create a cron job.

The dynamic `/robots.txt` endpoint adds `Sitemap: <MW_SERVER_URL>/sitemap.xml`
and narrowly disallows API, REST, ResourceLoader and search endpoints. It does
not disallow all of `/index.php` or `/w/`, nor block revision/action URLs needed
for crawlers to see native noindex. It reads only validated origin configuration,
never the Host header or request query. If the operator already serves robots at
the proxy, preserve that policy and **append this Sitemap directive there**
instead of replacing the policy; verify the final anonymous `/robots.txt`.

### Authorized rollout and refresh

Merging this PR only changes repository/runtime source. Content publishing does
not rebuild/recreate the application or generate sitemaps. Separately authorize:

1. Build the reviewed image and perform the normal backed-up runtime upgrade.
   Ensure the proxy forwards `/robots.txt`, `/sitemap.xml`, and root
   `/sitemap-*.xml` requests to Apache as well as the existing wiki endpoints.
2. Provision a dedicated persistent volume at `/var/lib/mirklurk-sitemap`,
   outside Git, with its root and `public` child owned by UID/GID 33 and mode
   0755. Only this dedicated directory needs write access; do not change
   ownership of shared parent paths. Without a mount the disposable image
   directory works, but is lost on container recreation.
3. Finish content publication and pending parser/link-update jobs. Then run
   the following in the app's existing database/secret/network context, as
   `www-data`, not root. It needs no administrator password, root database
   credential, external service or expanded database grants.

```sh
docker compose exec --user www-data mirklurk \
  php /var/www/html/maintenance/run.php /usr/local/lib/mirklurk/refresh-sitemap.php
```

4. Check exit status, anonymous robots/index/shard HTTP 200 responses and
   canonical URLs, including an article with punctuation. A missing initial
   sitemap is a real 404, not an empty success response. Check metadata on
   Items, a redirect, an old revision and a noindex page.

Repeat that exact command after content releases, URL/origin changes and
significant live edits, or schedule it daily with the operator's existing job
runner. Monitor nonzero exits and sitemap age. Refreshes are serialized by a
nonblocking lock. New shards have unique names; only after all output is valid
and readable is the index renamed on the same filesystem. Failures retain the
old complete index. Keep previous shards for at least a day so cached/in-flight
indexes resolve; periodically remove only old, unreferenced `sitemap-*.xml`
files from the dedicated public directory. No runtime data belongs in Git.
After an origin/path change refresh before crawler verification, invalidate
old proxy caches if necessary, and keep old URL redirects as an operator task.

## Development only

`deploy/compose.dev.yml` creates a separate development project, a private
MariaDB network/volume, and a loopback-only app listener. Set
`MIRKLURK_SECRETS_DIR` to an **absolute directory outside the checkout** containing
the four app secret files plus `MIRKLURK_DB_ROOT_PASSWORD`.
Set `MIRKLURK_DEV_PORT` if port 8089 is unavailable.

```sh
docker compose -f deploy/compose.dev.yml build
docker compose -f deploy/compose.dev.yml up -d --wait mirklurk-db
# Run the one-off installer above, adding -f deploy/compose.dev.yml.
docker compose -f deploy/compose.dev.yml up -d --wait mirklurk
```

These commands require Docker Engine and Compose v2. Do not start this stack
alongside an existing production integration. A normal `down` leaves database
and images volumes; removing volumes destroys both development data sets.

## Validation without touching infrastructure

Run `php tests/test_runtime.php` and `php tests/test_uploads.php` for isolated
configuration and exact dimension-boundary tests. With Docker
available, install the browser test runner with `python -m pip install playwright==1.55.0`
and `python -m playwright install --with-deps chromium`. Set
`MIRKLURK_SMOKE_ARTIFACTS` to an external scratch directory to retain synthetic
Vector screenshots/geometry (otherwise they are temporary). Then
`python tools/smoke_deploy.py --run` builds the image in its own
randomly named Compose project with temporary generated credentials, then:

- checks installation refusal on reuse, anonymous permissions, confirmed/native
  uploads, the loaded ParserFunctions, VisualEditor and TemplateData extensions,
  and CAPTCHA-protected self-registration;
- checks byte/dimension boundaries, PNG/JPEG/WebP, invalid formats, stash
  verification, replacement rights, autoconfirmation, upload throttling,
  image-directory protection, backup lock/health and recreation persistence;
- as a signed-in editor, checks that an ordinary page offers VisualEditor and
  loads through Parsoid, while a shared-data owner offers only source editing,
  shows its notice and refuses a VisualEditor API save without a new revision;
- saves a DiscussionTools reply on a talk page and reads its permalink and
  notification tables;
- exercises real Apache HTTP old/new title and revision identity, GET/HEAD,
  root/main-page routing, punctuation, Unicode, namespaces, encoded subpages,
  missing-page 404s, query/action semantics, REST path info and root assets;
  a browser checks fragment retention, login with an edit return target, and
  short-path source editing followed by an actual root-script POST save;
- imports original synthetic solid-color PNGs for every referenced File through
  the operator `importImages` path, then checks thumbnails and anonymous reads;
- checks the configured Vector 2022 logo, legacy logo and PNG favicon against
  separate synthetic fixtures, including rendered markup and served bytes;
- checks actual HTML head metadata for current, old, diff, history/info, edit,
  redirect, missing, special, private and noindex views, escaping/Unicode and
  live edits; generates and fetches native sitemap XML and robots discovery in
  query-style regression and the actual Apache short-URL configuration, with loopback and custom
  canonical origins, including preservation of the old index on refresh refusal;
- imports the release and publishes it with `tools/sync_wiki.py`, exactly as
  the live publish job does. A second release changes a price owner and creates
  a page: the merchant and the linking page must show the result without
  running MediaWiki's job queue. Rolling back and repeating the sync must work;
- checks rendered category memberships, grids, shields, landmarks, guides and
  named recipe, seller, loot and pool views;
- as a self-registered editor, edits owner pages within the newcomer limit of
  three edits per minute and checks that dependent pages update;
- confirms that the next sync skips every page that editor changed.

The live wiki is never contacted; the disposable containers and volumes are
removed afterwards. CI runs the smoke on every pull request and before every
publish, with a 45-minute budget.
