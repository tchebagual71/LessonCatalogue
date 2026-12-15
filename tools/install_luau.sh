#!/usr/bin/env bash
# Download luau-compile (and the other Luau tools) from the official luau-lang/luau
# GitHub release into tools/bin/. pipeline/verify.py looks there automatically.
#   bash tools/install_luau.sh            latest release
#   bash tools/install_luau.sh 0.650      a specific release tag
set -euo pipefail

case "$(uname -s)" in
  Linux)  zip=luau-ubuntu.zip ;;
  Darwin) zip=luau-macos.zip ;;
  MINGW*|MSYS*|CYGWIN*) zip=luau-windows.zip ;;
  *) echo "Unknown system. Download a luau zip by hand from the luau-lang/luau releases page into tools/bin/." >&2; exit 1 ;;
esac

tag="${1:-latest}"
base="https://github.com/luau-lang/luau/releases"
if [ "$tag" = latest ]; then url="$base/latest/download/$zip"; else url="$base/download/$tag/$zip"; fi

bin="$(cd "$(dirname "$0")" && pwd)/bin"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
mkdir -p "$bin"

echo "Downloading $url"
curl -fsSL --retry 3 -o "$tmp/$zip" "$url"
if command -v unzip >/dev/null; then
  unzip -oq "$tmp/$zip" -d "$tmp/out"
else
  python3 -m zipfile -e "$tmp/$zip" "$tmp/out"
fi
# Copy only the Luau tools, whatever folder the zip put them in.
find "$tmp/out" -type f \( -name 'luau' -o -name 'luau-*' -o -name 'luau*.exe' \) -exec cp {} "$bin/" \;
chmod +x "$bin"/luau* 2>/dev/null || true

exe="$bin/luau-compile"; [ -f "$exe" ] || exe="$bin/luau-compile.exe"
[ -f "$exe" ] || { echo "The zip held no luau-compile." >&2; exit 1; }
# Prove the binary runs on this machine before the checks rely on it.
echo 'local x = 1 print(x)' > "$tmp/ok.luau"
"$exe" --null "$tmp/ok.luau" >/dev/null || { echo "luau-compile was downloaded but does not run here." >&2; exit 1; }
echo "Installed: $exe"
