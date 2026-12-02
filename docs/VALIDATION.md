# Validation — Home Atlas 0.4.0

Tested on AYN Thor / Android 13 / Peanuts Native 0.1.8 / BOTW 1.6.0.

## Source And Native Checks

- 108 pinned backend/ABI/helper files matched their recorded hashes.
- 1,096 original action definitions and 188 original interactive-widget definitions checked, with explicit authorized Home reflow and old Map/rune-tile removals. Copied map controls keep their original action/guard semantics.
- Native callback/HUD/build-gate, scope restoration, real aux gating, epoch/context reset, pin-palette continuity and display-interpolation tests passed.
- All 85 original BOTW fixtures passed.
- Installed module and manifest matched the release artifact; archive CRC and module checksum passed.

## Device Checks

- Populated Inventory and Quest pages and return navigation.
- Round bomb selection and restoration to Magnesis.
- Original short secondary/primary weapon swipes: 5/2 → 2/5 → 5/2.
- Compact quest band: Side Quest / Active Quest swipe and restoration.
- Home map drag changed its world-space center; Recenter returned to the current player.
- Two-finger pinch changed scale 0.666667 → 1.393939; Recenter restored follow and default scale.
- Pins/Stamps/Layers menus opened on Home; Shrine layer toggled off/on.
- Red pin armed/disarmed without moving an existing pin.
- Temporary sword stamp placed, selected and deleted: saved-marker count 1 → 2 → 1.
- Original direct Travel from activated Great Plateau Tower inspection completed a real loading transition and verified arrival with live companion/action support.
- FG FPS read approximately 59–60 presented images/s from Peanuts while the game base was approximately 30. Physical display-latch readings varied; this is not a universal physical 60 FPS result.

The prior 720p / bilinear / LSFG 2× / overlay-off settings and separate FXAA preference patch were preserved. This mod release does not install those graphics settings or bundle a DLL.

## Bounds

Structural checks are not exhaustive hardware parity proof. The tutorial save did not allow individual late-game rune/ability tests. The food-healing issue remains open. Public CI runs source/native regression checks; it cannot certify physical-device behavior.
