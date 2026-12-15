#!/usr/bin/env bash
# Install the narration voice for the video pipeline. Safe to run again; needs no questions answered.
#
#   bash tools/install_voice.sh            install piper-tts and the voice model into voices/
#   bash tools/install_voice.sh --espeak   also install the espeak-ng fallback voice (Linux, apt)
#
# Voice: Piper "en_US-libritts-high". Trained from scratch on LibriTTS (CC BY 4.0), so it may be
# used in monetised videos as long as credit is given (see voices/VOICE_LICENSE.txt after install).
# Other Piper English voices were checked and NOT chosen: lessac (Blizzard 2013 research licence),
# ryan (CC BY-NC-SA) and the voices fine-tuned from ryan (amy, kathleen, danny, alan).
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DEST="${VOICE_DIR:-$ROOT/voices}"
NAME="en_US-libritts-high"
ONNX_SHA256="9127a559e11603f10b366d1a20ac7426826081dbc521de4c2420c57728d73f0f"
GITHUB_URL="https://github.com/rhasspy/piper/releases/download/v0.0.2/voice-en-us-libritts-high.tar.gz"
HF_BASE="https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/libritts/high"
PYTHON="${PYTHON:-python3}"

say() { printf '%s\n' "$*"; }
fail() { printf 'install_voice: %s\n' "$*" >&2; exit 1; }
fetch() { curl -fsSL --retry 3 --connect-timeout 20 -o "$2" "$1"; }
sha256() { if command -v sha256sum >/dev/null; then sha256sum "$1" | cut -d' ' -f1; else shasum -a 256 "$1" | cut -d' ' -f1; fi; }

command -v curl >/dev/null || fail "curl is needed"
command -v "$PYTHON" >/dev/null || fail "python3 is needed (or set PYTHON=...)"

if [ "${1:-}" = "--espeak" ]; then
  if command -v espeak-ng >/dev/null; then say "espeak-ng already installed"
  elif command -v apt-get >/dev/null; then
    SUDO=""; [ "$(id -u)" = "0" ] || SUDO="sudo"
    $SUDO apt-get update -q && $SUDO apt-get install -y -q espeak-ng
  else say "No apt-get here; install espeak-ng yourself (macOS: brew install espeak-ng)."; fi
fi

# 1. the speech engine
if "$PYTHON" -c "import importlib.util,sys; sys.exit(0 if importlib.util.find_spec('piper_tts') or importlib.util.find_spec('piper') else 1)"; then
  say "piper-tts already installed"
else
  say "Installing piper-tts ..."
  "$PYTHON" -m pip install --quiet piper-tts || fail "pip install piper-tts failed"
fi

# 2. the voice model
mkdir -p "$DEST"
ONNX="$DEST/$NAME.onnx"
if [ -s "$ONNX" ] && [ -s "$ONNX.json" ] && [ "$(sha256 "$ONNX")" = "$ONNX_SHA256" ]; then
  say "Voice already installed: $ONNX"
else
  TMP="$(mktemp -d "$DEST/.download.XXXXXX")"
  trap 'rm -rf "$TMP"' EXIT
  SOURCE=""
  say "Downloading voice from GitHub (about 115 MB) ..."
  if fetch "$GITHUB_URL" "$TMP/voice.tar.gz" && tar -xzf "$TMP/voice.tar.gz" -C "$TMP" --no-same-owner \
       en-us-libritts-high.onnx en-us-libritts-high.onnx.json MODEL_CARD; then
    mv "$TMP/en-us-libritts-high.onnx" "$TMP/$NAME.onnx"
    mv "$TMP/en-us-libritts-high.onnx.json" "$TMP/$NAME.onnx.json"
    SOURCE="$GITHUB_URL"
  else
    say "GitHub download failed; trying Hugging Face ..."
    if fetch "$HF_BASE/$NAME.onnx" "$TMP/$NAME.onnx" && fetch "$HF_BASE/$NAME.onnx.json" "$TMP/$NAME.onnx.json"; then
      fetch "$HF_BASE/MODEL_CARD" "$TMP/MODEL_CARD" || true
      SOURCE="$HF_BASE"
    else
      fail "could not download the voice from GitHub or Hugging Face. Check the network and run again."
    fi
  fi
  GOT="$(sha256 "$TMP/$NAME.onnx")"
  if [ "$GOT" != "$ONNX_SHA256" ]; then
    if [ "$SOURCE" = "$GITHUB_URL" ]; then fail "downloaded model has the wrong checksum ($GOT)"; fi
    say "Note: the Hugging Face copy has a different checksum from the GitHub one ($GOT). Using it anyway."
  fi
  "$PYTHON" -c "import json,sys; json.load(open(sys.argv[1]))" "$TMP/$NAME.onnx.json" || fail "voice settings file is not valid JSON"
  mv -f "$TMP/$NAME.onnx.json" "$ONNX.json"
  [ -f "$TMP/MODEL_CARD" ] && mv -f "$TMP/MODEL_CARD" "$DEST/$NAME.MODEL_CARD"
  mv -f "$TMP/$NAME.onnx" "$ONNX"          # the model lands last, so a half install is never used
  cat > "$DEST/VOICE_LICENSE.txt" <<LICENSE
Narration voice: Piper $NAME
Downloaded from: $SOURCE
Model card: $NAME.MODEL_CARD (trained from scratch on LibriTTS train-clean-360)
Training data licence: LibriTTS, CC BY 4.0, http://www.openslr.org/60/

CC BY 4.0 allows commercial use with credit. Suggested line for video descriptions:
  Voice: Piper text to speech (en_US-libritts-high), trained on LibriTTS (CC BY 4.0).
The Piper software itself is GPL-3.0 (older releases MIT); that covers the program, not the audio it makes.
LICENSE
  say "Voice installed: $ONNX"
fi

# 3. prove it speaks
cd "$ROOT"
VOICE_ONNX="$ONNX" "$PYTHON" - <<'PY' || fail "the voice is installed but the test sentence failed (is ffmpeg installed?)"
import tempfile, pathlib
from pipeline import tts
from pipeline.common import load_config
cfg = load_config()
import os
cfg["tts"] = {**tts.settings(cfg), "engine": "piper", "cache": False, "piper_model": os.environ["VOICE_ONNX"]}
if tts.model_path(tts.settings(load_config())) != pathlib.Path(os.environ["VOICE_ONNX"]):
    print("Note: config.yaml tts.piper_model points at a different file; set it to voices/" + pathlib.Path(os.environ["VOICE_ONNX"]).name)
with tempfile.TemporaryDirectory() as d:
    secs = tts.speak("The voice is ready. Let's make a video!", pathlib.Path(d) / "check.wav", cfg)
print(f"Voice check passed ({secs:.1f} seconds of speech). tts.engine 'auto' will now use it.")
PY
