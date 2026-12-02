Home Atlas brings the full interactive map onto Wild Companion’s Home screen, alongside the original thumb controls.

**Device-tested preview:** AYN Thor / Android 13 / Peanuts Native 0.1.8 / BOTW 1.6.0. Download the **Peanuts `.dsmod.zip`**, then close BOTW and use Peanuts **Dual-screen companions → Install from file**. This release is a native companion mod, not a standalone APK.

### what changed

- Compact header and quest band, larger decorative Sheikah glyphs and a prominent current-place name.
- Five larger primary rune controls; separate Camera, Master Cycle Zero and amiibo tools with original ownership locks.
- Full map on Home: pan, pinch, layers, pins/stamps, deletion, original guarded direct Travel and Recenter to restore live follow.
- Two destination buttons: Inventory and Quest. The separate Map tab is removed.
- FG FPS reads Peanuts’ measured presented-image counter, including generated frames.

The original weapon/secondary thumb positions, actions, game-thread helper and load plans remain. BOTW’s own HUD stays enabled. Peanuts’ FPS counter and physical display latches can differ; the mod does not supply a guaranteed 60 FPS graphics profile.

### checked

- All 85 original BOTW fixtures; native callback/HUD/scope/epoch/palette tests; original action/interaction/dependency contract.
- On-device pan/pinch/recenter, layer toggles, pin arming, a temporary stamp placed/selected/deleted, and actual travel to activated Great Plateau Tower.
- Populated Inventory/Quest, rune switching and restoration, weapon 5/2 ↔ 2/5 and restoration, quest swipes.
- Public source build reproduced the playtested native module, manifest and passive reader byte for byte.

### known limits

- Apples/baked apples consumed through companion suggestions have an unresolved non-healing report. Use the native game’s food menu.
- Tutorial-save hardware coverage; locked late-game tools and other host/game versions are not individually certified.
- Existing 720p/AA/LSFG host settings were preserved during testing; they and any Lossless Scaling DLL are not installed by this mod.

### downloads & source

The release includes the installable mod, corresponding source ZIP, individual SHA-256 files, SHA256SUMS.txt and a concise validation record. Publication adds setup/license text only to the playtested mod; runtime files are unchanged.

Based on [igawa6/eden-duo-companions](https://github.com/igawa6/eden-duo-companions), GPL-3.0-or-later. Wild Companion presentation by gbppimentel-dev. Preserve the original credits and third-party notices. The raw Hylia font is obtained separately from Artsy Omni for builds.
