# Stremio Unofficial AltStore Source

[![Update source](https://github.com/gorlev/stremio-altstore/actions/workflows/update.yml/badge.svg)](https://github.com/gorlev/stremio-altstore/actions/workflows/update.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Stremio iOS versions](https://img.shields.io/badge/iOS-12%20versions-7055D9)](stremio-ios.json)
[![Stremio tvOS versions](https://img.shields.io/badge/tvOS-12%20versions-7055D9)](stremio-tvos.json)

An unofficial AltStore-format source for Stremio on iOS, iPadOS and tvOS, usable by any signing app that reads the standard AltStore source format.

Most signing apps cannot read Stremio's official source. This one points them at the plain IPA files on Stremio's own CDN. See [Background](#background) for the details.

## Table of contents

- [Quick start](#quick-start)
- [Compatible signing apps](#compatible-signing-apps)
- [Available versions](#available-versions)
- [How builds are checked](#how-builds-are-checked)
- [Limitations](#limitations)
- [Background](#background)
- [Contributing](#contributing)
- [License and attribution](#license-and-attribution)

## Quick start

No fork is required. The source is hosted and updated automatically every six hours.

### One-tap install

Open the install page on your iPhone, iPad or Mac and select your app. The source opens prefilled:

<p align="center">
  <a href="https://gorlev.github.io/stremio-altstore/install.html">
    <img src="https://img.shields.io/badge/%E2%9E%95%20Add%20to%20AltStore%20%2F%20Preen-one%20tap-7b5bf5?style=for-the-badge&logo=apple&logoColor=white" alt="Add to AltStore / Preen" height="42" />
  </a>
</p>

### Adding the URL manually

Paste the URL into the **Sources** or **Repositories** section of any signing app:

| Platform | Source URL |
|---|---|
| iOS / iPadOS | `https://gorlev.github.io/stremio-altstore/stremio-ios.json` |
| tvOS | `https://gorlev.github.io/stremio-altstore/stremio-tvos.json` |

Stremio then appears in the app's source list. Pick a version and select **Get** to download and sign it.

## Compatible signing apps

Any app that accepts a source URL pointing to an `apps.json`-style document will work. Known-compatible apps:

| App | Type |
|---|---|
| [Feather](https://github.com/claration/Feather) | Open-source on-device signer |
| [Preen](https://github.com/gorlev/Preen) | Open-source signer for iPhone, iPad and Mac; the Mac app also installs to Apple TV. By the maintainer of this source |
| [AltStore Classic](https://altstore.io) | Desktop-paired signer, requires AltServer |
| [SideStore](https://sidestore.io) | On-device signer based on AltStore |
| ESign | On-device signer |
| [Scarlet](https://usescarlet.com) | On-device IPA installer |
| [Sideloadly](https://sideloadly.io) | Desktop sideloader with source support |

AltStore PAL is not on this list: it installs only apps notarized by Apple, not plain IPA files.

If a signing app fails to parse these sources, please open an issue with the error message.

## Available versions

<!-- BEGIN:AVAILABLE_VERSIONS -->

### iOS / iPadOS: `stremio-ios.json`

#### Stremio (PAL, full-featured): `com.stremio.pal`

Latest: **2.1.5** (build 30), 2026-12-25, 87.1 MB · [Download IPA](https://dl.strem.io/apple/2.1.5b30/ios/stremio_iOS.ipa)

<details>
<summary>All 12 versions</summary>

| Version | Build | Date | Size | Download |
|---|---|---|---|---|
| 2.1.5 | 30 | 2026-12-25 | 87.1 MB | [IPA](https://dl.strem.io/apple/2.1.5b30/ios/stremio_iOS.ipa) |
| 2.1.4 | 29 | 2026-12-07 | 84.2 MB | [IPA](https://dl.strem.io/apple/2.1.4b29/ios/stremio_iOS.ipa) |
| 2.1.3 | 28 | 2026-11-23 | 84.2 MB | [IPA](https://dl.strem.io/apple/2.1.3b28/ios/stremio_iOS.ipa) |
| 2.1.2 | 27 | 2026-11-17 | 84.2 MB | [IPA](https://dl.strem.io/apple/2.1.2b27/ios/stremio_iOS.ipa) |
| 2.1.1 | 25 | 2026-10-31 | 80.8 MB | [IPA](https://dl.strem.io/apple/2.1.1b25/ios/stremio_iOS.ipa) |
| 2.1.0 | 24 | 2026-10-21 | 80.8 MB | [IPA](https://dl.strem.io/apple/2.1.0b24/ios/stremio_iOS.ipa) |
| 2.0.8 | 23 | 2026-09-10 | 74.9 MB | [IPA](https://dl.strem.io/apple/2.0.8b23/ios/stremio_iOS.ipa) |
| 2.0.7 | 22 | 2026-08-24 | 75.1 MB | [IPA](https://dl.strem.io/apple/2.0.7b22/ios/stremio_iOS.ipa) |
| 2.0.6 | 21 | 2026-07-22 | 72.4 MB | [IPA](https://dl.strem.io/apple/2.0.6b21/ios/stremio_iOS.ipa) |
| 2.0.5 | 20 | 2026-07-22 | 72.7 MB | [IPA](https://dl.strem.io/apple/2.0.5b20/ios/stremio_iOS.ipa) |
| 2.0.4 | 19 | 2026-07-10 | 72.7 MB | [IPA](https://dl.strem.io/apple/2.0.4b19/ios/stremio_iOS.ipa) |
| 2.0.3 | 18 | 2026-07-09 | 72.7 MB | [IPA](https://dl.strem.io/apple/2.0.3b18/ios/stremio_iOS.ipa) |

</details>

### tvOS: `stremio-tvos.json`

#### Stremio (PAL, full-featured): `com.stremio.pal`

Latest: **2.1.5** (build 30), 2026-12-25, 77.6 MB · [Download IPA](https://dl.strem.io/apple/2.1.5b30/tvos/stremio_tvOS.ipa)

<details>
<summary>All 12 versions</summary>

| Version | Build | Date | Size | Download |
|---|---|---|---|---|
| 2.1.5 | 30 | 2026-12-25 | 77.6 MB | [IPA](https://dl.strem.io/apple/2.1.5b30/tvos/stremio_tvOS.ipa) |
| 2.1.4 | 29 | 2026-12-07 | 74.4 MB | [IPA](https://dl.strem.io/apple/2.1.4b29/tvos/stremio_tvOS.ipa) |
| 2.1.3 | 28 | 2026-11-23 | 74.5 MB | [IPA](https://dl.strem.io/apple/2.1.3b28/tvos/stremio_tvOS.ipa) |
| 2.1.2 | 27 | 2026-11-17 | 74.4 MB | [IPA](https://dl.strem.io/apple/2.1.2b27/tvos/stremio_tvOS.ipa) |
| 2.1.1 | 25 | 2026-10-31 | 71.3 MB | [IPA](https://dl.strem.io/apple/2.1.1b25/tvos/stremio_tvOS.ipa) |
| 2.1.0 | 24 | 2026-10-21 | 71.3 MB | [IPA](https://dl.strem.io/apple/2.1.0b24/tvos/stremio_tvOS.ipa) |
| 2.0.8 | 23 | 2026-09-10 | 70.6 MB | [IPA](https://dl.strem.io/apple/2.0.8b23/tvos/stremio_tvOS.ipa) |
| 2.0.7 | 22 | 2026-08-24 | 70.6 MB | [IPA](https://dl.strem.io/apple/2.0.7b22/tvos/stremio_tvOS.ipa) |
| 2.0.6 | 21 | 2026-07-22 | 70.6 MB | [IPA](https://dl.strem.io/apple/2.0.6b21/tvos/stremio_tvOS.ipa) |
| 2.0.5 | 20 | 2026-07-22 | 70.6 MB | [IPA](https://dl.strem.io/apple/2.0.5b20/tvos/stremio_tvOS.ipa) |
| 2.0.3 | 18 | 2026-07-09 | 70.6 MB | [IPA](https://dl.strem.io/apple/2.0.3b18/tvos/stremio_tvOS.ipa) |
| 2.0.2 | 17 | 2026-06-19 | 70.2 MB | [IPA](https://dl.strem.io/apple/2.0.2b17/tvos/stremio_tvOS.ipa) |

</details>

<!-- END:AVAILABLE_VERSIONS -->

These tables are generated from the JSON sources on every update.

## How builds are checked

- **Stremio's own files.** Every IPA is downloaded unmodified from Stremio's CDN. Nothing here is built, repackaged or re-signed.
- **Read from the IPA.** Bundle identifier, version and minimum OS are read from each IPA's own `Info.plist`.
- **Integrity hashes.** Each version gets a `sha256`, normally in the same run that finds it, so signing apps that support hashes can verify the download.
- **A second copy.** Listed builds are also kept in this repository's [Releases](https://github.com/gorlev/stremio-altstore/releases), with Stremio's go-ahead. If an older build disappears from the CDN, the source switches to that copy once its hash has been verified.
- **Checked before publishing.** The source is updated every six hours, and an update that fails the tests or the safety checks is not published.

To verify a file downloaded from Releases, run this next to `SHA256SUMS.txt`:

```bash
shasum -a 256 --ignore-missing -c SHA256SUMS.txt
```

The full pipeline is described in [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md), including how to host your own copy.

## Limitations

- **Unofficial.** Stremio does not support this source and can change IPA URLs or shut down the CDN at any time.
- **Signature expiry.** Builds signed with a free Apple ID expire after 7 days; a paid developer account lasts 1 year. Re-signing happens through your signing app.
- **Missing features.** Per Stremio's blog, some features such as Apple Login and Handoff do not work in sideloaded builds: "these features cannot be available within sideloadable apps".
- **CDN dependency.** If Stremio changes its `dl.strem.io` infrastructure, this repository breaks. Builds already mirrored in Releases remain downloadable.

## Background

Since June 2026, Stremio's [official source](https://dl.strem.io/apple/altstore/source.json) has used Apple's App Store Connect marketplace format, with encrypted packages that only AltStore PAL can open. In other signing apps it fails with "no apps", "invalid format" or "failed to download". The plain IPA files are still public on the same CDN, so this repository finds them and lists them in the standard AltStore format.

Related: [Stremio issue #2384](https://github.com/Stremio/stremio-bugs/issues/2384) and [Stremio's sideloadable IPA announcement](https://blog.stremio.com/stremio-fully-featured-sideloadable-ipa-release-for-ios-ipados-apple-tv-tvos/).

## Contributing

Contributions are welcome, especially reports of missed versions and of signing apps that cannot read the source. See [CONTRIBUTING.md](CONTRIBUTING.md).

For security issues, see [SECURITY.md](SECURITY.md).

## License and attribution

The code in this repository is available under the [MIT License](LICENSE). That license does not cover Stremio itself: the IPA files, logo and name belong to their respective owners.

- Stremio is a trademark of SmartCode OOD. This repository is not affiliated with, endorsed by or sponsored by Stremio or SmartCode OOD.
- AltStore and the source format are defined by [AltStore](https://altstore.io). The AltStore icon on the install page belongs to AltStore and only marks its button.
- Feather is an open-source project by [@claration](https://github.com/claration/Feather).
- Original unofficial source inspiration: `blksmr/altstore-stremio`, no longer online.
