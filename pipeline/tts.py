"""Narration voice: turn scene narration into a wav (or just a duration when silent)."""
import subprocess
import sys

from .common import ROOT


def run(cmd):
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        sys.exit(f"Command failed: {' '.join(map(str, cmd[:4]))} ...\n{res.stderr[-800:]}")
    return res.stdout


def speak(text, wav, cfg):
    """Return narration length in seconds. Writes wav only when a voice engine is on."""
    tts = cfg["tts"]
    if tts["engine"] == "none":
        return max(2.5, len(text.split()) / tts["words_per_second"])
    if tts["engine"] == "piper":
        model = ROOT / tts["piper_model"]
        if not model.is_file():
            sys.exit(f"Voice model not found: {model}. See README, 'Voice'.")
        res = subprocess.run([sys.executable, "-m", "piper", "--model", str(model), "--output_file", str(wav)],
                             input=text, capture_output=True, text=True)
        if res.returncode != 0:
            sys.exit("piper failed: " + res.stderr[-600:])
        return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(wav)]))
    sys.exit(f"Unknown tts engine {tts['engine']!r}")
