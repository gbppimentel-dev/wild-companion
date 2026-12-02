# Compatibility

| component | device-tested configuration |
|---|---|
| companion | Home Atlas 0.4.0, package 0.4.0-peanuts.1 |
| host | Peanuts Native 0.1.8, commit 6eb10e52955e |
| device | AYN Thor, Android 13 |
| game | BOTW 1.6.0, title 01007EF00011E000 |
| main build | 8E9978D50BDD20B4C8395A106C27FFDE00000000000000000000000000000000 |
| original companion | 1.1.0 source baseline; upstream 78454189efc13a5f9d59a615fcd4fe46f6cb9b01 |

The original module retains its exact upstream1.6.0/1.9.0 build gates. That is not device validation of this Peanuts flavor on1.9.0. Other host versions, devices, firmware and game builds remain unverified. The Eden build path is retained for development; the first public release ships the Peanuts artifact only.

## Reported Issues And Limits

- Apples/baked apples consumed through suggestions have an unresolved non-healing report. No speculative health-write fix is installed.
- Locked late-game rune tools and abilities were not individually exercised on hardware.
- Shrine chest information uses verified aggregate completion; it does not invent per-chest records.
- Playtime is tracked by the companion and is not the save's historical total.
- FG FPS is Peanuts' measured presented-image counter, with generated images included. SurfaceFlinger display latches can differ. A 60 FPS profile is not a guarantee in every area.
- Screen art, live text and maps rely on the separately installed game. Missing resources are not replaced with fabricated game state.

[validation](VALIDATION.md) records what ran. [compatibility.json](../compatibility.json) is the machine-readable configuration.
