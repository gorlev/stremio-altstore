# Development and operation

How the sources are built, checked and published, and how to run your own copy.
To install Stremio, see the [README](../README.md). To send a change, see
[CONTRIBUTING.md](../CONTRIBUTING.md).

## Contents

- [Self-hosting](#self-hosting)
- [Manual updates](#manual-updates)
- [Automation](#automation)
- [Release mirror](#release-mirror)
- [Design notes](#design-notes)
- [Repository layout](#repository-layout)

## Self-hosting

To run your own copy with its own URL and schedule:

1. Fork this repository.
2. Enable Pages under **Settings > Pages > Source: Deploy from a branch > Branch: `main` / `(root)`**. The sources become available at `https://<username>.github.io/stremio-altstore/stremio-{ios,tvos}.json`.
3. Point `sourceURL` at your fork:
   ```bash
   python3 stremio-updater.py \
     --source-url-ios  "https://<username>.github.io/stremio-altstore/stremio-ios.json" \
     --source-url-tvos "https://<username>.github.io/stremio-altstore/stremio-tvos.json"
   ```
4. Commit the change. The bundled GitHub Actions workflow keeps the fork updated every six hours.

## Manual updates

```bash
git clone https://github.com/gorlev/stremio-altstore.git
cd stremio-altstore

# Optional virtual environment
python3 -m venv .venv && source .venv/bin/activate

# Dry run: report what would change, write nothing
python3 stremio-updater.py --dry-run --verbose

# Real update
python3 stremio-updater.py

# Parse Info.plist for unknown IPAs to verify bundle identifiers (slower)
python3 stremio-updater.py --info-plist

# One platform only
python3 stremio-updater.py --platform ios
python3 stremio-updater.py --platform tvos

# Update sourceURL fields
python3 stremio-updater.py \
  --source-url-ios  "https://<username>.github.io/stremio-altstore/stremio-ios.json" \
  --source-url-tvos "https://<username>.github.io/stremio-altstore/stremio-tvos.json"

git add stremio-ios.json stremio-tvos.json
git commit -m "chore: update Stremio source"
git push
```

Shorter aliases:

```bash
make help         # list all targets
make dry-run      # dry run
make update       # real update
make verify       # update with Info.plist verification
make set-urls     # set sourceURL fields interactively
```

## Automation

`.github/workflows/update.yml` runs `stremio-updater.py` every six hours, discovers new Stremio versions, updates the JSON files and commits the result. With Pages enabled, new versions reach signing apps within minutes.

To enable the workflow: **Actions > Update Stremio source > Enable workflow**. To run it on demand: **Actions > Update Stremio source > Run workflow**.

### Publish gate

Each run starts with the test suite (`python3 -m unittest discover -s scripts -p 'test_*.py'`, under a second, no network). It covers the parts whose failure would be silent rather than loud: the ZIP/plist parser that reads `minOSVersion` from a remote IPA, the safety rails on the script that deletes versions, the version-discovery logic that once missed a release for five consecutive runs, and the publish gate itself.

Nothing is pushed before `scripts/validate_source.py` passes. Five scripts write to these JSON files and whatever lands here reaches users within minutes, so the gate checks more than well-formed JSON:

- every `downloadURL` must be HTTPS on Stremio's own CDN, or the exact release-mirror URL of that same version, build and platform with a `sha256` recorded, because a sideloading source must never send people elsewhere for an unsigned IPA
- bundle identifiers must be unique within a source
- `sourceURL` must name its own file
- no app may be published with zero versions
- sizes, dates and `sha256` values must be plausible

A failure fails the job and publishes nothing. `scripts/test_validate_source.py` corrupts a known-good source one field at a time to prove the gate still fires.

### Per-run steps

- **Release notes.** `scripts/fetch_release_notes.py` copies each build's changelog from Stremio's own AltStore source. That source carries only the newest couple of builds, so this runs on the same cadence to catch each changelog before it rolls out of the window, and never drops one it has already captured. Builds released before this existed keep a generated placeholder unless an Internet Archive capture of the same upstream URL still holds the changelog; the weekly audit mines those to fill gaps and never overwrites a captured note.
- **Legacy field mirroring.** The AltStore format has two generations: modern clients read each app's `versions` array, while AltStore Classic and several forks read flat `version`, `versionDescription` and `downloadURL` fields on the app itself. `scripts/sync_legacy_fields.py` keeps both in step so older clients show the real changelog instead of a fallback string. The publish gate rejects a mirror that disagrees with the newest version, since old and new clients installing different builds from one entry is worse than shipping no legacy fields.
- **Liveness proof.** The install page asks GitHub when this workflow last succeeded and displays it, for example "Checked 2 hours ago". If the automation stalls, the indicator turns amber and then red instead of reassuring people about an unmaintained source.
- **News feed.** Signing apps render a source's `news` array in-app, so `scripts/build_news.py` turns each captured changelog into an item linking back to the app entry. The newest release is announced immediately, even before Stremio publishes its changelog, and its caption is filled in when that arrives. Only the newest release may request a push notification, and only while it is genuinely fresh, so publishing or rebuilding the feed never fires a burst of notifications. Identifiers are derived from the release alone, so a client notifies at most once. The publish gate enforces both rules.
- **Integrity hashes.** `scripts/add_hashes.py` computes the `sha256` of a few IPAs per run, newest first and budget-limited so it never risks the job's time limit, until every version carries a hash that signing apps can verify against.
- **README tables.** Regenerated from the JSON.

### Weekly audit

The updater only looks for new builds, so `.github/workflows/audit.yml` runs weekly to catch the rest:

- **Dead downloads.** `scripts/prune_dead.py` sends a HEAD request to every listed IPA. A pulled build is pointed at its [release mirror](#release-mirror) copy if the hash matches, and removed otherwise, so nobody is left tapping a link that 404s. It is deliberately cautious: only 404 and 410 count, never a timeout or 5xx; each result is re-checked; and it prunes nothing if the newest version is missing or if many die at once, since that pattern indicates a CDN change rather than individual pulls. Dropping an app with no working versions left is a human decision.
- **Retention.** `scripts/trim_versions.py` keeps the version list from growing without bound. It retains the newest dozen builds and never drops a build that is the last option for a given `minOSVersion` or the last of a release line, so housekeeping cannot strand a device on an older OS. Nothing is trimmed on the current list; the policy matters as it grows.
- **Screenshots.** `scripts/fetch_screenshots.py` copies the App Store screenshots from Stremio's own source so entries show a gallery rather than a bare name and icon. Upstream publishes only iPhone and iPad shots, so the tvOS source is left without any instead of showing phone screenshots for a TV app.
- **Metadata drift.** `scripts/verify_bundle_ids.py` reads each IPA's real `Info.plist` and compares the bundle identifier, version, build and `MinimumOSVersion` against what the JSON claims. It corrects `minOSVersion` in place, since the IPA is the authority and the field only advertises compatibility. A mismatched bundle identifier, version or build defines the entry's identity, so those are reported for a human instead.

Anything requiring a decision opens a single deduplicated GitHub issue, which closes itself after a clean audit.

### CDN canary

`scripts/check_cdn.py` runs on the six-hour schedule. The updater exits successfully whether it finds new versions or none, so a changed URL scheme, an outage or a pulled build would otherwise be invisible. The canary sends a HEAD request to the newest known IPA for each platform, retries before believing a failure, and opens a deduplicated GitHub issue if the source may be serving dead downloads. The issue closes itself once the check passes, so an old alert never blocks a new one.

## Release mirror

Every build listed in the sources is also mirrored to this repository's [Releases](https://github.com/gorlev/stremio-altstore/releases), one release per version and build:

```
v2.1.3b28
├── stremio_iOS.ipa      unmodified upstream IPA
├── stremio_tvOS.ipa     unmodified upstream IPA
└── SHA256SUMS.txt       the same hashes the JSON sources publish
```

The IPAs are Stremio's own files, byte for byte. Nothing here is built, repackaged or re-signed, and the mirror exists with Stremio's go-ahead. The sources keep pointing at `dl.strem.io`, so ordinary installs still come from upstream and the traffic stays on their CDN. Only a build the CDN has dropped is downloaded from here.

The mirror addresses a different problem: a URL on someone else's CDN is the one part of this source that can disappear without warning. Builds do get pulled, and the previous answer was to drop the version and strand whoever was running it. Now the weekly audit downloads the mirrored copy, checks it against the recorded `sha256`, and points the entry at the release, so it stays installable from the signing app. If the CDN later serves the same file again, the updater points the entry back when its scan covers that build.

Verify any download against the manifest in its release:

```bash
shasum -a 256 --ignore-missing -c SHA256SUMS.txt
```

These are the same `sha256` values the JSON sources carry, so a signing app that checks integrity accepts either copy.

Two rules keep the mirror trustworthy:

- A build is mirrored only after the source has recorded its `sha256`, so `add_hashes.py` always runs first. Publishing bytes the source cannot vouch for would make the mirror less trustworthy than the CDN it mirrors.
- The hash is recomputed from the bytes as they download, and a mismatch aborts that release instead of filling it. A mismatch means upstream replaced the file at the same URL, which is what the weekly audit's `add_hashes.py --reverify` repairs.

`.github/workflows/mirror.yml` runs after each successful updater run and mirrors a couple of releases at a time (roughly 170 MB each), so the backlog drains over a few runs and every new build is mirrored in the cycle it appears. A build that exists for only one platform gets one IPA, and its release says so. Trimming a version out of the JSON does not delete its release.

To mirror manually (requires an authenticated `gh` CLI):

```bash
make mirror                      # next couple of builds
make mirror DRY=1                # show the plan, download nothing
make mirror VERSION=2.1.3b28     # one specific build
python3 scripts/mirror_release.py --check   # coverage report
```

## Design notes

### Why two JSON files

Stremio ships the same bundle identifier, `com.stremio.pal`, on iOS and tvOS. Most signing apps reject two apps with the same `bundleIdentifier` inside one source, so the platforms are split:

- `stremio-ios.json` covers iPhone and iPad (`com.stremio.pal`, `com.stremio.ios`)
- `stremio-tvos.json` covers Apple TV (`com.stremio.pal`, `com.stremio.ios`)

Both can be added to the same signing app; the relevant one appears per device type.

### How the updater works

1. `scan_cdn` probes `dl.strem.io/apple/{semver}b{build}/{ios|tvos}/...` URLs in parallel with a 16-worker `ThreadPoolExecutor`, covering the last known build plus a buffer range.
2. `get_main_app_info_plist` fetches only the relevant chunks of the IPA with HTTP Range requests (ZIP EOCD, central directory, compressed `Info.plist`) and parses the binary or XML plist with `plistlib`. Typical transfer is under 5 KB per IPA. Framework and appex `Info.plist` entries are filtered out, keeping the main app.
3. `process_platform` adds discovered versions to the JSON or refreshes the metadata of existing ones, keeping versions sorted by version and build, descending.

## Repository layout

```
stremio-altstore/
├── stremio-ios.json            iOS / iPadOS source
├── stremio-tvos.json           tvOS source
├── stremio-updater.py          CDN scanner and JSON updater
├── ipa_plist.py                shared HTTP-Range IPA Info.plist parser
├── altstore-icon.png           button icons on the install page
├── preen-icon.png
├── index.html                  sends the site root to install.html
├── install.html                one-tap install landing page (GitHub Pages)
├── Makefile                    shortcut commands
├── README.md, CHANGELOG.md, CONTRIBUTING.md, SECURITY.md, LICENSE
├── docs/DEVELOPMENT.md         this document
├── .github/
│   ├── dependabot.yml          keeps the workflow actions current
│   ├── workflows/
│   │   ├── update.yml          auto-update every 6 hours, plus CDN canary
│   │   ├── audit.yml           weekly dead-IPA prune and metadata verify
│   │   └── mirror.yml          mirrors each build into a GitHub Release
│   └── ISSUE_TEMPLATE/
└── scripts/
    ├── verify_bundle_ids.py    standalone IPA Info.plist verifier
    ├── render_readme.py        regenerates the README version tables
    ├── add_hashes.py           backfills sha256 integrity hashes (budgeted)
    ├── mirror_release.py       mirrors IPAs into GitHub Releases (budgeted)
    ├── check_cdn.py            CDN health canary
    ├── prune_dead.py           repoints or removes versions whose IPA returns 404
    ├── trim_versions.py        retention policy for the version list
    ├── fetch_release_notes.py  captures each release's changelog
    ├── fetch_screenshots.py    captures App Store screenshots (weekly)
    ├── build_news.py           turns changelogs into the in-app news feed
    ├── sync_legacy_fields.py   mirrors newest build for older AltStore clients
    ├── validate_source.py      publish gate
    ├── test_ipa_plist.py       ZIP/plist parser, against real archives
    ├── test_check_cdn.py       canary retries before raising an alarm
    ├── test_prune_dead.py      safety rails on the deleting script
    ├── test_updater_logic.py   version discovery and merge invariants
    ├── test_mirror_release.py  what gets mirrored, and what must not
    ├── test_derived_data.py    README render, legacy mirror, notes, hashes
    └── test_validate_source.py proves the publish gate fires
```
