# Building

Build from the repository root on macOS or Linux. The Android mod is unsigned native code inside a `.dsmod.zip`, not an Android APK.

## Toolchain

- Android NDK r28c: set `ANDROID_NDK_HOME` to its root.
- JDK 21: set `JAVA_HOME`.
- Android SDK: set `ANDROID_HOME`, with platform `android-36` and build-tools 36.0.0.
- Python 3.10+ and dependencies from `requirements-build.txt`.
- Clang with C++20 support for the native callback tests, matching GitHub Actions. The original fixture runner uses the platform `c++` compiler.

The tested release build used macOS. Toolchain selection also supports Linux; a complete Linux Android build is not part of the recorded hardware validation.

## Heading Font

Obtain Hylia Serif Beta 0.009 from [Artsy Omni](https://artsyomni.com/hyliaserif), following the creator's download page. The raw font is intentionally excluded from public source and releases. Verify and copy the downloaded file into the ignored local build path:

```sh
python3 scripts/prepare-font.py /path/to/HyliaSerifBeta-Regular.otf
```

`packaging/font-source.json` records its pinned hash and provenance. No notification/email is sent by this script. Retain the generated artwork attribution and the other fonts' OFL notices.

## Compile And Package

```sh
python3 -m pip install -r requirements-build.txt
sh native-mod/scripts/build.sh
python3 native-migration/build_companion.py
```

The first command sequence compiles the original-backend presentation adapter and support tools, generates the baseline/V3/V7 UI in order, runs the interaction contract and creates `dist/WildCompanion-Mod-0.4.0-ui.1.dsmod.zip`. The second recompiles/rehosts it for Peanuts and creates `native-migration/WildCompanion-Mod-0.4.0-peanuts.1.dsmod.zip` plus its checksum.

Use the Peanuts artifact on the validated host. Keep the `fork` + immediate `execve` bootstrap, module ABI and original dependency lock intact.

## Tests Without Android Tooling Or The Heading Font

```sh
python3 tests/publication-audit.py
python3 scripts/prepare-test-font.py
clang++ -std=c++20 -O1 -Wall -Wextra -Werror -Ivendor/eden native-mod/tests/native.cpp -o /tmp/wild-native-tests
/tmp/wild-native-tests
python3 scripts/test-upstream.py
```

The test-only bitmap uses the bundled OFL Rajdhani font, never game data. A full package build additionally runs `native-mod/tests/contract.py`, which needs its generated manifest/module. Device checks are documented, not automatically replayed on personal hardware.

Use `clang++` for the native callback command above, as the hosted regression workflow does. A GCC build of that command is not the validated CI configuration.

## Release Files

Run `python3 tests/release-audit.py /path/to/Peanuts.dsmod.zip` before release. `python3 native-mod/scripts/source_package.py` creates a corresponding-source archive from tracked files and refuses the raw Hylia font or private/generated inputs. Release assets belong on GitHub Releases, not in the source tree. Keep the binary and source checksums together.
