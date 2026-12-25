"""Transcribes TTS lines with Whisper to catch mispronunciations.
Usage: python check_speech.py --models DIR "Two." "Two!" ..."""
import argparse
from pathlib import Path
import numpy as np
import sherpa_onnx
from kokoro_onnx import Kokoro


def recogniser(models):
    d = models / "asr" / "sherpa-onnx-whisper-base.en"
    return sherpa_onnx.OfflineRecognizer.from_whisper(encoder=str(d / "base.en-encoder.onnx"),
        decoder=str(d / "base.en-decoder.onnx"), tokens=str(d / "base.en-tokens.txt"))


def heard(rec, audio, sr):
    st = rec.create_stream()
    pad = np.zeros(sr // 2, np.float32)
    st.accept_waveform(sr, np.concatenate([pad, audio.astype(np.float32), pad]))
    rec.decode_stream(st)
    return st.result.text.strip()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", type=Path, required=True)
    ap.add_argument("--speed", type=float, default=.92)
    ap.add_argument("lines", nargs="+")
    a = ap.parse_args()
    rec = recogniser(a.models)
    tts = Kokoro(str(a.models / "kokoro-v1.0.onnx"), str(a.models / "voices-v1.0.bin"))
    for line in a.lines:
        audio, sr = tts.create(line, voice="af_heart", speed=a.speed, lang="en-us")
        print(f"{line!r:40} {tts.tokenizer.phonemize(line, 'en-us')!r:30} heard: {heard(rec, audio, sr)!r}")
