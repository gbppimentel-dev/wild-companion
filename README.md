# Wild Companion

[![release](https://img.shields.io/github/v/release/gbppimentel-dev/wild-companion?include_prereleases)](https://github.com/gbppimentel-dev/wild-companion/releases)
[![checks](https://github.com/gbppimentel-dev/wild-companion/actions/workflows/ci.yml/badge.svg)](https://github.com/gbppimentel-dev/wild-companion/actions/workflows/ci.yml)
[![license: GPL-3.0-or-later](https://img.shields.io/badge/code-GPL--3.0--or--later-blue.svg)](LICENSE)

**A live second-screen companion for Breath of the Wild on AYN Thor**, running through Peanuts Native. Keep the game above and use the lower screen for your map, equipment, runes, quests and progress. Everything runs locally while you play.

[download Home Atlas](https://github.com/gbppimentel-dev/wild-companion/releases/tag/v0.4.0-peanuts.1) · [setup](docs/SETUP.md) · [compatibility](docs/COMPATIBILITY.md) · [report a bug](https://github.com/gbppimentel-dev/wild-companion/issues/new/choose)

**Current Release:** 0.4.0 Home Atlas, a device-tested preview for **BOTW 1.6.0 + Peanuts Native 0.1.8**. Install the `.dsmod.zip` companion package inside Peanuts Native. This release does not use a standalone APK.

## What It Does

- **one live map on Home:** north-up player tracking, pinch to zoom, drag to pan and a Recenter button that restores live follow. The separate Map tab is gone.
- **map actions:** inspect discovered destinations, fast-travel through the original guarded helper, toggle layers, and place, select or delete pins and stamps.
- **thumb controls:** the original weapon/shield/bow/arrow/secondary layout and swipe actions, with five larger primary rune targets. Camera, Master Cycle Zero and amiibo have their own smaller tool group; ownership locks still apply.
- **compact slate:** a shorter header and quest band, a prominent current-place name, Hylia headings, live game typography and larger decorative Sheikah glyphs.
- **live status:** hearts, rupees, stamina with a depletion trail, buffs, weather, temperature, sensor and shrine/orb progress. Quest swipes retain the original secondary panels.
- **Inventory and Quest:** the original item, equipment, recipe, quest and tracker features remain available through their existing actions and menus.
- **frame-generation FPS:** the header reads Peanuts' measured presented-image counter, including generated frames, rather than estimating it from game FPS. Clock, tracked playtime and passive controller feedback remain visible.
- **the game HUD stays:** Wild Companion runs alongside BOTW's native interface.

## Screenshots

Actual device captures from the tutorial save, including the Home Atlas layout and original inventory/quest pages. They may contain progression spoilers. No staged gameplay or invented ownership is shown.

<table>
<tr><td width="50%" valign="top"><a href="docs/images/home.png"><img src="docs/images/home.png" width="440" alt="Wild Companion Home Atlas with live map, prominent Hyrule Field location, primary runes and two destination buttons"></a><br><b>Home Atlas</b> · the map and controls together.</td><td width="50%" valign="top"><a href="docs/images/zoom.png"><img src="docs/images/zoom.png" width="440" alt="The Home map after a real two-finger pinch zoom"></a><br><b>touchable map</b> · pan, pinch and return to Link.</td></tr>
<tr><td valign="top"><a href="docs/images/stamps.png"><img src="docs/images/stamps.png" width="440" alt="The original stamp palette opened from Home"></a><br><b>pins and stamps</b> · original map tools.</td><td valign="top"><a href="docs/images/layers.png"><img src="docs/images/layers.png" width="440" alt="Map layer toggles for shrines, towers, settlements, markers, Koroks, horse and last death"></a><br><b>layers</b> · choose what the map shows.</td></tr>
<tr><td valign="top"><a href="docs/images/inventory.png"><img src="docs/images/inventory.png" width="440" alt="Populated BOTW inventory in the original companion UI"></a><br><b>Inventory</b> · the original item and equipment features.</td><td valign="top"><a href="docs/images/travel.png"><img src="docs/images/travel.png" width="440" alt="Activated Great Plateau Tower inspection with Travel and Cancel"></a><br><b>travel</b> · inspect an activated destination, then choose Travel.</td></tr>
</table>

[game screen](docs/images/game.png) · [quest page](docs/images/quests.png) · [image notes](docs/SCREENSHOTS.md)

## Install

1. Prepare your own compatible BOTW **1.6.0** in Peanuts Native and run it once. Close the game before updating its companion.
2. Download `WildCompanion-Mod-0.4.0-peanuts.1.dsmod.zip` and its checksum from [the release](https://github.com/gbppimentel-dev/wild-companion/releases/tag/v0.4.0-peanuts.1). Keep the archive intact.
3. In Peanuts Native, open **Settings → Screens → Dual-screen companions → Install from file**, or the game's **Companion → Install from file** section, and select the archive.
4. Start BOTW and load your save. The companion appears on the lower display.

A file import may be labelled **unverified** because it was installed outside the built-in catalog. The release supplies a SHA-256 checksum for independent verification. Setup details, backups and rollback are in [setup](docs/SETUP.md).

## Compatibility & Known Limits

The tested configuration is **AYN Thor / Android 13 / Peanuts Native 0.1.8 / BOTW 1.6.0**. Original build gates include other upstream builds, but this preview does not certify them. The published package is the Peanuts flavor; don't substitute an old Eden-only package.

**known food issue:** apples and baked apples consumed from companion suggestions have an unresolved report of disappearing without healing. Use BOTW's native food menu for now. This UI release does not claim to fix that issue.

The recorded checks cover the tutorial save. Locked late-game rune tools and abilities were not individually exercised. Displayed physical frame pacing can differ from Peanuts' presented-image FPS; frame generation and a 60 FPS target are host/device settings, not guarantees supplied by this mod. [compatibility](docs/COMPATIBILITY.md) · [validation](docs/VALIDATION.md)

## How It Works

Wild Companion is a presentation fork of [Eden Duo Companions](https://github.com/igawa6/eden-duo-companions), based on its original BOTW mod. The original gameplay module, game-thread helper, actions and load plans stay pinned. A small adapter merges the original map UI into Home while retaining the real context, epoch, entitlement and helper checks.

The passive Thor observer reads controller state and display timing through the existing AYN firmware service. Explicit equip/rune/map/travel actions use the original guarded in-game helper. This project is not wholly read-only. Game resources are resolved from your own installation; game packages, keys, firmware, saves and `Lossless.dll` are not supplied. [architecture](docs/ARCHITECTURE.md) · [privacy](docs/PRIVACY.md)

## Building

The current project builds an installable DS mod. Configure Android NDK r28c, JDK 21 and Android SDK 36, install Pillow, and obtain the heading font from its creator:

```sh
python3 -m pip install -r requirements-build.txt
python3 scripts/prepare-font.py /path/to/HyliaSerifBeta-Regular.otf
sh native-mod/scripts/build.sh
python3 native-migration/build_companion.py
```

Use the resulting **Peanuts** package. [complete build instructions](docs/BUILDING.md) · [contributing](CONTRIBUTING.md) · [release history](CHANGELOG.md)

## Credits & License

**Wild Companion presentation:** [gbppimentel-dev](https://github.com/gbppimentel-dev). **Original BOTW companion/backend:** [igawa6 and Eden Duo Companions contributors](https://github.com/igawa6/eden-duo-companions), pinned at `78454189efc13a5f9d59a615fcd4fe46f6cb9b01`. [upstream record](fork.json)

Code is [GPL-3.0-or-later](LICENSE). Preserve the original source and notices; this fork is not MIT-licensed. Hylia Serif is by **Omni Jacala / Artsy Omni** and is obtained separately for builds. Nintendo game content, screenshots, fonts and other marks are not relicensed under the code license. [third-party notices](THIRD_PARTY_NOTICES.md)

An unofficial fan companion, independent of Nintendo, AYN, Peanuts Native and Eden Duo. A compatible copy of BOTW is required.

## More Companions

[Snap Companion](https://github.com/gbppimentel-dev/snap-companion) · [Underworld Companion](https://github.com/gbppimentel-dev/underworld-companion) · [New Eridu Companion](https://github.com/gbppimentel-dev/new-eridu-companion)

## Repository Guide

| Path | Purpose |
| --- | --- |
| [native-mod/](native-mod/) | Native companion module and pinned source contract |
| [native-migration/](native-migration/) | DS mod packaging and migration tooling |
| [docs/SETUP.md](docs/SETUP.md) | Installation, backups and rollback |
| [docs/COMPATIBILITY.md](docs/COMPATIBILITY.md) | Supported configuration and known limits |
| [docs/BUILDING.md](docs/BUILDING.md) | Build requirements and packaging instructions |
| [fork.json](fork.json), [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) | Upstream provenance and separate asset rights |
