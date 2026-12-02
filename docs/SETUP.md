# setup

## requirements

- AYN Thor on Android 13 with the existing AYN firmware service.
- Peanuts Native 0.1.8 and your own prepared BOTW 1.6.0, title `01007EF00011E000`.
- The Peanuts-flavored Wild Companion `.dsmod.zip` from this repository's releases.

See [compatibility](COMPATIBILITY.md) before using a different combination. Peanuts itself supplies game import/preparation; this repository supplies neither the game nor its system data.

## install or update

1. Back up your save through the host's supported save-management feature. Stop BOTW.
2. Download the release's `.dsmod.zip` and `.sha256`. On a desktop, verify with `shasum -a 256 <file>` (macOS) or `sha256sum <file>` (Linux) and compare the published value.
3. Open Peanuts **Settings → Screens → Dual-screen companions → Install from file**. The game's own **Companion → Install from file** section is another entry point.
4. Select the complete ZIP without extracting it. Confirm the title and version shown by the host.
5. Start BOTW and load a save. Keep the game's own HUD enabled; the mod does not suppress it.

The host validates the archive and native module checksum. File imports are shown as **unverified** relative to its online catalog even when you've independently checked the release checksum. A game that has not been prepared must be prepared before playing.

## controls

- Map: drag to pan, pinch to zoom; **Recenter** returns to the current player and default follow zoom. North stays up.
- **Pins / Stamps**: select a symbol, then tap a location. Choosing an armed symbol again exits placement. Reusing a colored pin moves that pin. Tap an existing marker to inspect/select it; use its delete command when available.
- **Layers**: toggle shrines, towers, settlements, markers, found/unfound Koroks, horse and last death.
- Travel: tap an activated/discovered eligible destination, then **Travel**. The original Map travel path commits from this button; it does not add a second confirmation.
- Primary runes: tap a large rune tile. Camera/MCZ/amiibo use the smaller tool group by the location. Unowned tools stay locked.
- Equipment: use the original side thumb controls and short swipes for secondary weapons, arrows and secondary panels.
- Quest band: swipe vertically to cycle the original available secondary panels. Tap the quest area or **Quest** to open the journal.

## rollback

Stop BOTW before switching companion versions. Peanuts' companion **Versions** page can retain older versions and offers **Roll back / Switch to** when available. Otherwise reinstall a previously saved compatible package. Restore the companion without overwriting newer save progress.

A catalog update or game rebuild can select the catalog companion again. Recheck the active companion version afterwards. The Cocoon BOTW shortcut only needs to launch the existing Peanuts game; Wild Companion does not require replacing launcher artwork or rebuilding the game.

## troubleshooting

- No data: load a supported save and leave native menus/cutscenes. Unsupported builds refuse rather than borrowing offsets.
- Actions unavailable: verify the original helper loaded and the game is in an allowed state. Do not bypass native menu, epoch or freshness checks.
- No controller/display telemetry: confirm supported Thor firmware and the AYN service; the passive helper cannot certify other devices.
- Food suggestions: the apples/baked-apples healing issue remains open. Use the native game's food menu.
- No generated FPS: LSFG is a separate host configuration and needs the user's own DLL. This release includes none. On hosts without Peanuts' counter, the fallback is labelled FPS.
