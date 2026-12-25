"""Voice and original music for the 3D intro, then mux with rendered frames.
Usage: python intro_audio.py --models DIR --frames DIR"""
import argparse, subprocess, tempfile
from pathlib import Path
import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro
import render as r

ap = argparse.ArgumentParser(); ap.add_argument("--models", type=Path, required=True); ap.add_argument("--frames", type=Path, required=True)
a = ap.parse_args()
tts = Kokoro(str(a.models / "kokoro-v1.0.onnx"), str(a.models / "voices-v1.0.bin"))
buf = r.music(8 * r.SR) * 2.2
for line, at in (("Here comes the family!", .5), ("Tinkumelon!", 2.6), ("Come and play with us!", 4.6)):
    clip, _ = tts.create(line, voice=r.VOICE, speed=1.0, lang="en-us")
    r.mix(buf, clip * .9 / max(.9, np.abs(clip).max()), at)
for i in range(10):
    r.mix(buf, r.tone(523.25 * 2 ** ([0, 2, 4, 7, 9, 12, 14, 16, 19, 24][i] / 12), .5, .06, 9), 2.4 + i * .11)
buf[-r.SR // 2:] *= np.linspace(1, 0, r.SR // 2)
out = r.ROOT / "brand" / "intro-3d.mp4"
with tempfile.NamedTemporaryFile(suffix=".wav") as wav:
    sf.write(wav.name, buf.astype(np.float32), r.SR)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "24", "-i", str(a.frames / "f%04d.png"), "-i", wav.name,
                    "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "-af", "loudnorm=I=-16:TP=-1.5", "-ar", "48000",
                    "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", str(out)], check=True)
