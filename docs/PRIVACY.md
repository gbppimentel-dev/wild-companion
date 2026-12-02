# privacy & permissions

The installed companion runs locally. It has no companion account, analytics service or online game-data backend. Downloads and game preparation are host functions; this mod is installed as a local file.

The passive observer uses the existing AYN firmware service to read controller key/axis state and display timing. It does not grab the controller or inject input. A heartbeat bounds its lifetime. Playtime and small helper/status files are local host data.

Explicit equip, rune, marker and travel commands go through the original native helper. The whole companion is therefore not read-only. This release adds no generic memory-write endpoint and does not ship device test-input scripts.

No game packages, keys, firmware, user saves, signing keys, privileged-device snapshots or Lossless Scaling DLL are published. Documentation images are selected game/companion screenshots. Do not attach private saves or raw memory/log dumps to public issues.
