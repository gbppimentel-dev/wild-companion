# Contributing

Start with a bug, feature or compatibility report through the issue templates. Include exact device, firmware, host, game and companion versions. Screenshots help; private saves, game dumps, keys and memory snapshots do not belong in issues.

## Checks

```sh
python3 -m pip install -r requirements-build.txt
python3 tests/publication-audit.py
python3 scripts/prepare-test-font.py
clang++ -std=c++20 -O1 -Wall -Wextra -Werror -Ivendor/eden native-mod/tests/native.cpp -o /tmp/wild-native-tests
/tmp/wild-native-tests
python3 scripts/test-upstream.py
```

A full package build runs the original interaction contract too. See docs/BUILDING.md.

Keep the immutable upstream lock, original native helper/load plans, explicit action gates and actual aux/context/epoch checks. UI geometry changes must move art, touch targets, scrolling and markers together. Keep meaningful regression coverage for new routing behavior. Use synthetic fixtures, never personal snapshots.

Describe user-visible behavior and actual validation in a PR. A source/CI pass does not certify a new host, firmware or game version. Contributions use GPL-3.0-or-later for covered code; preserve separate game/art/font notices.
