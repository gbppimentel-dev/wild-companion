#!/bin/sh
set -eu
WILD_ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)
WILD_MOD="$WILD_ROOT/native-mod"
: "${ANDROID_NDK_HOME:?Set ANDROID_NDK_HOME to Android NDK r28c}"
: "${JAVA_HOME:?Set JAVA_HOME to JDK 21}"
: "${ANDROID_HOME:?Set ANDROID_HOME to Android SDK 36}"
WILD_NDK="$ANDROID_NDK_HOME"
case "$(uname -s)" in
 Darwin) WILD_HOST=darwin-x86_64;;
 Linux) WILD_HOST=linux-x86_64;;
 *) echo "Use a macOS or Linux Android NDK host" >&2; exit 1;;
esac
WILD_BIN="$WILD_NDK/toolchains/llvm/prebuilt/$WILD_HOST/bin"
WILD_JDK="$JAVA_HOME"
WILD_SDK="$ANDROID_HOME"
WILD_PYTHON=${WILD_PYTHON:-python3}
if [ -x "$WILD_ROOT/../companion-lab/.venv/bin/python" ] && [ "$WILD_PYTHON" = python3 ]; then WILD_PYTHON="$WILD_ROOT/../companion-lab/.venv/bin/python"; fi
mkdir -p "$WILD_MOD/build/java" "$WILD_MOD/build/dex"
"$WILD_BIN/aarch64-linux-android30-clang++" -std=c++20 -O2 -shared -fPIC -static-libstdc++ -fvisibility=hidden -Wl,-z,max-page-size=16384 -Wall -Wextra -Werror \
 -ffile-prefix-map="$WILD_ROOT"=wild-companion -Wl,--version-script="$WILD_MOD/native/exports.map" -I"$WILD_ROOT/vendor/eden" "$WILD_MOD/native/wild_module.cpp" -ldl -o "$WILD_MOD/build/01007EF00011E000.so"
"$WILD_BIN/llvm-strip" --strip-all "$WILD_MOD/build/01007EF00011E000.so"
"$WILD_BIN/aarch64-linux-android30-clang++" -std=c++20 -O2 -static-libstdc++ -Wall -Wextra -Werror -Wl,-z,max-page-size=16384 \
 -ffile-prefix-map="$WILD_ROOT"=wild-companion "$WILD_MOD/native/input_reader.cpp" -o "$WILD_MOD/build/input-reader"
"$WILD_BIN/llvm-strip" --strip-all "$WILD_MOD/build/input-reader"
"$WILD_JDK/bin/javac" --release 8 -cp "$WILD_SDK/platforms/android-36/android.jar" -d "$WILD_MOD/build/java" "$WILD_MOD/java/WildInputBootstrap.java"
"$WILD_JDK/bin/jar" cf "$WILD_MOD/build/java-input.jar" -C "$WILD_MOD/build/java" .
JAVA_HOME="$WILD_JDK" "$WILD_SDK/build-tools/36.0.0/d8" --min-api 24 --output "$WILD_MOD/build/dex" "$WILD_MOD/build/java-input.jar"
"$WILD_JDK/bin/jar" cf "$WILD_MOD/build/input.jar" -C "$WILD_MOD/build/dex" classes.dex
"$WILD_PYTHON" "$WILD_MOD/scripts/design.py"
"$WILD_PYTHON" "$WILD_MOD/scripts/design_v3.py"
"$WILD_PYTHON" "$WILD_MOD/scripts/design_v7.py"
"$WILD_PYTHON" "$WILD_MOD/scripts/package.py"
