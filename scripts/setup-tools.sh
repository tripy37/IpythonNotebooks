#!/usr/bin/env bash
# Download the latest official Android platform-tools (adb + fastboot)
# into tools/platform-tools/ and make adb executable.
# Safe to re-run; skips download if tools/platform-tools/adb already exists
# unless --force is given.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
TOOLS_DIR="$ROOT_DIR/tools"
PLATFORM_TOOLS_DIR="$TOOLS_DIR/platform-tools"
ADB_BIN="$PLATFORM_TOOLS_DIR/adb"

FORCE=false
if [[ "${1:-}" == "--force" ]]; then
  FORCE=true
fi

if [[ -x "$ADB_BIN" && "$FORCE" == false ]]; then
  echo "Local adb already present at $ADB_BIN"
  "$ADB_BIN" version || true
  exit 0
fi

echo "Downloading latest Android platform-tools for Linux..."
mkdir -p "$TOOLS_DIR"
TMP_ZIP="$(mktemp /tmp/platform-tools.XXXXXX.zip)"

# Official "latest" link from Google (always points to the current release)
URL="https://dl.google.com/android/repository/platform-tools-latest-linux.zip"

if command -v curl >/dev/null 2>&1; then
  curl -fsSL -o "$TMP_ZIP" "$URL"
elif command -v wget >/dev/null 2>&1; then
  wget -q -O "$TMP_ZIP" "$URL"
else
  echo "Error: need curl or wget to download platform-tools." >&2
  exit 1
fi

echo "Extracting to $TOOLS_DIR ..."
rm -rf "$PLATFORM_TOOLS_DIR"
unzip -q "$TMP_ZIP" -d "$TOOLS_DIR"
rm -f "$TMP_ZIP"

if [[ ! -f "$ADB_BIN" ]]; then
  echo "Error: adb binary not found after extraction." >&2
  exit 1
fi

chmod +x "$ADB_BIN" "$PLATFORM_TOOLS_DIR/fastboot" 2>/dev/null || true

echo "Done. Local adb is at:"
echo "  $ADB_BIN"
"$ADB_BIN" version

echo
echo "The adb_utils helper will automatically prefer this local binary."
echo "You can also add the directory to your PATH if you want:"
echo "  export PATH=\"$PLATFORM_TOOLS_DIR:\$PATH\""
