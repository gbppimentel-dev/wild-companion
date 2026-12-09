# Wild Companion

[![release](https://img.shields.io/github/v/release/gbppimentel-dev/wild-companion?include_prereleases)](https://github.com/gbppimentel-dev/wild-companion/releases)
[![checks](https://github.com/gbppimentel-dev/wild-companion/actions/workflows/ci.yml/badge.svg)](https://github.com/gbppimentel-dev/wild-companion/actions/workflows/ci.yml)
[![license: GPL-3.0-or-later](https://img.shields.io/badge/code-GPL--3.0--or--later-blue.svg)](LICENSE)

An unofficial **Breath of the Wild second-screen companion mod** for **Peanuts Native on AYN Thor**. Keep a live map, equipment, runes, quests and progress within reach while the game runs above. Everything runs locally.

[Download Home Atlas](https://github.com/gbppimentel-dev/wild-companion/releases/tag/v0.4.0-peanuts.1) · [Install & Set Up](docs/SETUP.md) · [Compatibility](docs/COMPATIBILITY.md) · [Documentation](docs/README.md) · [Report A Bug](https://github.com/gbppimentel-dev/wild-companion/issues/new/choose)

**Current Release:** Home Atlas **0.4.0-peanuts.1**, a device-tested preview. Install its **`.dsmod.zip` inside Peanuts Native**. The published release is a companion mod, not a standalone APK.

| Checked Configuration | Version |
| --- | --- |
| Device | AYN Thor · Android 13 |
| Host | Peanuts Native 0.1.8 |
| Game | Breath of the Wild 1.6.0 |

## Screenshots

Actual AYN Thor captures from the tutorial save. Click an image to view it at full size. Screenshots may contain progression spoilers; [image notes](docs/SCREENSHOTS.md) identify their capture context.

<table>
<tr><td width="50%" valign="top"><a href="docs/images/home.png"><img src="docs/images/home.png" width="440" alt="Wild Companion Home Atlas with live map, prominent Hyrule Field location, primary runes and two destination buttons"></a><br><b>Home Atlas</b> · the map and controls together.</td><td width="50%" valign="top"><a href="docs/images/zoom.png"><img src="docs/images/zoom.png" width="440" alt="The Home map after a real two-finger pinch zoom"></a><br><b>Touchable Map</b> · pan, pinch and return to Link.</td></tr>
<tr><td valign="top"><a href="docs/images/stamps.png"><img src="docs/images/stamps.png" width="440" alt="The original stamp palette opened from Home"></a><br><b>Pins & Stamps</b> · original map tools.</td><td valign="top"><a href="docs/images/layers.png"><img src="docs/images/layers.png" width="440" alt="Map layer toggles for shrines, towers, settlements, markers, Koroks, horse and last death"></a><br><b>Map Layers</b> · choose what the map shows.</td></tr>
<tr><td valign="top"><a href="docs/images/inventory.png"><img src="docs/images/inventory.png" width="440" alt="Populated BOTW inventory in the original companion UI"></a><br><b>Inventory</b> · the original item and equipment features.</td><td valign="top"><a href="docs/images/travel.png"><img src="docs/images/travel.png" width="440" alt="Activated Great Plateau Tower inspection with Travel and Cancel"></a><br><b>Guarded Travel</b> · inspect an activated destination, then choose Travel.</td></tr>
</table>

[View The Game Screen](docs/images/game.png) · [View The Quest Page](docs/images/quests.png)

## What You Can Do

| Area | Available Features |
| --- | --- |
| **Home Atlas** | Follow the player on a north-up map; drag, pinch to zoom and Recenter to resume live follow. |
| **Map Tools** | Toggle layers, manage pins and stamps, inspect discovered destinations and use guarded travel. |
| **Equipment & Runes** | Browse the existing inventory, equip through the original actions, and select available rune tools with ownership checks. |
| **Quests & Progress** | Review quests, tracker information, recipes and the existing secondary panels. |
| **Live Status** | Hearts, stamina, rupees, buffs, weather, temperature, sensor and shrine/orb progress when supplied by the game. |
| **Controls & Timing** | Thumb controls and swipe actions, passive controller feedback, clock, tracked playtime and Peanuts' measured presented-image FPS. |

The companion runs alongside BOTW's own HUD. Explicit equipment, rune and map actions affect the game through the original guarded helper; browsing and controller observation have their own separate roles. [How the integration works](docs/ARCHITECTURE.md).

## Install Or Update

1. Prepare your own **BOTW 1.6.0** in **Peanuts Native 0.1.8** and run it once. Close the game before updating its companion.
2. Download `WildCompanion-Mod-0.4.0-peanuts.1.dsmod.zip` and its checksum from [the release](https://github.com/gbppimentel-dev/wild-companion/releases/tag/v0.4.0-peanuts.1). Keep the archive intact.
3. In Peanuts Native, open **Settings → Screens → Dual-screen companions → Install from file**, or the game's **Companion → Install from file** section, and select the archive.
4. Start BOTW and load your save. The companion appears on the lower display.

A file import may be labelled **unverified** because it was installed outside the built-in catalog. The release includes a SHA-256 checksum. [Setup, backups and rollback](docs/SETUP.md).

## Compatibility & Known Limits

**Food suggestions have a known issue:** apples and baked apples may be consumed without healing. Use BOTW's native food menu for now. This preview does not claim to fix that issue.

Hardware observations cover the tutorial save on the configuration above. Locked late-game tools and other device, firmware, host and game combinations remain unverified. Presented-image FPS includes generated frames; it does not guarantee physical frame pacing or sustained 60 FPS. Frame-generation and graphics settings belong to the host/device setup.

[Compatibility Matrix](docs/COMPATIBILITY.md) · [Validation Record](docs/VALIDATION.md) · [Privacy & Permissions](docs/PRIVACY.md)

## Build From Source

Use Android NDK r28c, JDK 21, Android SDK 36 and Python 3.10+. Obtain Hylia Serif separately from its creator and configure the toolchain as described in the [Build Guide](docs/BUILDING.md).

```sh
python3 -m pip install -r requirements-build.txt
python3 scripts/prepare-font.py /path/to/HyliaSerifBeta-Regular.otf
sh native-mod/scripts/build.sh
python3 native-migration/build_companion.py
```

Use the resulting **Peanuts** package. The `native-migration/` directory contains the current Peanuts packaging step despite its historical name. [Contributing & Checks](CONTRIBUTING.md) · [Release History](CHANGELOG.md).

## Repository Guide

| Path | Purpose |
| --- | --- |
| [native-mod/](native-mod/) | Companion module, Home map adapter, UI generation, original source lock and native regression tests |
| [native-migration/](native-migration/) | Current Peanuts rehosting and DS mod packaging |
| [app/src/main/assets/](app/src/main/assets/) | Shared design resources and extracted original companion assets used by the build; not a standalone APK release |
| [upstream-companions/](upstream-companions/), [vendor/](vendor/) | Retained upstream source, interfaces and fixtures; preserve their original bytes and notices |
| [baseline/](baseline/), [research/](research/) | Pinned baseline package and supporting host-test input |
| [packaging/](packaging/), [scripts/](scripts/) | Font provenance, test helpers and release/source packaging |
| [tests/](tests/) | Publication and release boundary audits |
| [docs/](docs/README.md) | Setup, compatibility, architecture, validation and screenshot documentation |

## Credits & License

Wild Companion is a presentation fork of [Eden Duo Companions](https://github.com/igawa6/eden-duo-companions). **igawa6 and upstream contributors** created the original BOTW companion/backend, pinned at `78454189efc13a5f9d59a615fcd4fe46f6cb9b01`. **[gbppimentel-dev](https://github.com/gbppimentel-dev)** maintains this presentation. [Fork Record](fork.json).

Covered code is [GPL-3.0-or-later](LICENSE). Keep the original source, helper/load plans, action gates and notices intact. Hylia Serif is by **Omni Jacala / Artsy Omni** and is obtained separately for builds. Nintendo game content, screenshots, fonts and other marks retain their own rights; see [Third-Party Notices](THIRD_PARTY_NOTICES.md).

This unofficial fan project is independent of Nintendo, AYN, Peanuts Native and Eden Duo. Supply your own compatible game. Game packages, keys, firmware, saves and `Lossless.dll` are not included.

## More Side Projects

[Snap Companion](https://github.com/gbppimentel-dev/snap-companion) · [Underworld Companion](https://github.com/gbppimentel-dev/underworld-companion) · [New Eridu Companion](https://github.com/gbppimentel-dev/new-eridu-companion) · [GBA-Duo BN6 PET Packs](https://github.com/gbppimentel-dev/gbaduo-bn6-pet-packs)

## AI-Assisted Development

I use AI agents and coding assistants to help build, debug, and document parts of this project. My workflow includes setting requirements, providing context and prompts, reviewing changes, and iterating on the results. Existing upstream and third-party credits still apply.
